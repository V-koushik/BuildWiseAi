"""Unified planning report generator (JSON, Markdown, and printable HTML)."""

from __future__ import annotations

from datetime import datetime, timezone
from html import escape
from typing import Any


def build_report_markdown(bundle: dict[str, Any]) -> str:
    site = bundle["site"]
    soil = bundle.get("soil")
    analysis = bundle.get("analysis")
    design = bundle.get("design")
    cost = bundle.get("cost")
    compliance = bundle.get("compliance")
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    lines = [
        f"# BuildWise AI — Site & Building Development Report",
        f"**Project / Site:** {site['name']} ({site['city']})  ",
        f"**Generated:** {generated_at}  ",
        f"**Coordinates:** {site['latitude']:.5f}, {site['longitude']:.5f}  ",
        f"**Plot Size:** {site['plot_width_m']} m × {site['plot_depth_m']} m ({site['plot_area_sqm']} m²)  ",
        "",
        "> **Engineering Notice:** Preliminary decision-support report only. Geotechnical, structural, drainage, cost, and statutory approvals must be completed by qualified licensed professionals.",
        "",
    ]

    if analysis:
        lines.extend(
            [
                "## 1. Site Suitability & Intelligence",
                f"- **Overall Suitability Score:** {analysis['suitability_score']} / 100 ({analysis['suitability_band']})",
                f"- **Road Access:** {analysis['location']['road_access_class']} ({site['road_width_m']} m road)",
                f"- **Growth Screening:** {analysis['growth']['development_potential']} (Index: {analysis['growth']['growth_index']}/100)",
                f"- **Drainage & Flood Risk:** {analysis['drainage']['flood_waterlogging_risk']} ({analysis['drainage']['slope_classification']})",
                f"- **Peak Runoff Estimate:** {analysis['drainage']['estimated_peak_runoff_m3_hr']} m³/hr | Recommended RWH Tank: {analysis['drainage']['rainwater_harvesting']['recommended_storage_tank_liters']:,} L",
                "",
            ]
        )

    if soil:
        sa = soil["analysis"]
        lines.extend(
            [
                "## 2. Soil & Geotechnical Screening",
                f"- **Soil Type:** {soil['soil_type']} (Source: {soil['source_name']})",
                f"- **Composition (Clay / Sand / Silt):** {soil['clay_pct']}% / {soil['sand_pct']}% / {soil['silt_pct']}%",
                f"- **Bearing Capacity Input:** {soil['bearing_capacity_kpa']} kPa | Water Table: {soil['water_table_depth_m']} m",
                f"- **Screening Class:** {sa['suitability_class']} (Score: {sa['soil_score']}/100)",
                f"- **Preliminary Foundation Guidance:** {sa['foundation_recommendation']}",
                "",
            ]
        )

    if design:
        d = design["design"]
        sr = d["structural_review"]
        lines.extend(
            [
                "## 3. Preliminary Building & Structural Concept",
                f"- **Concept:** {d['variant_name']} ({d['category']}, {d['floors']} floors, height {d['total_height_m']} m)",
                f"- **Footprint:** {d['footprint_width_m']} m × {d['footprint_depth_m']} m ({d['footprint_area_sqm']} m², {d['ground_coverage_pct']}% coverage)",
                f"- **Total Built-up Area:** {d['total_builtup_sqm']} m² | FAR: {d['far_achieved']}",
                f"- **Structural Grid:** {sr['column_grid']} | Max Span: {sr['max_span_m']} m | Factored Load: {sr['factored_total_load_kn']} kN",
                f"- **Sustainability:** {d['sustainability']['solar_kwp']} kWp Solar (~{d['sustainability']['estimated_annual_solar_kwh']} kWh/yr)",
                "",
            ]
        )

    if cost:
        c = cost["estimate"]
        lines.extend(
            [
                "## 4. Indicative Cost Estimation",
                f"- **Estimated Total Budget:** INR {c['total_cost_inr']:,.0f} (₹{c['total_cost_lakhs']} Lakhs)",
                f"- **Effective Unit Rate:** INR {c['effective_rate_inr_per_sqm']:,.0f} / m² (INR {c['effective_rate_inr_per_sqft']:,.0f} / sq.ft)",
                "",
                "| BOQ Item | Share | Indicative Amount (INR) |",
                "|---|---:|---:|",
            ]
        )
        for item in c["boq_breakdown"]:
            lines.append(f"| {item['item']} | {item['share_pct']}% | {item['amount_inr']:,.0f} |")
        lines.append("")

    if compliance:
        comp = compliance["compliance"]
        lines.extend(
            [
                "## 5. Regulatory & Compliance Screening",
                f"- **Jurisdiction Reference:** {comp['jurisdiction']}",
                f"- **Overall Screening Status:** {comp['overall_status']}",
                "",
            ]
        )
        for chk in comp["rule_checks"]:
            lines.append(f"- **{chk['rule']}:** {chk['status']} (Proposed: {chk['proposed']} | Reference: {chk['required']})")
        lines.append("")

    return "\n".join(lines)


def build_report_html(bundle: dict[str, Any]) -> str:
    site = bundle["site"]
    analysis = bundle.get("analysis")
    soil = bundle.get("soil")
    design = bundle.get("design")
    cost = bundle.get("cost")
    compliance = bundle.get("compliance")

    boq_rows = ""
    if cost:
        for item in cost["estimate"]["boq_breakdown"]:
            boq_rows += (
                f"<tr><td>{escape(item['item'])}</td>"
                f"<td style='text-align:right'>{item['share_pct']}%</td>"
                f"<td style='text-align:right'>₹{item['amount_inr']:,.0f}</td></tr>"
            )

    comp_rows = ""
    if compliance:
        for chk in compliance["compliance"]["rule_checks"]:
            comp_rows += (
                f"<tr><td>{escape(chk['rule'])}</td>"
                f"<td>{escape(chk['required'])}</td>"
                f"<td>{escape(chk['proposed'])}</td>"
                f"<td><strong>{escape(chk['status'])}</strong></td></tr>"
            )

    suit_score = f"{analysis['suitability_score']} / 100 ({analysis['suitability_band']})" if analysis else "Not analyzed"
    soil_summary = (
        f"{soil['soil_type']} · {soil['bearing_capacity_kpa']} kPa · {soil['analysis']['foundation_recommendation']}"
        if soil
        else "No soil record"
    )
    design_summary = (
        f"{design['design']['variant_name']} · {design['design']['floors']} Floors · {design['design']['total_builtup_sqm']} m² BUA"
        if design
        else "No building model generated"
    )
    cost_summary = (
        f"₹{cost['estimate']['total_cost_inr']:,.0f} (₹{cost['estimate']['total_cost_lakhs']} Lakhs)"
        if cost
        else "Not estimated"
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>BuildWise AI Report - {escape(site['name'])}</title>
<style>
  body {{ font-family: Segoe UI, system-ui, sans-serif; margin: 32px auto; max-width: 920px; color: #0f172a; line-height: 1.5; }}
  h1, h2 {{ color: #0f172a; border-bottom: 1px solid #e2e8f0; padding-bottom: 6px; }}
  .banner {{ background: #fef3c7; border-left: 4px solid #d97706; padding: 12px 16px; border-radius: 6px; margin-bottom: 20px; }}
  .grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 14px; margin: 16px 0; }}
  .card {{ border: 1px solid #cbd5e1; border-radius: 8px; padding: 14px; background: #f8fafc; }}
  table {{ width: 100%; border-collapse: collapse; margin: 12px 0; }}
  th, td {{ border: 1px solid #cbd5e1; padding: 8px 10px; text-align: left; }}
  th {{ background: #f1f5f9; }}
</style>
</head>
<body>
  <h1>BuildWise AI — Preliminary Development Report</h1>
  <div class="banner">
    <strong>Engineering Disclaimer:</strong> Conceptual planning & screening output only. Verify geotechnical bearing capacity, structural calculations, drainage, BOQ rates, and local municipal permits with licensed professionals.
  </div>
  <div class="grid">
    <div class="card"><strong>Site:</strong><br/>{escape(site['name'])} ({escape(site['city'])})<br/>{site['plot_width_m']}m × {site['plot_depth_m']}m ({site['plot_area_sqm']} m²)</div>
    <div class="card"><strong>Site Suitability:</strong><br/>{escape(suit_score)}</div>
    <div class="card"><strong>Soil & Foundation:</strong><br/>{escape(soil_summary)}</div>
    <div class="card"><strong>Building Concept:</strong><br/>{escape(design_summary)}</div>
  </div>
  <h2>Indicative Cost Summary: {escape(cost_summary)}</h2>
  <table>
    <thead><tr><th>BOQ Package</th><th style="text-align:right">Share</th><th style="text-align:right">Indicative Cost</th></tr></thead>
    <tbody>{boq_rows or "<tr><td colspan='3'>No cost estimate run yet.</td></tr>"}</tbody>
  </table>
  <h2>Regulatory & Compliance Checklist</h2>
  <table>
    <thead><tr><th>Rule</th><th>Reference</th><th>Proposed</th><th>Status</th></tr></thead>
    <tbody>{comp_rows or "<tr><td colspan='4'>No compliance analysis run yet.</td></tr>"}</tbody>
  </table>
</body>
</html>"""
