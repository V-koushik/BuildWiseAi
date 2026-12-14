"""Pydantic request and response models for BuildWise AI."""

from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, Field


ZoneType = Literal["residential", "commercial", "mixed_use", "institutional", "industrial"]
HouseType = str
FinishGrade = Literal["economy", "standard", "premium"]
RegionTier = Literal["metro", "tier2", "semi_urban"]


class SiteCreateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    project_name: str | None = Field(default=None, max_length=120)
    latitude: float = Field(..., ge=-90.0, le=90.0)
    longitude: float = Field(..., ge=-180.0, le=180.0)
    plot_width_m: float = Field(..., ge=6.0, le=500.0)
    plot_depth_m: float = Field(..., ge=6.0, le=500.0)
    road_width_m: float = Field(default=12.0, ge=3.0, le=80.0)
    slope_percent: float = Field(default=2.5, ge=0.0, le=45.0)
    annual_rainfall_mm: float = Field(default=820.0, ge=50.0, le=5000.0)
    city: str = Field(default="Hyderabad", min_length=2, max_length=80)
    zone_type: ZoneType = "residential"


class SoilInput(BaseModel):
    source_name: str = Field(default="Site Screening Estimate", max_length=120)
    soil_type: str = Field(default="Red Sandy Loam", max_length=80)
    clay_pct: float = Field(default=24.0, ge=0.0, le=100.0)
    sand_pct: float = Field(default=50.0, ge=0.0, le=100.0)
    silt_pct: float = Field(default=26.0, ge=0.0, le=100.0)
    moisture_pct: float = Field(default=15.0, ge=0.0, le=80.0)
    bearing_capacity_kpa: float = Field(default=175.0, ge=30.0, le=800.0)
    water_table_depth_m: float = Field(default=6.0, ge=0.2, le=60.0)


class SiteAnalyzeRequest(BaseModel):
    site_id: int
    soil: SoilInput | None = None
    fetch_live_osm: bool = False


class DesignGenerateRequest(BaseModel):
    site_id: int
    category: ZoneType = "residential"
    house_type: HouseType = "modern_villa"
    floors: int = Field(default=3, ge=1, le=20)
    floor_height_m: float = Field(default=3.1, ge=2.6, le=4.8)
    front_setback_m: float = Field(default=3.0, ge=1.0, le=20.0)
    side_setback_m: float = Field(default=1.5, ge=0.5, le=15.0)
    rear_setback_m: float = Field(default=2.0, ge=0.5, le=15.0)
    parking_stilt: bool = True
    include_solar: bool = True
    include_rainwater: bool = True
    compare_variants: bool = True


class ModelUpdateRequest(BaseModel):
    design_id: int | None = None
    site_id: int
    category: ZoneType = "residential"
    house_type: HouseType = "modern_villa"
    floors: int = Field(default=3, ge=1, le=20)
    floor_height_m: float = Field(default=3.1, ge=2.6, le=4.8)
    front_setback_m: float = Field(default=3.0, ge=1.0, le=20.0)
    side_setback_m: float = Field(default=1.5, ge=0.5, le=15.0)
    rear_setback_m: float = Field(default=2.0, ge=0.5, le=15.0)
    parking_stilt: bool = True
    include_solar: bool = True
    include_rainwater: bool = True
    variant_name: str = Field(default="Custom Parametric Concept", max_length=80)


class CostEstimateRequest(BaseModel):
    site_id: int
    design_id: int | None = None
    region_tier: RegionTier = "metro"
    finish_grade: FinishGrade = "standard"


class LegalAnalyzeRequest(BaseModel):
    site_id: int
    design_id: int | None = None
    jurisdiction: str = Field(default="Telangana (TG-bPASS / G.O.Ms.No.168 Reference)", max_length=120)
    document_notes: str = Field(default="", max_length=4000)


class GenericMessage(BaseModel):
    status: str
    data: dict[str, Any]
