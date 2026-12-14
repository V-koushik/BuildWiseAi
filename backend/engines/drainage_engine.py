"""Terrain slope, stormwater drainage, and rainwater harvesting screening engine."""

from __future__ import annotations

from typing import Any


def analyze_drainage(site: dict[str, Any], soil_analysis: dict[str, Any]) -> dict[str, Any]:
    """Evaluate surface runoff, slope, waterlogging risk, and rainwater harvesting potential."""
    area_sqm = float(site["plot_area_sqm"])
    slope_pct = float(site["slope_percent"])
    rainfall_mm = float(site["annual_rainfall_mm"])
    water_depth_m = float(soil_analysis.get("water_table_depth_m", 5.0)) if "water_table_depth_m" in soil_analysis else 5.0

    # Rational method peak runoff screening (1-hour design storm intensity estimate from annual rainfall)
    design_intensity_mm_hr = max(25.0, round(rainfall_mm * 0.065, 1))
    runoff_coeff = 0.72  # typical urban developed plot composite
    # Q (m3/hr) = C * i (m/hr) * A (m2)
    peak_runoff_m3_hr = round(runoff_coeff * (design_intensity_mm_hr / 1000.0) * area_sqm, 2)

    if slope_pct < 0.8:
        slope_class = "Very Flat (<0.8%) — Ponding Risk"
        drainage_score = 60.0
        risk_level = "Moderate-High"
    elif slope_pct <= 5.0:
        slope_class = "Gentle Grade (0.8%–5%) — Favorable"
        drainage_score = 90.0
        risk_level = "Low"
    elif slope_pct <= 12.0:
        slope_class = "Moderate Slope (5%–12%) — Terracing Needed"
        drainage_score = 74.0
        risk_level = "Moderate"
    else:
        slope_class = "Steep Slope (>12%) — Retaining Wall Required"
        drainage_score = 52.0
        risk_level = "High"

    if rainfall_mm > 1400:
        drainage_score -= 10.0
    if water_depth_m < 2.0:
        drainage_score -= 12.0
        risk_level = "High"

    drainage_score = round(max(25.0, min(96.0, drainage_score)), 1)

    # Rainwater harvesting potential (assuming ~55% roof capture and 15-day monsoon buffer)
    est_roof_area_sqm = round(area_sqm * 0.55, 1)
    annual_harvest_liters = round(est_roof_area_sqm * rainfall_mm * 0.80, 0)
    recommended_sump_liters = int(max(5000, min(50000, round(annual_harvest_liters * 0.04, -2))))

    mitigations = [
        f"Provide perimeter RCC storm drains (min 300 mm wide, 1:150 longitudinal slope) for {peak_runoff_m3_hr} m³/hr peak runoff.",
        f"Install a {recommended_sump_liters:,} L rainwater harvesting sump + recharge pit connected to roof downspouts.",
    ]
    if slope_pct < 0.8:
        mitigations.append("Raise plinth level at least 600–900 mm above road crown to prevent stormwater backflow.")
    if slope_pct > 5.0:
        mitigations.append("Use stepped plinth grading and cut-off interceptor drains on the upslope boundary.")

    return {
        "slope_percent": slope_pct,
        "slope_classification": slope_class,
        "annual_rainfall_mm": rainfall_mm,
        "design_storm_intensity_mm_hr": design_intensity_mm_hr,
        "estimated_peak_runoff_m3_hr": peak_runoff_m3_hr,
        "flood_waterlogging_risk": risk_level,
        "drainage_score": drainage_score,
        "rainwater_harvesting": {
            "assumed_roof_capture_sqm": est_roof_area_sqm,
            "annual_harvest_potential_liters": int(annual_harvest_liters),
            "recommended_storage_tank_liters": recommended_sump_liters,
        },
        "recommendations": mitigations,
        "disclaimer": "Screening estimate only. Confirm local HFL (High Flood Level) and municipal storm-drain invert levels.",
    }
