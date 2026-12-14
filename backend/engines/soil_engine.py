"""Soil analysis & geotechnical report parsing engine."""

from __future__ import annotations

import csv
import io
import json
import re
from functools import lru_cache
from typing import Any

import numpy as np
from sklearn.ensemble import RandomForestClassifier


@lru_cache(maxsize=1)
def _get_soil_classifier() -> tuple[RandomForestClassifier, list[str]]:
    """Train a deterministic screening classifier on synthetic geotechnical baselines.

    Note: This model is trained on synthetic engineering threshold rules solely for
    preliminary screening demonstrations and must never substitute for lab testing.
    """
    rng = np.random.default_rng(42)
    n_samples = 600
    bearing = rng.uniform(50.0, 360.0, n_samples)
    clay = rng.uniform(5.0, 70.0, n_samples)
    moisture = rng.uniform(4.0, 42.0, n_samples)
    water_depth = rng.uniform(0.5, 18.0, n_samples)

    labels: list[str] = []
    for b, c, m, w in zip(bearing, clay, moisture, water_depth):
        if b >= 180 and c <= 35 and m <= 22 and w >= 4.0:
            labels.append("High")
        elif b >= 115 and c <= 50 and w >= 2.0:
            labels.append("Moderate")
        else:
            labels.append("Restricted")

    features = np.column_stack([bearing, clay, moisture, water_depth])
    clf = RandomForestClassifier(n_estimators=80, max_depth=6, random_state=42)
    clf.fit(features, labels)
    feature_names = ["bearing_capacity_kpa", "clay_pct", "moisture_pct", "water_table_depth_m"]
    return clf, feature_names


def parse_soil_report_file(filename: str, raw_bytes: bytes) -> dict[str, Any]:
    """Extract soil parameters from uploaded JSON, CSV, or plain-text geotechnical summary."""
    text = raw_bytes.decode("utf-8", errors="replace").strip()
    lower = filename.lower()

    defaults: dict[str, Any] = {
        "source_name": filename,
        "soil_type": "Uploaded Soil Sample",
        "clay_pct": 24.0,
        "sand_pct": 50.0,
        "silt_pct": 26.0,
        "moisture_pct": 15.0,
        "bearing_capacity_kpa": 175.0,
        "water_table_depth_m": 6.0,
    }

    if lower.endswith(".json"):
        parsed = json.loads(text)
        for key in defaults:
            if key in parsed and parsed[key] is not None:
                defaults[key] = parsed[key]
        return defaults

    if lower.endswith(".csv"):
        reader = csv.DictReader(io.StringIO(text))
        rows = list(reader)
        if rows:
            row = {k.strip().lower(): v.strip() for k, v in rows[0].items() if k}
            for key in ("source_name", "soil_type"):
                if key in row and row[key]:
                    defaults[key] = row[key]
            for num_key in (
                "clay_pct",
                "sand_pct",
                "silt_pct",
                "moisture_pct",
                "bearing_capacity_kpa",
                "water_table_depth_m",
            ):
                if num_key in row and row[num_key]:
                    defaults[num_key] = float(row[num_key])
        return defaults

    # Plain-text key/value pattern fallback
    patterns = {
        "clay_pct": r"clay[^0-9]*([0-9]+(?:\.[0-9]+)?)",
        "sand_pct": r"sand[^0-9]*([0-9]+(?:\.[0-9]+)?)",
        "silt_pct": r"silt[^0-9]*([0-9]+(?:\.[0-9]+)?)",
        "moisture_pct": r"moisture[^0-9]*([0-9]+(?:\.[0-9]+)?)",
        "bearing_capacity_kpa": r"bearing(?:\s+capacity)?[^0-9]*([0-9]+(?:\.[0-9]+)?)",
        "water_table_depth_m": r"water\s*table[^0-9]*([0-9]+(?:\.[0-9]+)?)",
    }
    for key, pattern in patterns.items():
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            defaults[key] = float(match.group(1))
    soil_type_match = re.search(r"soil\s*type\s*[:=-]\s*([^\r\n,;]+)", text, flags=re.IGNORECASE)
    if soil_type_match:
        defaults["soil_type"] = soil_type_match.group(1).strip()
    return defaults


def analyze_soil(soil: dict[str, Any]) -> dict[str, Any]:
    """Run soil screening, data-quality checks, and preliminary foundation guidance."""
    clay = float(soil["clay_pct"])
    sand = float(soil["sand_pct"])
    silt = float(soil["silt_pct"])
    moisture = float(soil["moisture_pct"])
    bearing = float(soil["bearing_capacity_kpa"])
    water_depth = float(soil["water_table_depth_m"])

    composition_sum = round(clay + sand + silt, 2)
    warnings: list[str] = []
    if abs(composition_sum - 100.0) > 5.0:
        warnings.append(
            f"Clay + Sand + Silt sums to {composition_sum}% (expected ~100%). Verify lab sieve breakdown."
        )
    if clay > 40.0:
        warnings.append("High clay fraction (>40%) indicates potential shrink-swell / expansive soil behavior.")
    if water_depth < 2.5:
        warnings.append("Shallow groundwater (<2.5 m) may require dewatering and waterproofing provisions.")
    if bearing < 120.0:
        warnings.append("Low bearing capacity (<120 kPa): isolated footings may experience excessive settlement.")

    clf, feature_names = _get_soil_classifier()
    sample = np.array([[bearing, clay, moisture, water_depth]])
    predicted_class = str(clf.predict(sample)[0])
    probs = clf.predict_proba(sample)[0]
    class_probs = {str(c): round(float(p), 3) for c, p in zip(clf.classes_, probs)}
    importances = {
        name: round(float(imp), 3) for name, imp in zip(feature_names, clf.feature_importances_)
    }

    # Numeric score (0-100) for downstream site suitability aggregation
    bearing_score = min(100.0, max(15.0, (bearing / 250.0) * 100.0))
    clay_penalty = max(0.0, (clay - 28.0) * 1.1)
    water_penalty = 18.0 if water_depth < 2.0 else (8.0 if water_depth < 3.5 else 0.0)
    moisture_penalty = max(0.0, (moisture - 22.0) * 1.0)
    soil_score = round(max(10.0, min(98.0, bearing_score - clay_penalty - water_penalty - moisture_penalty)), 1)

    if bearing >= 180 and clay <= 35 and water_depth >= 3.0:
        foundation_rec = "Isolated RCC Footings with Plinth Beams (preliminary)"
        foundation_factor = 1.0
    elif bearing >= 115 and water_depth >= 2.0:
        foundation_rec = "Combined Footing / RCC Raft (Mat) Foundation (preliminary)"
        foundation_factor = 1.18
    else:
        foundation_rec = "Deep Pile Foundation / Soil Stabilization Review Required"
        foundation_factor = 1.38

    return {
        "soil_type": soil["soil_type"],
        "source_name": soil["source_name"],
        "composition_sum_pct": composition_sum,
        "soil_score": soil_score,
        "suitability_class": predicted_class,
        "class_probabilities": class_probs,
        "feature_importances": importances,
        "foundation_recommendation": foundation_rec,
        "foundation_cost_factor": foundation_factor,
        "risk_flags": warnings,
        "model_provenance": "RandomForestClassifier trained on synthetic geotechnical baseline thresholds",
        "disclaimer": (
            "Preliminary screening only. Conduct borehole SPT, Atterberg limits, and lab bearing "
            "capacity tests per IS 1892 / IS 6403 before structural foundation design."
        ),
    }
