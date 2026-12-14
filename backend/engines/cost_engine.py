"""Indicative BOQ and construction cost estimation engine (INR)."""

from __future__ import annotations

from typing import Any

BASE_RATE_INR_PER_SQM = {
    "economy": 18500.0,
    "standard": 24500.0,
    "premium": 33500.0,
}

REGION_MULTIPLIER = {
    "metro": 1.12,
    "tier2": 1.0,
    "semi_urban": 0.90,
}

CATEGORY_MULTIPLIER = {
    "residential": 1.0,
    "commercial": 1.16,
    "mixed_use": 1.10,
    "institutional": 1.14,
    "industrial": 0.88,
}


def estimate_construction_cost(
    design: dict[str, Any],
    soil_analysis: dict[str, Any] | None,
    region_tier: str = "metro",
    finish_grade: str = "standard",
) -> dict[str, Any]:
    """Compute an itemized indicative Bill of Quantities (BOQ) & budget breakdown."""
    builtup_sqm = float(design["total_builtup_sqm"])
    floors = int(design["floors"])
    category = str(design["category"])

    base_rate = BASE_RATE_INR_PER_SQM.get(finish_grade, 24500.0)
    reg_mult = REGION_MULTIPLIER.get(region_tier, 1.0)
    cat_mult = CATEGORY_MULTIPLIER.get(category, 1.0)
    height_mult = 1.0 + max(0, floors - 3) * 0.035

    soil_factor = float(soil_analysis.get("foundation_cost_factor", 1.0)) if soil_analysis else 1.0
    effective_rate = base_rate * reg_mult * cat_mult * height_mult
    core_construction = builtup_sqm * effective_rate

    # Component shares
    earthwork = round(core_construction * 0.045, 0)
    foundation = round(core_construction * 0.135 * soil_factor, 0)
    rcc_superstructure = round(core_construction * 0.30, 0)
    masonry_plaster = round(core_construction * 0.15, 0)
    mep = round(core_construction * 0.16, 0)
    finishes = round(core_construction * 0.21, 0)

    solar_kwp = float(design.get("sustainability", {}).get("solar_kwp", 0.0))
    rwh_enabled = bool(design.get("sustainability", {}).get("rainwater_harvesting_enabled", True))
    sustainability_cost = round(solar_kwp * 54000.0 + (45000.0 if rwh_enabled else 0.0), 0)

    subtotal = earthwork + foundation + rcc_superstructure + masonry_plaster + mep + finishes + sustainability_cost
    contingency = round(subtotal * 0.08, 0)
    total_cost = round(subtotal + contingency, 0)
    cost_per_sqm = round(total_cost / max(1.0, builtup_sqm), 0)
    cost_per_sqft = round(cost_per_sqm / 10.7639, 0)

    boq_items = [
        {"item": "Site Clearing & Excavation", "share_pct": round(earthwork / total_cost * 100, 1), "amount_inr": earthwork},
        {
            "item": f"Foundation & Substructure (Soil Factor {soil_factor:.2f}x)",
            "share_pct": round(foundation / total_cost * 100, 1),
            "amount_inr": foundation,
        },
        {"item": "RCC Frame, Columns, Beams & Slabs", "share_pct": round(rcc_superstructure / total_cost * 100, 1), "amount_inr": rcc_superstructure},
        {"item": "Masonry, AAC Blocks & Plastering", "share_pct": round(masonry_plaster / total_cost * 100, 1), "amount_inr": masonry_plaster},
        {"item": "Electrical, Plumbing & Fire/MEP", "share_pct": round(mep / total_cost * 100, 1), "amount_inr": mep},
        {"item": "Flooring, Joinery, Glazing & Paint", "share_pct": round(finishes / total_cost * 100, 1), "amount_inr": finishes},
        {"item": "Solar PV & Rainwater Harvesting", "share_pct": round(sustainability_cost / total_cost * 100, 1), "amount_inr": sustainability_cost},
        {"item": "Design & Construction Contingency (8%)", "share_pct": round(contingency / total_cost * 100, 1), "amount_inr": contingency},
    ]

    return {
        "currency": "INR",
        "region_tier": region_tier,
        "finish_grade": finish_grade,
        "builtup_area_sqm": builtup_sqm,
        "effective_rate_inr_per_sqm": round(cost_per_sqm, 0),
        "effective_rate_inr_per_sqft": round(cost_per_sqft, 0),
        "subtotal_inr": subtotal,
        "contingency_inr": contingency,
        "total_cost_inr": total_cost,
        "total_cost_lakhs": round(total_cost / 100000.0, 2),
        "boq_breakdown": boq_items,
        "assumptions": [
            f"Region multiplier: {reg_mult:.2f} ({region_tier}), Finish grade: {finish_grade}.",
            "Excludes land acquisition, municipal permit fees, external transformer, and interior loose furniture.",
            "Indicative range: ±15% depending on steel/cement market prices and contractor quotes.",
        ],
    }
