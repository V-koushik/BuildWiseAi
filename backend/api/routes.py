"""FastAPI REST endpoints for BuildWise AI."""

from __future__ import annotations

from typing import Any
import httpx
from fastapi import APIRouter, File, Form, HTTPException, Query, Request, UploadFile
from fastapi.responses import HTMLResponse, PlainTextResponse

from backend.db import Database
from backend.engines.compliance_engine import analyze_compliance
from backend.engines.cost_engine import estimate_construction_cost
from backend.engines.design_engine import generate_design_variants, generate_parametric_design
from backend.engines.drainage_engine import analyze_drainage
from backend.engines.location_engine import analyze_location_and_growth, estimate_regional_profile
from backend.engines.report_engine import build_report_html, build_report_markdown
from backend.engines.soil_engine import analyze_soil, parse_soil_report_file
from backend.models.schemas import (
    CostEstimateRequest,
    DesignGenerateRequest,
    LegalAnalyzeRequest,
    ModelUpdateRequest,
    SiteAnalyzeRequest,
    SiteCreateRequest,
    SoilInput,
)

router = APIRouter(prefix="/api", tags=["BuildWise AI"])


def _get_db(request: Request) -> Database:
    return request.app.state.db


def _require_site(db: Database, site_id: int) -> dict[str, Any]:
    site = db.get_site(site_id)
    if not site:
        raise HTTPException(status_code=404, detail=f"Site {site_id} not found.")
    return site


@router.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "BuildWise AI MVP"}


LOCAL_PLACE_FALLBACK = [
    {"display_name": "Gachibowli, Hyderabad, Telangana, India", "latitude": 17.4401, "longitude": 78.3489, "city": "Hyderabad"},
    {"display_name": "Madhapur, Hyderabad, Telangana, India", "latitude": 17.4483, "longitude": 78.3915, "city": "Hyderabad"},
    {"display_name": "Kokapet, Hyderabad, Telangana, India", "latitude": 17.3923, "longitude": 78.3292, "city": "Hyderabad"},
    {"display_name": "Kondapur, Hyderabad, Telangana, India", "latitude": 17.4622, "longitude": 78.3568, "city": "Hyderabad"},
    {"display_name": "Kothapet, Hyderabad, Telangana, India", "latitude": 17.3698, "longitude": 78.5446, "city": "Hyderabad"},
    {"display_name": "Whitefield, Bengaluru, Karnataka, India", "latitude": 12.9698, "longitude": 77.7500, "city": "Bengaluru"},
    {"display_name": "Indiranagar, Bengaluru, Karnataka, India", "latitude": 12.9784, "longitude": 77.6408, "city": "Bengaluru"},
    {"display_name": "Bandra Kurla Complex, Mumbai, Maharashtra, India", "latitude": 19.0653, "longitude": 72.8682, "city": "Mumbai"},
    {"display_name": "Hinjewadi, Pune, Maharashtra, India", "latitude": 18.5913, "longitude": 73.7389, "city": "Pune"},
    {"display_name": "OMR Perungudi, Chennai, Tamil Nadu, India", "latitude": 12.9654, "longitude": 80.2461, "city": "Chennai"},
    {"display_name": "Connaught Place, New Delhi, Delhi, India", "latitude": 28.6315, "longitude": 77.2167, "city": "New Delhi"},
]


@router.get("/geocode")
def geocode_place(q: str = Query(..., min_length=2, max_length=160)) -> dict[str, Any]:
    """Search places via OpenStreetMap Nominatim with local major-city fallback."""
    try:
        resp = httpx.get(
            "https://nominatim.openstreetmap.org/search",
            params={"q": q, "format": "jsonv2", "limit": 5, "addressdetails": 1},
            headers={"User-Agent": "BuildWise-AI-MVP/0.1"},
            timeout=6.0,
        )
        if resp.status_code == 200:
            results = []
            for item in resp.json():
                addr = item.get("address", {})
                city = addr.get("city") or addr.get("town") or addr.get("state_district") or addr.get("state") or "Unknown"
                results.append(
                    {
                        "display_name": item.get("display_name", q),
                        "latitude": float(item["lat"]),
                        "longitude": float(item["lon"]),
                        "city": city,
                    }
                )
            if results:
                return {"results": results}
    except Exception:
        pass
    q_low = q.lower()
    fallback = [p for p in LOCAL_PLACE_FALLBACK if q_low in p["display_name"].lower() or q_low in p["city"].lower()]
    return {"results": fallback}


@router.get("/location/profile")
def get_location_profile(
    lat: float = Query(..., ge=-90.0, le=90.0),
    lon: float = Query(..., ge=-180.0, le=180.0),
    city: str = Query(default="", max_length=100),
) -> dict[str, Any]:
    """Return location-derived soil, terrain, cost-tier, and compliance jurisdiction defaults."""
    return estimate_regional_profile(lat, lon, city_hint=city)


@router.post("/sites")
def create_site(payload: SiteCreateRequest, request: Request) -> dict[str, Any]:
    db = _get_db(request)
    site = db.create_site(payload.model_dump())
    return {"status": "created", "site": site}


@router.get("/sites")
def list_sites(request: Request) -> dict[str, Any]:
    db = _get_db(request)
    return {"sites": db.list_sites()}


@router.get("/sites/{site_id}")
def get_site_bundle(site_id: int, request: Request) -> dict[str, Any]:
    db = _get_db(request)
    site = _require_site(db, site_id)
    return {
        "site": site,
        "soil": db.get_latest_soil_report(site_id),
        "analysis": db.get_latest_site_analysis(site_id),
        "design": db.get_latest_design(site_id),
        "cost": db.get_latest_cost_estimate(site_id),
        "compliance": db.get_latest_compliance_result(site_id),
    }


@router.post("/soil/upload")
async def upload_soil_report(
    request: Request,
    site_id: int = Form(...),
    file: UploadFile = File(...),
) -> dict[str, Any]:
    db = _get_db(request)
    _require_site(db, site_id)
    raw = await file.read()
    if not raw:
        raise HTTPException(status_code=400, detail="Uploaded soil file is empty.")
    try:
        parsed_soil = parse_soil_report_file(file.filename or "soil_report.txt", raw)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not parse soil report: {exc}") from exc

    analysis = analyze_soil(parsed_soil)
    report_id = db.save_soil_report(site_id, parsed_soil, analysis)
    return {
        "status": "analyzed",
        "soil_report_id": report_id,
        "parameters": parsed_soil,
        "analysis": analysis,
    }


@router.post("/sites/analyze")
def analyze_site(payload: SiteAnalyzeRequest, request: Request) -> dict[str, Any]:
    db = _get_db(request)
    site = _require_site(db, payload.site_id)

    if payload.soil is not None:
        soil_params = payload.soil.model_dump()
        soil_analysis = analyze_soil(soil_params)
        db.save_soil_report(payload.site_id, soil_params, soil_analysis)
    else:
        latest_soil = db.get_latest_soil_report(payload.site_id)
        if latest_soil:
            soil_params = latest_soil
            soil_analysis = latest_soil["analysis"]
        else:
            soil_params = SoilInput().model_dump()
            soil_analysis = analyze_soil(soil_params)
            db.save_soil_report(payload.site_id, soil_params, soil_analysis)

    soil_for_drainage = {**soil_analysis, "water_table_depth_m": soil_params["water_table_depth_m"]}
    drainage = analyze_drainage(site, soil_for_drainage)
    location, growth = analyze_location_and_growth(site, fetch_live_osm=payload.fetch_live_osm)

    suitability_score = round(
        0.40 * float(soil_analysis["soil_score"])
        + 0.30 * float(location["connectivity_score"])
        + 0.30 * float(drainage["drainage_score"]),
        1,
    )
    suitability_band = (
        "High Suitability" if suitability_score >= 76.0 else ("Moderate Suitability" if suitability_score >= 56.0 else "Restricted — Further Investigation Needed")
    )

    analysis_id = db.save_site_analysis(
        payload.site_id,
        suitability_score,
        suitability_band,
        location,
        drainage,
        growth,
    )

    return {
        "analysis_id": analysis_id,
        "site_id": payload.site_id,
        "suitability_score": suitability_score,
        "suitability_band": suitability_band,
        "soil": soil_analysis,
        "location": location,
        "drainage": drainage,
        "growth": growth,
    }


@router.get("/site/suitability")
def get_site_suitability(request: Request, site_id: int = Query(...)) -> dict[str, Any]:
    db = _get_db(request)
    _require_site(db, site_id)
    analysis = db.get_latest_site_analysis(site_id)
    soil = db.get_latest_soil_report(site_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Site has not been analyzed yet. Call POST /api/sites/analyze first.")
    return {"site_id": site_id, "analysis": analysis, "soil": soil}


@router.post("/design/generate")
def generate_design(payload: DesignGenerateRequest, request: Request) -> dict[str, Any]:
    db = _get_db(request)
    site = _require_site(db, payload.site_id)
    latest_soil = db.get_latest_soil_report(payload.site_id)
    soil_analysis = latest_soil["analysis"] if latest_soil else None

    params = payload.model_dump()
    design_summary, model_data = generate_parametric_design(site, params, soil_analysis)
    design_id = db.save_building_design(payload.site_id, params, design_summary, model_data)
    variants = generate_design_variants(site, params, soil_analysis) if payload.compare_variants else []

    return {
        "design_id": design_id,
        "site_id": payload.site_id,
        "design": design_summary,
        "model": model_data,
        "variants": variants,
    }


@router.post("/model/generate")
def generate_model(payload: DesignGenerateRequest, request: Request) -> dict[str, Any]:
    return generate_design(payload, request)


@router.put("/model/update")
def update_model(payload: ModelUpdateRequest, request: Request) -> dict[str, Any]:
    db = _get_db(request)
    site = _require_site(db, payload.site_id)
    latest_soil = db.get_latest_soil_report(payload.site_id)
    soil_analysis = latest_soil["analysis"] if latest_soil else None

    params = payload.model_dump()
    design_summary, model_data = generate_parametric_design(site, params, soil_analysis)

    if payload.design_id is not None:
        updated = db.update_building_design(payload.design_id, params, design_summary, model_data)
        if updated:
            return {"design_id": updated["id"], "site_id": payload.site_id, "design": design_summary, "model": model_data}

    design_id = db.save_building_design(payload.site_id, params, design_summary, model_data)
    return {"design_id": design_id, "site_id": payload.site_id, "design": design_summary, "model": model_data}


@router.post("/cost/estimate")
def estimate_cost(payload: CostEstimateRequest, request: Request) -> dict[str, Any]:
    db = _get_db(request)
    _require_site(db, payload.site_id)
    design_row = db.get_design(payload.design_id) if payload.design_id else db.get_latest_design(payload.site_id)
    if not design_row:
        raise HTTPException(status_code=404, detail="Generate a building design before estimating cost.")
    latest_soil = db.get_latest_soil_report(payload.site_id)
    soil_analysis = latest_soil["analysis"] if latest_soil else None

    estimate = estimate_construction_cost(
        design_row["design"],
        soil_analysis,
        region_tier=payload.region_tier,
        finish_grade=payload.finish_grade,
    )
    cost_id = db.save_cost_estimate(
        payload.site_id,
        design_row["id"],
        payload.region_tier,
        payload.finish_grade,
        estimate["total_cost_inr"],
        estimate,
    )
    return {"cost_id": cost_id, "site_id": payload.site_id, "design_id": design_row["id"], "estimate": estimate}


@router.post("/legal/analyze")
def analyze_legal_compliance(payload: LegalAnalyzeRequest, request: Request) -> dict[str, Any]:
    db = _get_db(request)
    site = _require_site(db, payload.site_id)
    design_row = db.get_design(payload.design_id) if payload.design_id else db.get_latest_design(payload.site_id)
    design_summary = design_row["design"] if design_row else None

    compliance = analyze_compliance(
        site,
        design_summary,
        jurisdiction=payload.jurisdiction,
        document_notes=payload.document_notes,
    )
    comp_id = db.save_compliance_result(
        payload.site_id,
        design_row["id"] if design_row else None,
        compliance["overall_status"],
        compliance,
    )
    return {"compliance_id": comp_id, "site_id": payload.site_id, "compliance": compliance}


@router.get("/reports/final")
def get_final_report(
    request: Request,
    site_id: int = Query(...),
    format: str = Query(default="json", pattern="^(json|md|html)$"),
) -> Any:
    db = _get_db(request)
    bundle = get_site_bundle(site_id, request)
    if format == "md":
        md_text = build_report_markdown(bundle)
        return PlainTextResponse(
            md_text,
            media_type="text/markdown",
            headers={"Content-Disposition": f'attachment; filename="buildwise-report-site-{site_id}.md"'},
        )
    if format == "html":
        html_text = build_report_html(bundle)
        return HTMLResponse(
            html_text,
            headers={"Content-Disposition": f'inline; filename="buildwise-report-site-{site_id}.html"'},
        )
    return bundle
