"""Parametric building layout, structural indicator, and 3D geometry generation engine."""

from __future__ import annotations

import math
from typing import Any

HOUSE_STYLE_CONFIG: dict[str, dict[str, Any]] = {
    "independent_house": {
        "label": "Independent House",
        "default_category": "residential",
        "roof_style": "flat",
        "footprint_scale": 0.88,
        "balcony_depth_m": 1.3,
        "porch_depth_m": 1.6,
        "courtyard_ratio": 0.0,
        "podium_floors": 0,
        "facade_color": "#f1f5f9",
        "accent_color": "#0284c7",
        "roof_color": "#475569",
    },
    "modern_villa": {
        "label": "Modern Villa",
        "default_category": "residential",
        "roof_style": "flat",
        "footprint_scale": 1.0,
        "balcony_depth_m": 1.4,
        "porch_depth_m": 0.0,
        "courtyard_ratio": 0.0,
        "podium_floors": 0,
        "facade_color": "#e2e8f0",
        "accent_color": "#0ea5e9",
        "roof_color": "#64748b",
    },
    "duplex": {
        "label": "Duplex House",
        "default_category": "residential",
        "roof_style": "flat",
        "footprint_scale": 0.96,
        "balcony_depth_m": 1.8,
        "porch_depth_m": 1.4,
        "courtyard_ratio": 0.0,
        "podium_floors": 0,
        "facade_color": "#f1f5f9",
        "accent_color": "#6366f1",
        "roof_color": "#475569",
    },
    "traditional_pitched": {
        "label": "Traditional Pitched-Roof House",
        "default_category": "residential",
        "roof_style": "gable",
        "footprint_scale": 0.94,
        "balcony_depth_m": 0.0,
        "porch_depth_m": 1.8,
        "courtyard_ratio": 0.0,
        "podium_floors": 0,
        "facade_color": "#fef3c7",
        "accent_color": "#b45309",
        "roof_color": "#b91c1c",
    },
    "courtyard_house": {
        "label": "Central Courtyard House",
        "default_category": "residential",
        "roof_style": "courtyard_flat",
        "footprint_scale": 1.0,
        "balcony_depth_m": 0.9,
        "porch_depth_m": 0.0,
        "courtyard_ratio": 0.34,
        "podium_floors": 0,
        "facade_color": "#f5f5f4",
        "accent_color": "#10b981",
        "roof_color": "#57534e",
    },
    "apartment_block": {
        "label": "Multi-Unit Apartment Block",
        "default_category": "residential",
        "roof_style": "flat",
        "footprint_scale": 1.0,
        "balcony_depth_m": 1.5,
        "porch_depth_m": 0.0,
        "courtyard_ratio": 0.0,
        "podium_floors": 0,
        "facade_color": "#cbd5e1",
        "accent_color": "#38bdf8",
        "roof_color": "#475569",
    },
    "tiny_cottage": {
        "label": "Compact Eco Cottage",
        "default_category": "residential",
        "roof_style": "gable",
        "footprint_scale": 0.65,
        "balcony_depth_m": 0.0,
        "porch_depth_m": 1.6,
        "courtyard_ratio": 0.0,
        "podium_floors": 0,
        "facade_color": "#ecfccb",
        "accent_color": "#65a30d",
        "roof_color": "#334155",
    },
    "shopping_mall": {
        "label": "Shopping Mall & Atrium",
        "default_category": "commercial",
        "roof_style": "atrium_skylight",
        "footprint_scale": 1.0,
        "balcony_depth_m": 0.0,
        "porch_depth_m": 2.6,
        "courtyard_ratio": 0.32,
        "podium_floors": 0,
        "facade_color": "#38bdf8",
        "accent_color": "#f59e0b",
        "roof_color": "#1e293b",
    },
    "office_tower": {
        "label": "Corporate Office Tower",
        "default_category": "commercial",
        "roof_style": "flat",
        "footprint_scale": 0.95,
        "balcony_depth_m": 0.6,
        "porch_depth_m": 2.2,
        "courtyard_ratio": 0.0,
        "podium_floors": 0,
        "facade_color": "#0ea5e9",
        "accent_color": "#bae6fd",
        "roof_color": "#0f172a",
    },
    "retail_plaza": {
        "label": "Showroom / Retail Plaza",
        "default_category": "commercial",
        "roof_style": "flat",
        "footprint_scale": 1.0,
        "balcony_depth_m": 1.2,
        "porch_depth_m": 2.4,
        "courtyard_ratio": 0.0,
        "podium_floors": 0,
        "facade_color": "#2dd4bf",
        "accent_color": "#facc15",
        "roof_color": "#334155",
    },
    "mixed_use_tower": {
        "label": "Mixed-Use Retail + Living",
        "default_category": "mixed_use",
        "roof_style": "flat",
        "footprint_scale": 1.0,
        "balcony_depth_m": 1.4,
        "porch_depth_m": 2.0,
        "courtyard_ratio": 0.0,
        "podium_floors": 2,
        "facade_color": "#e2e8f0",
        "accent_color": "#0ea5e9",
        "roof_color": "#334155",
    },
    "hospital_clinic": {
        "label": "Hospital / Medical Clinic",
        "default_category": "institutional",
        "roof_style": "flat",
        "footprint_scale": 0.96,
        "balcony_depth_m": 0.0,
        "porch_depth_m": 2.8,
        "courtyard_ratio": 0.0,
        "podium_floors": 0,
        "facade_color": "#f8fafc",
        "accent_color": "#14b8a6",
        "roof_color": "#475569",
    },
    "school_campus": {
        "label": "School / Academic Block",
        "default_category": "institutional",
        "roof_style": "courtyard_flat",
        "footprint_scale": 1.0,
        "balcony_depth_m": 0.0,
        "porch_depth_m": 2.0,
        "courtyard_ratio": 0.36,
        "podium_floors": 0,
        "facade_color": "#fef9c3",
        "accent_color": "#ea580c",
        "roof_color": "#7c2d12",
    },
    "warehouse_shed": {
        "label": "Warehouse / Industrial Shed",
        "default_category": "industrial",
        "roof_style": "gable",
        "footprint_scale": 1.0,
        "balcony_depth_m": 0.0,
        "porch_depth_m": 2.2,
        "courtyard_ratio": 0.0,
        "podium_floors": 0,
        "facade_color": "#94a3b8",
        "accent_color": "#f97316",
        "roof_color": "#334155",
    },
    "highrise_residential": {
        "label": "High-Rise Residential Tower",
        "default_category": "residential",
        "roof_style": "flat",
        "footprint_scale": 0.92,
        "balcony_depth_m": 1.6,
        "porch_depth_m": 2.0,
        "courtyard_ratio": 0.0,
        "podium_floors": 0,
        "facade_color": "#e2e8f0",
        "accent_color": "#0284c7",
        "roof_color": "#1e293b",
    },
    "row_house": {
        "label": "Townhouse / Row House",
        "default_category": "residential",
        "roof_style": "gable",
        "footprint_scale": 0.85,
        "balcony_depth_m": 1.2,
        "porch_depth_m": 1.2,
        "courtyard_ratio": 0.0,
        "podium_floors": 0,
        "facade_color": "#fde68a",
        "accent_color": "#92400e",
        "roof_color": "#7c2d12",
    },
    "penthouse_villa": {
        "label": "Luxury Sky Villa / Penthouse",
        "default_category": "residential",
        "roof_style": "flat",
        "footprint_scale": 0.95,
        "balcony_depth_m": 2.1,
        "porch_depth_m": 1.8,
        "courtyard_ratio": 0.0,
        "podium_floors": 0,
        "facade_color": "#f8fafc",
        "accent_color": "#d97706",
        "roof_color": "#0f172a",
    },
    "it_tech_park": {
        "label": "IT / Tech Park Campus",
        "default_category": "commercial",
        "roof_style": "courtyard_flat",
        "footprint_scale": 1.0,
        "balcony_depth_m": 0.8,
        "porch_depth_m": 2.8,
        "courtyard_ratio": 0.30,
        "podium_floors": 0,
        "facade_color": "#38bdf8",
        "accent_color": "#0f172a",
        "roof_color": "#1e293b",
    },
    "hotel_resort": {
        "label": "Hotel / Hospitality Tower",
        "default_category": "commercial",
        "roof_style": "flat",
        "footprint_scale": 0.96,
        "balcony_depth_m": 1.6,
        "porch_depth_m": 3.0,
        "courtyard_ratio": 0.0,
        "podium_floors": 1,
        "facade_color": "#fef3c7",
        "accent_color": "#d97706",
        "roof_color": "#334155",
    },
    "restaurant_cafe": {
        "label": "Restaurant / Cafe Pavilion",
        "default_category": "commercial",
        "roof_style": "gable",
        "footprint_scale": 0.78,
        "balcony_depth_m": 0.0,
        "porch_depth_m": 2.6,
        "courtyard_ratio": 0.0,
        "podium_floors": 0,
        "facade_color": "#ffedd5",
        "accent_color": "#ea580c",
        "roof_color": "#7c2d12",
    },
    "multiplex_cinema": {
        "label": "Multiplex / Entertainment Hub",
        "default_category": "commercial",
        "roof_style": "flat",
        "footprint_scale": 1.0,
        "balcony_depth_m": 0.0,
        "porch_depth_m": 3.0,
        "courtyard_ratio": 0.0,
        "podium_floors": 0,
        "facade_color": "#1e293b",
        "accent_color": "#f59e0b",
        "roof_color": "#0f172a",
    },
    "bank_branch": {
        "label": "Bank / Financial Center",
        "default_category": "commercial",
        "roof_style": "flat",
        "footprint_scale": 0.90,
        "balcony_depth_m": 0.0,
        "porch_depth_m": 2.0,
        "courtyard_ratio": 0.0,
        "podium_floors": 0,
        "facade_color": "#e2e8f0",
        "accent_color": "#1d4ed8",
        "roof_color": "#334155",
    },
    "library_museum": {
        "label": "Library / Cultural Center",
        "default_category": "institutional",
        "roof_style": "atrium_skylight",
        "footprint_scale": 0.96,
        "balcony_depth_m": 0.0,
        "porch_depth_m": 2.6,
        "courtyard_ratio": 0.30,
        "podium_floors": 0,
        "facade_color": "#f5f5f4",
        "accent_color": "#b45309",
        "roof_color": "#44403c",
    },
    "sports_arena": {
        "label": "Indoor Sports Complex",
        "default_category": "institutional",
        "roof_style": "gable",
        "footprint_scale": 1.0,
        "balcony_depth_m": 0.0,
        "porch_depth_m": 2.4,
        "courtyard_ratio": 0.0,
        "podium_floors": 0,
        "facade_color": "#cbd5e1",
        "accent_color": "#16a34a",
        "roof_color": "#1e293b",
    },
    "factory_plant": {
        "label": "Manufacturing / Industrial Plant",
        "default_category": "industrial",
        "roof_style": "gable",
        "footprint_scale": 1.0,
        "balcony_depth_m": 0.0,
        "porch_depth_m": 2.2,
        "courtyard_ratio": 0.0,
        "podium_floors": 0,
        "facade_color": "#cbd5e1",
        "accent_color": "#f59e0b",
        "roof_color": "#475569",
    },
    "cold_storage": {
        "label": "Cold Storage Facility",
        "default_category": "industrial",
        "roof_style": "flat",
        "footprint_scale": 0.98,
        "balcony_depth_m": 0.0,
        "porch_depth_m": 2.4,
        "courtyard_ratio": 0.0,
        "podium_floors": 0,
        "facade_color": "#e0f2fe",
        "accent_color": "#0284c7",
        "roof_color": "#334155",
    },
    "parking_garage": {
        "label": "Multi-Level Parking Structure",
        "default_category": "commercial",
        "roof_style": "flat",
        "footprint_scale": 1.0,
        "balcony_depth_m": 0.0,
        "porch_depth_m": 0.0,
        "courtyard_ratio": 0.0,
        "podium_floors": 0,
        "facade_color": "#94a3b8",
        "accent_color": "#facc15",
        "roof_color": "#334155",
    },
}


def _build_floor_rooms(
    footprint_w: float,
    footprint_d: float,
    category: str,
    house_type: str,
    floor_idx: int,
    parking_stilt: bool,
) -> list[dict[str, Any]]:
    """Partition footprint into schematic rooms/spaces by building archetype."""
    if floor_idx == 0 and parking_stilt:
        bay_count = max(2, int(footprint_w // 2.7))
        bay_w = footprint_w / bay_count
        return [
            {
                "name": "Stilt / Basement Access & Lobby",
                "type": "parking",
                "x": 0.0,
                "z": 0.0,
                "width": round(footprint_w, 2),
                "depth": round(footprint_d, 2),
                "area_sqm": round(footprint_w * footprint_d, 1),
                "bays": bay_count,
                "bay_width_m": round(bay_w, 2),
            }
        ]

    if house_type == "shopping_mall":
        wing_w = round(footprint_w * 0.28, 2)
        wing_d = round(footprint_d * 0.27, 2)
        top_label = "Food Court & Multiplex" if floor_idx >= 2 else "Anchor Retail Store"
        return [
            {
                "name": top_label,
                "type": "commercial",
                "x": 0.0,
                "z": -footprint_d * 0.35,
                "width": round(footprint_w * 0.92, 2),
                "depth": wing_d,
                "area_sqm": round(footprint_w * 0.92 * wing_d, 1),
            },
            {
                "name": "Front Plaza & Atrium Entry",
                "type": "commercial",
                "x": 0.0,
                "z": footprint_d * 0.35,
                "width": round(footprint_w * 0.92, 2),
                "depth": wing_d,
                "area_sqm": round(footprint_w * 0.92 * wing_d, 1),
            },
            {
                "name": "West Boutique Shops",
                "type": "commercial",
                "x": -footprint_w * 0.35,
                "z": 0.0,
                "width": wing_w,
                "depth": round(footprint_d * 0.42, 2),
                "area_sqm": round(wing_w * footprint_d * 0.42, 1),
            },
            {
                "name": "East Shops & Escalator Core",
                "type": "core",
                "x": footprint_w * 0.35,
                "z": 0.0,
                "width": wing_w,
                "depth": round(footprint_d * 0.42, 2),
                "area_sqm": round(wing_w * footprint_d * 0.42, 1),
            },
        ]

    if house_type == "hospital_clinic":
        return [
            {
                "name": "OPD / Emergency Reception" if floor_idx == 0 else "In-Patient Wards",
                "type": "commercial",
                "x": -footprint_w * 0.22,
                "z": 0.0,
                "width": round(footprint_w * 0.52, 2),
                "depth": round(footprint_d * 0.92, 2),
                "area_sqm": round(footprint_w * footprint_d * 0.48, 1),
            },
            {
                "name": "Diagnostics / OT & Nurse Core",
                "type": "core",
                "x": footprint_w * 0.27,
                "z": 0.0,
                "width": round(footprint_w * 0.40, 2),
                "depth": round(footprint_d * 0.92, 2),
                "area_sqm": round(footprint_w * footprint_d * 0.37, 1),
            },
        ]

    if house_type == "school_campus":
        wing_w = round(footprint_w * 0.27, 2)
        wing_d = round(footprint_d * 0.26, 2)
        return [
            {
                "name": "North Lecture Hall Wing",
                "type": "commercial",
                "x": 0.0,
                "z": -footprint_d * 0.35,
                "width": round(footprint_w * 0.92, 2),
                "depth": wing_d,
                "area_sqm": round(footprint_w * 0.92 * wing_d, 1),
            },
            {
                "name": "Admin & Library Block",
                "type": "living",
                "x": 0.0,
                "z": footprint_d * 0.35,
                "width": round(footprint_w * 0.92, 2),
                "depth": wing_d,
                "area_sqm": round(footprint_w * 0.92 * wing_d, 1),
            },
            {
                "name": "West Classrooms",
                "type": "bedroom",
                "x": -footprint_w * 0.35,
                "z": 0.0,
                "width": wing_w,
                "depth": round(footprint_d * 0.40, 2),
                "area_sqm": round(wing_w * footprint_d * 0.40, 1),
            },
            {
                "name": "East Labs & Stair Core",
                "type": "core",
                "x": footprint_w * 0.35,
                "z": 0.0,
                "width": wing_w,
                "depth": round(footprint_d * 0.40, 2),
                "area_sqm": round(wing_w * footprint_d * 0.40, 1),
            },
        ]

    if house_type in ("warehouse_shed", "factory_plant", "cold_storage", "sports_arena"):
        return [
            {
                "name": "Clear-Span Main Hall / Bay",
                "type": "commercial",
                "x": -footprint_w * 0.12,
                "z": 0.0,
                "width": round(footprint_w * 0.72, 2),
                "depth": round(footprint_d * 0.92, 2),
                "area_sqm": round(footprint_w * footprint_d * 0.66, 1),
            },
            {
                "name": "Dock / Control & Services",
                "type": "core",
                "x": footprint_w * 0.37,
                "z": 0.0,
                "width": round(footprint_w * 0.22, 2),
                "depth": round(footprint_d * 0.92, 2),
                "area_sqm": round(footprint_w * footprint_d * 0.20, 1),
            },
        ]

    if house_type == "parking_garage":
        bays = max(4, int(footprint_w // 2.6) * 2)
        return [
            {
                "name": f"Parking Deck ({bays} Bays) & Ramp",
                "type": "parking",
                "x": 0.0,
                "z": 0.0,
                "width": round(footprint_w * 0.94, 2),
                "depth": round(footprint_d * 0.94, 2),
                "area_sqm": round(footprint_w * footprint_d * 0.88, 1),
            }
        ]

    if house_type == "hotel_resort":
        return [
            {
                "name": "Lobby & Banquet Hall" if floor_idx == 0 else "Guest Suites Wing A",
                "type": "living",
                "x": -footprint_w * 0.24,
                "z": 0.0,
                "width": round(footprint_w * 0.46, 2),
                "depth": round(footprint_d * 0.92, 2),
                "area_sqm": round(footprint_w * footprint_d * 0.42, 1),
            },
            {
                "name": "Restaurant / Lounge" if floor_idx == 0 else "Guest Suites Wing B",
                "type": "bedroom",
                "x": footprint_w * 0.24,
                "z": 0.0,
                "width": round(footprint_w * 0.46, 2),
                "depth": round(footprint_d * 0.92, 2),
                "area_sqm": round(footprint_w * footprint_d * 0.42, 1),
            },
        ]

    half_w = round(footprint_w / 2.0, 2)
    if category == "commercial" or (category == "mixed_use" and floor_idx <= 1):
        return [
            {
                "name": "Open Office / Retail Hall",
                "type": "commercial",
                "x": -half_w * 0.25,
                "z": 0.0,
                "width": round(footprint_w * 0.72, 2),
                "depth": round(footprint_d * 0.92, 2),
                "area_sqm": round(footprint_w * footprint_d * 0.66, 1),
            },
            {
                "name": "Core / Lifts & Washrooms",
                "type": "core",
                "x": footprint_w * 0.36,
                "z": 0.0,
                "width": round(footprint_w * 0.24, 2),
                "depth": round(footprint_d * 0.92, 2),
                "area_sqm": round(footprint_w * footprint_d * 0.22, 1),
            },
        ]

    if house_type == "courtyard_house":
        wing_w = round(footprint_w * 0.28, 2)
        wing_d = round(footprint_d * 0.26, 2)
        return [
            {
                "name": "Front Living Pavilion",
                "type": "living",
                "x": 0.0,
                "z": footprint_d * 0.36,
                "width": round(footprint_w * 0.92, 2),
                "depth": wing_d,
                "area_sqm": round(footprint_w * 0.92 * wing_d, 1),
            },
            {
                "name": "Rear Master Suite",
                "type": "bedroom",
                "x": 0.0,
                "z": -footprint_d * 0.36,
                "width": round(footprint_w * 0.92, 2),
                "depth": wing_d,
                "area_sqm": round(footprint_w * 0.92 * wing_d, 1),
            },
            {
                "name": "West Kitchen & Dining Wing",
                "type": "kitchen",
                "x": -footprint_w * 0.35,
                "z": 0.0,
                "width": wing_w,
                "depth": round(footprint_d * 0.42, 2),
                "area_sqm": round(wing_w * footprint_d * 0.42, 1),
            },
            {
                "name": "East Guest Suite Wing",
                "type": "bedroom",
                "x": footprint_w * 0.35,
                "z": 0.0,
                "width": wing_w,
                "depth": round(footprint_d * 0.42, 2),
                "area_sqm": round(wing_w * footprint_d * 0.42, 1),
            },
        ]

    if house_type == "apartment_block":
        return [
            {
                "name": "Unit A — 2BHK West",
                "type": "living",
                "x": -footprint_w * 0.26,
                "z": footprint_d * 0.23,
                "width": round(footprint_w * 0.44, 2),
                "depth": round(footprint_d * 0.46, 2),
                "area_sqm": round(footprint_w * footprint_d * 0.20, 1),
            },
            {
                "name": "Unit B — 2BHK East",
                "type": "bedroom",
                "x": footprint_w * 0.26,
                "z": footprint_d * 0.23,
                "width": round(footprint_w * 0.44, 2),
                "depth": round(footprint_d * 0.46, 2),
                "area_sqm": round(footprint_w * footprint_d * 0.20, 1),
            },
            {
                "name": "Unit C — 2BHK Rear West",
                "type": "bedroom",
                "x": -footprint_w * 0.26,
                "z": -footprint_d * 0.23,
                "width": round(footprint_w * 0.44, 2),
                "depth": round(footprint_d * 0.46, 2),
                "area_sqm": round(footprint_w * footprint_d * 0.20, 1),
            },
            {
                "name": "Central Lift & Lobby Core",
                "type": "core",
                "x": footprint_w * 0.26,
                "z": -footprint_d * 0.23,
                "width": round(footprint_w * 0.44, 2),
                "depth": round(footprint_d * 0.46, 2),
                "area_sqm": round(footprint_w * footprint_d * 0.20, 1),
            },
        ]

    if house_type == "tiny_cottage":
        return [
            {
                "name": "Open Studio Living & Kitchen",
                "type": "living",
                "x": -footprint_w * 0.22,
                "z": 0.0,
                "width": round(footprint_w * 0.52, 2),
                "depth": round(footprint_d * 0.90, 2),
                "area_sqm": round(footprint_w * footprint_d * 0.47, 1),
            },
            {
                "name": "Cozy Bedroom & Bath",
                "type": "bedroom",
                "x": footprint_w * 0.26,
                "z": 0.0,
                "width": round(footprint_w * 0.44, 2),
                "depth": round(footprint_d * 0.90, 2),
                "area_sqm": round(footprint_w * footprint_d * 0.40, 1),
            },
        ]

    if house_type == "duplex" and floor_idx >= 1:
        return [
            {
                "name": "Upper Lounge & Study",
                "type": "living",
                "x": -footprint_w * 0.22,
                "z": footprint_d * 0.22,
                "width": round(footprint_w * 0.52, 2),
                "depth": round(footprint_d * 0.48, 2),
                "area_sqm": round(footprint_w * footprint_d * 0.25, 1),
            },
            {
                "name": "Double-Height Atrium Void",
                "type": "core",
                "x": footprint_w * 0.26,
                "z": footprint_d * 0.22,
                "width": round(footprint_w * 0.42, 2),
                "depth": round(footprint_d * 0.48, 2),
                "area_sqm": round(footprint_w * footprint_d * 0.20, 1),
            },
            {
                "name": "Master Suite & Balcony",
                "type": "bedroom",
                "x": -footprint_w * 0.22,
                "z": -footprint_d * 0.22,
                "width": round(footprint_w * 0.52, 2),
                "depth": round(footprint_d * 0.46, 2),
                "area_sqm": round(footprint_w * footprint_d * 0.24, 1),
            },
            {
                "name": "Bedroom 2 & Dressing",
                "type": "bedroom",
                "x": footprint_w * 0.26,
                "z": -footprint_d * 0.22,
                "width": round(footprint_w * 0.42, 2),
                "depth": round(footprint_d * 0.46, 2),
                "area_sqm": round(footprint_w * footprint_d * 0.19, 1),
            },
        ]

    return [
        {
            "name": "Living & Dining",
            "type": "living",
            "x": -footprint_w * 0.22,
            "z": footprint_d * 0.22,
            "width": round(footprint_w * 0.52, 2),
            "depth": round(footprint_d * 0.48, 2),
            "area_sqm": round(footprint_w * footprint_d * 0.25, 1),
        },
        {
            "name": "Kitchen & Utility",
            "type": "kitchen",
            "x": footprint_w * 0.26,
            "z": footprint_d * 0.22,
            "width": round(footprint_w * 0.42, 2),
            "depth": round(footprint_d * 0.48, 2),
            "area_sqm": round(footprint_w * footprint_d * 0.20, 1),
        },
        {
            "name": "Master Bedroom",
            "type": "bedroom",
            "x": -footprint_w * 0.22,
            "z": -footprint_d * 0.22,
            "width": round(footprint_w * 0.52, 2),
            "depth": round(footprint_d * 0.46, 2),
            "area_sqm": round(footprint_w * footprint_d * 0.24, 1),
        },
        {
            "name": "Bedroom 2 & Bath",
            "type": "bedroom",
            "x": footprint_w * 0.26,
            "z": -footprint_d * 0.22,
            "width": round(footprint_w * 0.42, 2),
            "depth": round(footprint_d * 0.46, 2),
            "area_sqm": round(footprint_w * footprint_d * 0.19, 1),
        },
    ]


def generate_parametric_design(
    site: dict[str, Any],
    params: dict[str, Any],
    soil_analysis: dict[str, Any] | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Generate building design metrics, structural review indicators, and 3D model primitives."""
    plot_w = float(site["plot_width_m"])
    plot_d = float(site["plot_depth_m"])
    plot_area = float(site["plot_area_sqm"])
    slope_pct = float(site["slope_percent"])

    house_type = params.get("house_type", "modern_villa")
    style_cfg = HOUSE_STYLE_CONFIG.get(house_type, HOUSE_STYLE_CONFIG["modern_villa"])
    category = params.get("category") or style_cfg["default_category"]

    floors = int(params["floors"])
    floor_h = float(params["floor_height_m"])
    front_sb = float(params["front_setback_m"])
    side_sb = float(params["side_setback_m"])
    rear_sb = float(params["rear_setback_m"])
    parking_stilt = bool(params.get("parking_stilt", True))
    include_solar = bool(params.get("include_solar", True))
    include_rainwater = bool(params.get("include_rainwater", True))

    scale = style_cfg["footprint_scale"]
    max_fp_w = max(4.0, plot_w - 2.0 * side_sb)
    max_fp_d = max(4.0, plot_d - front_sb - rear_sb)
    footprint_w = round(max(4.0, max_fp_w * math.sqrt(scale)), 2)
    footprint_d = round(max(4.0, max_fp_d * math.sqrt(scale)), 2)

    courtyard_ratio = style_cfg["courtyard_ratio"]
    courtyard_w = round(footprint_w * courtyard_ratio, 2) if courtyard_ratio > 0 else 0.0
    courtyard_d = round(footprint_d * courtyard_ratio, 2) if courtyard_ratio > 0 else 0.0
    courtyard_area = round(courtyard_w * courtyard_d, 2)

    footprint_area = round(max(16.0, footprint_w * footprint_d - courtyard_area), 2)
    ground_coverage_pct = round((footprint_area / plot_area) * 100.0, 1)

    total_builtup_sqm = round(footprint_area * floors, 2)
    usable_floors = max(1, floors - 1) if (parking_stilt and floors > 1) else floors
    carpet_area_sqm = round(footprint_area * usable_floors * 0.78, 2)
    far_achieved = round(total_builtup_sqm / plot_area, 2)

    roof_style = style_cfg["roof_style"]
    roof_extra_h = round(min(3.4, footprint_w * 0.22), 2) if roof_style == "gable" else 1.1
    total_height_m = round(floors * floor_h + roof_extra_h, 2)

    # Structural column grid (wider span for malls, arenas & industrial sheds)
    target_span = 6.5 if house_type in ("shopping_mall", "warehouse_shed", "factory_plant", "sports_arena", "multiplex_cinema") else 4.5
    nx = max(2, int(math.ceil(footprint_w / target_span)) + 1)
    nz = max(2, int(math.ceil(footprint_d / target_span)) + 1)
    dx = footprint_w / (nx - 1)
    dz = footprint_d / (nz - 1)

    center_z = round((rear_sb - front_sb) / 2.0, 2)
    columns: list[dict[str, float]] = []
    for i in range(nx):
        cx = round(-footprint_w / 2.0 + i * dx, 2)
        for j in range(nz):
            cz = round(center_z - footprint_d / 2.0 + j * dz, 2)
            if courtyard_area > 0 and abs(cx) < courtyard_w * 0.45 and abs(cz - center_z) < courtyard_d * 0.45:
                continue
            columns.append({"x": cx, "z": cz})

    dead_load_kn_m2 = 6.2 if category == "residential" else (5.0 if house_type == "warehouse_shed" else 7.4)
    live_load_kn_m2 = 2.0 if category == "residential" else (5.0 if house_type == "shopping_mall" else 4.0)
    factored_load_kn_m2 = round(1.5 * (dead_load_kn_m2 + live_load_kn_m2), 2)
    total_building_load_kn = round(factored_load_kn_m2 * total_builtup_sqm, 1)
    avg_column_load_kn = round(total_building_load_kn / max(1, len(columns)), 1)

    parking_spaces = max(2, int(footprint_w // 2.7)) * (1 if parking_stilt else 0)
    if not parking_stilt:
        parking_spaces = max(1, int(front_sb >= 3.0) * int(plot_w // 3.0))

    solar_area_sqm = round(footprint_area * 0.38, 1) if include_solar else 0.0
    solar_kwp = round(solar_area_sqm / 8.0, 1) if include_solar else 0.0
    annual_solar_kwh = int(round(solar_kwp * 1450)) if include_solar else 0

    floor_plans = [
        {
            "floor_index": f,
            "label": "Ground / Stilt" if (f == 0 and parking_stilt) else f"Level {f + 1}",
            "elevation_m": round(f * floor_h, 2),
            "height_m": floor_h,
            "rooms": _build_floor_rooms(footprint_w, footprint_d, category, house_type, f, parking_stilt),
        }
        for f in range(floors)
    ]

    soil_rec = (
        soil_analysis.get("foundation_recommendation", "Isolated RCC Footings (verify with soil test)")
        if soil_analysis
        else "Isolated RCC Footings (preliminary)"
    )

    structural_review = {
        "column_grid": f"{nx} x {nz} ({len(columns)} columns)",
        "max_span_m": round(max(dx, dz), 2),
        "assumed_column_size_mm": "450 x 650" if house_type in ("shopping_mall", "office_tower") else ("300 x 450" if floors <= 4 else "350 x 600"),
        "assumed_slab_thickness_mm": 165 if max(dx, dz) > 5.0 else (150 if max(dx, dz) > 4.5 else 135),
        "dead_load_kn_m2": dead_load_kn_m2,
        "live_load_kn_m2": live_load_kn_m2,
        "factored_total_load_kn": total_building_load_kn,
        "avg_column_axial_load_kn": avg_column_load_kn,
        "foundation_system": soil_rec,
        "review_flags": [
            "Verify seismic lateral load resisting frame per IS 1893 (Part 1).",
            "Stilt floor soft-storey check required if ground floor has open parking."
            if parking_stilt
            else "Confirm surface parking turning radii within front setback.",
        ],
    }

    sustainability = {
        "solar_kwp": solar_kwp,
        "estimated_annual_solar_kwh": annual_solar_kwh,
        "rainwater_harvesting_enabled": include_rainwater,
        "estimated_open_green_sqm": round(max(0.0, (plot_area - footprint_area) * 0.45 + courtyard_area * 0.6), 1),
        "passive_recommendations": [
            "Orient primary fenestration north-south to reduce afternoon solar heat gain.",
            "Use low-VOC exterior paints, AAC blocks, and dual-flush low-flow fixtures.",
        ],
    }

    design_summary = {
        "variant_name": params.get("variant_name") or style_cfg["label"],
        "category": category,
        "house_type": house_type,
        "house_type_label": style_cfg["label"],
        "roof_style": roof_style,
        "floors": floors,
        "floor_height_m": floor_h,
        "footprint_width_m": footprint_w,
        "footprint_depth_m": footprint_d,
        "footprint_area_sqm": footprint_area,
        "courtyard_area_sqm": courtyard_area,
        "total_builtup_sqm": total_builtup_sqm,
        "carpet_area_sqm": carpet_area_sqm,
        "ground_coverage_pct": ground_coverage_pct,
        "far_achieved": far_achieved,
        "total_height_m": total_height_m,
        "setbacks_m": {"front": front_sb, "side": side_sb, "rear": rear_sb},
        "parking_stilt": parking_stilt,
        "parking_spaces": parking_spaces,
        "floor_plans": floor_plans,
        "structural_review": structural_review,
        "sustainability": sustainability,
    }

    utilities = {
        "storm_drain": [
            [-plot_w / 2 + 0.6, -0.35, -plot_d / 2 + 0.6],
            [plot_w / 2 - 0.6, -0.35, -plot_d / 2 + 0.6],
            [plot_w / 2 - 0.6, -0.45, plot_d / 2 - 0.4],
        ],
        "water_supply": [
            [-plot_w / 2 + 1.2, -0.55, plot_d / 2 - 0.2],
            [-footprint_w / 2 + 1.0, -0.55, center_z + footprint_d / 2],
        ],
        "sewer_line": [
            [footprint_w / 2 - 1.2, -0.75, center_z],
            [footprint_w / 2 - 1.2, -0.80, plot_d / 2 - 0.2],
        ],
    }

    model_data = {
        "plot": {
            "width_m": plot_w,
            "depth_m": plot_d,
            "slope_percent": slope_pct,
            "road_width_m": float(site["road_width_m"]),
        },
        "building": {
            "category": category,
            "house_type": house_type,
            "roof_style": roof_style,
            "roof_height_m": roof_extra_h if roof_style == "gable" else 0.9,
            "balcony_depth_m": style_cfg["balcony_depth_m"],
            "porch_depth_m": style_cfg["porch_depth_m"],
            "podium_floors": style_cfg["podium_floors"],
            "courtyard": {"width_m": courtyard_w, "depth_m": courtyard_d} if courtyard_area > 0 else None,
            "palette": {
                "facade": style_cfg["facade_color"],
                "accent": style_cfg["accent_color"],
                "roof": style_cfg["roof_color"],
            },
            "center_x": 0.0,
            "center_z": center_z,
            "width_m": footprint_w,
            "depth_m": footprint_d,
            "floors": floors,
            "floor_height_m": floor_h,
            "parking_stilt": parking_stilt,
            "include_solar": include_solar,
            "include_rainwater": include_rainwater,
            "columns": columns,
            "column_size_m": 0.48 if house_type in ("shopping_mall", "office_tower") or floors > 4 else 0.38,
            "stair_core": {
                "x": round(footprint_w * 0.34, 2),
                "z": round(center_z - footprint_d * 0.22, 2),
                "width": round(min(3.2, footprint_w * 0.22), 2),
                "depth": round(min(4.2, footprint_d * 0.28), 2),
            },
            "floor_plans": floor_plans,
        },
        "utilities": utilities,
    }
    return design_summary, model_data


def generate_design_variants(
    site: dict[str, Any],
    base_params: dict[str, Any],
    soil_analysis: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Produce residential, commercial, mall, mixed-use & institutional comparison concepts."""
    f_base = int(base_params["floors"])
    specs = [
        ("Independent House", "residential", "independent_house", 2, 3.1, False),
        ("Duplex House", "residential", "duplex", 2, 3.2, False),
        ("Modern Villa", "residential", "modern_villa", min(f_base, 3), 3.2, True),
        ("Traditional Pitched-Roof House", "residential", "traditional_pitched", 2, 3.1, False),
        ("Central Courtyard House", "residential", "courtyard_house", 2, 3.1, False),
        ("Multi-Unit Apartment Block", "residential", "apartment_block", max(4, min(f_base + 1, 6)), 3.1, True),
        ("Shopping Mall & Atrium", "commercial", "shopping_mall", 4, 4.2, True),
        ("Corporate Office Tower", "commercial", "office_tower", max(5, min(f_base + 2, 8)), 3.6, True),
        ("Showroom / Retail Plaza", "commercial", "retail_plaza", 3, 3.8, True),
        ("Mixed-Use Retail + Living", "mixed_use", "mixed_use_tower", 5, 3.3, True),
        ("Hospital / Medical Clinic", "institutional", "hospital_clinic", 3, 3.6, True),
        ("School / Academic Block", "institutional", "school_campus", 3, 3.5, False),
    ]
    variants: list[dict[str, Any]] = []
    for name, cat, htype, fl, fh, stilt in specs:
        p = {
            **base_params,
            "variant_name": name,
            "category": cat,
            "house_type": htype,
            "floors": fl,
            "floor_height_m": fh,
            "parking_stilt": stilt,
        }
        summary, _ = generate_parametric_design(site, p, soil_analysis)
        variants.append(summary)
    return variants
