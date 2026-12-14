"""Regulatory screening & compliance document checklist engine."""

from __future__ import annotations

from typing import Any


def analyze_compliance(
    site: dict[str, Any],
    design: dict[str, Any] | None,
    jurisdiction: str = "Telangana (TG-bPASS / G.O.Ms.No.168 Reference)",
    document_notes: str = "",
) -> dict[str, Any]:
    """Evaluate setbacks, coverage, FAR, parking, height, and approval documents."""
    plot_area = float(site["plot_area_sqm"])
    road_width = float(site["road_width_m"])

    # Indicative setbacks & permissible coverage reference (for screening only)
    req_front = 3.0 if road_width <= 12.0 else (4.0 if road_width <= 18.0 else 6.0)
    req_side = 1.0 if plot_area <= 300 else (1.5 if plot_area <= 500 else 2.5)
    req_rear = 1.5 if plot_area <= 300 else (2.0 if plot_area <= 500 else 3.0)
    max_coverage_pct = 65.0 if plot_area <= 300 else 60.0
    indicative_far_cap = 2.0 if road_width < 12.0 else (2.5 if road_width < 18.0 else 3.0)

    checks: list[dict[str, Any]] = []
    if design:
        sb = design["setbacks_m"]
        coverage = float(design["ground_coverage_pct"])
        far = float(design["far_achieved"])
        height_m = float(design["total_height_m"])
        parking = int(design["parking_spaces"])
        req_parking = max(1, int(round(float(design["total_builtup_sqm"]) / 110.0)))

        checks.extend(
            [
                {
                    "rule": "Front Setback",
                    "required": f">= {req_front:.1f} m",
                    "proposed": f"{sb['front']:.1f} m",
                    "status": "PASS" if sb["front"] >= req_front else "REVIEW",
                    "source": jurisdiction,
                },
                {
                    "rule": "Side & Rear Setbacks",
                    "required": f"Side >= {req_side:.1f} m, Rear >= {req_rear:.1f} m",
                    "proposed": f"Side {sb['side']:.1f} m, Rear {sb['rear']:.1f} m",
                    "status": "PASS" if (sb["side"] >= req_side and sb["rear"] >= req_rear) else "REVIEW",
                    "source": jurisdiction,
                },
                {
                    "rule": "Ground Coverage",
                    "required": f"<= {max_coverage_pct:.0f}%",
                    "proposed": f"{coverage:.1f}%",
                    "status": "PASS" if coverage <= max_coverage_pct else "REVIEW",
                    "source": jurisdiction,
                },
                {
                    "rule": "Indicative FAR / FSI Screening",
                    "required": f"<= {indicative_far_cap:.1f} (road-width band)",
                    "proposed": f"{far:.2f}",
                    "status": "PASS" if far <= indicative_far_cap else "REVIEW",
                    "source": jurisdiction,
                },
                {
                    "rule": "Parking Provision",
                    "required": f">= {req_parking} ECS (approx.)",
                    "proposed": f"{parking} spaces",
                    "status": "PASS" if parking >= req_parking else "REVIEW",
                    "source": "NBC / Local Parking Norms",
                },
                {
                    "rule": "High-Rise / Fire NOC Threshold",
                    "required": "Fire Dept NOC mandatory if height >= 15.0 m",
                    "proposed": f"{height_m:.1f} m",
                    "status": "PASS" if height_m < 15.0 else "ACTION_REQUIRED",
                    "source": "National Building Code Part 4 (Fire & Life Safety)",
                },
            ]
        )

    notes_lower = document_notes.lower()
    required_docs = [
        ("Registered Sale Deed / Title & Link Documents", "title" in notes_lower or "deed" in notes_lower),
        ("Updated Encumbrance Certificate (EC)", "encumbrance" in notes_lower or "ec" in notes_lower),
        ("Survey Plan / FMB / Plot Demarcation", "survey" in notes_lower or "fmb" in notes_lower),
        ("Geotechnical Soil Investigation Report", "soil" in notes_lower or "geo" in notes_lower),
        ("Structural Stability & Architect Drawings", "structural" in notes_lower or "drawing" in notes_lower),
        ("Rainwater Harvesting & Solar Undertaking", "rainwater" in notes_lower or "solar" in notes_lower),
    ]
    if design and float(design["total_height_m"]) >= 15.0:
        required_docs.append(("State Fire & Emergency Services Provisional NOC", "fire" in notes_lower))

    doc_checklist = [
        {"document": doc, "status": "NOTED_IN_SUBMISSION" if present else "PENDING_UPLOAD"}
        for doc, present in required_docs
    ]

    has_review = any(c["status"] != "PASS" for c in checks)
    overall = "REQUIRES_REVIEW" if has_review else "PRELIMINARY_PASS"

    return {
        "jurisdiction": jurisdiction,
        "overall_status": overall,
        "rule_checks": checks,
        "document_checklist": doc_checklist,
        "disclaimer": (
            "Informational compliance screening only. Does not grant legal approval. "
            "Verify exact setbacks, TDR, road-widening lines, and zoning on official TG-bPASS / municipal portals."
        ),
    }
