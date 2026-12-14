"""SQLite persistence layer for BuildWise AI MVP."""

from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

ROOT_DIR = Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT_DIR / "database" / "schema.sql"
DEFAULT_DB_PATH = ROOT_DIR / "backend" / "buildwise.db"


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO-8601 format."""
    return datetime.now(timezone.utc).isoformat()


class Database:
    """Thin SQLite wrapper initialized from database/schema.sql."""

    def __init__(self, db_path: Path | str = DEFAULT_DB_PATH) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_schema()

    def init_schema(self) -> None:
        schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
        with self.connect() as conn:
            conn.executescript(schema_sql)

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def create_site(self, payload: dict[str, Any]) -> dict[str, Any]:
        now = utc_now_iso()
        plot_area = round(payload["plot_width_m"] * payload["plot_depth_m"], 2)
        with self.connect() as conn:
            proj_cur = conn.execute(
                "INSERT INTO projects (name, category, created_at) VALUES (?, ?, ?)",
                (payload.get("project_name") or f"{payload['name']} Development", payload["zone_type"], now),
            )
            project_id = proj_cur.lastrowid
            site_cur = conn.execute(
                """
                INSERT INTO sites (
                    project_id, name, latitude, longitude,
                    plot_width_m, plot_depth_m, plot_area_sqm,
                    road_width_m, slope_percent, annual_rainfall_mm,
                    city, zone_type, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    project_id,
                    payload["name"],
                    payload["latitude"],
                    payload["longitude"],
                    payload["plot_width_m"],
                    payload["plot_depth_m"],
                    plot_area,
                    payload["road_width_m"],
                    payload["slope_percent"],
                    payload["annual_rainfall_mm"],
                    payload["city"],
                    payload["zone_type"],
                    now,
                ),
            )
            site_id = site_cur.lastrowid
            row = conn.execute("SELECT * FROM sites WHERE id = ?", (site_id,)).fetchone()
        return dict(row)

    def get_site(self, site_id: int) -> dict[str, Any] | None:
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM sites WHERE id = ?", (site_id,)).fetchone()
        return dict(row) if row else None

    def list_sites(self) -> list[dict[str, Any]]:
        with self.connect() as conn:
            rows = conn.execute("SELECT * FROM sites ORDER BY id DESC").fetchall()
        return [dict(r) for r in rows]

    def save_soil_report(self, site_id: int, params: dict[str, Any], analysis: dict[str, Any]) -> int:
        now = utc_now_iso()
        with self.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO soil_reports (
                    site_id, source_name, soil_type, clay_pct, sand_pct, silt_pct,
                    moisture_pct, bearing_capacity_kpa, water_table_depth_m,
                    analysis_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    site_id,
                    params["source_name"],
                    params["soil_type"],
                    params["clay_pct"],
                    params["sand_pct"],
                    params["silt_pct"],
                    params["moisture_pct"],
                    params["bearing_capacity_kpa"],
                    params["water_table_depth_m"],
                    json.dumps(analysis),
                    now,
                ),
            )
            return int(cur.lastrowid)

    def get_latest_soil_report(self, site_id: int) -> dict[str, Any] | None:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT * FROM soil_reports WHERE site_id = ? ORDER BY id DESC LIMIT 1",
                (site_id,),
            ).fetchone()
        if not row:
            return None
        data = dict(row)
        data["analysis"] = json.loads(data.pop("analysis_json"))
        return data

    def save_site_analysis(
        self,
        site_id: int,
        suitability_score: float,
        suitability_band: str,
        location_data: dict[str, Any],
        drainage_data: dict[str, Any],
        growth_data: dict[str, Any],
    ) -> int:
        now = utc_now_iso()
        with self.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO site_analysis (
                    site_id, suitability_score, suitability_band,
                    location_json, drainage_json, growth_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    site_id,
                    suitability_score,
                    suitability_band,
                    json.dumps(location_data),
                    json.dumps(drainage_data),
                    json.dumps(growth_data),
                    now,
                ),
            )
            return int(cur.lastrowid)

    def get_latest_site_analysis(self, site_id: int) -> dict[str, Any] | None:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT * FROM site_analysis WHERE site_id = ? ORDER BY id DESC LIMIT 1",
                (site_id,),
            ).fetchone()
        if not row:
            return None
        return {
            "id": row["id"],
            "site_id": row["site_id"],
            "suitability_score": row["suitability_score"],
            "suitability_band": row["suitability_band"],
            "location": json.loads(row["location_json"]),
            "drainage": json.loads(row["drainage_json"]),
            "growth": json.loads(row["growth_json"]),
            "created_at": row["created_at"],
        }

    def save_building_design(
        self,
        site_id: int,
        design_params: dict[str, Any],
        design_summary: dict[str, Any],
        model_data: dict[str, Any],
    ) -> int:
        now = utc_now_iso()
        with self.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO building_designs (
                    site_id, variant_name, category, floors, floor_height_m,
                    ground_coverage_pct, parking_spaces, include_solar, include_rainwater,
                    design_json, model_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    site_id,
                    design_params.get("variant_name", "Primary Concept"),
                    design_params["category"],
                    design_params["floors"],
                    design_params["floor_height_m"],
                    design_summary["ground_coverage_pct"],
                    design_summary["parking_spaces"],
                    int(design_params.get("include_solar", True)),
                    int(design_params.get("include_rainwater", True)),
                    json.dumps(design_summary),
                    json.dumps(model_data),
                    now,
                ),
            )
            return int(cur.lastrowid)

    def update_building_design(
        self,
        design_id: int,
        design_params: dict[str, Any],
        design_summary: dict[str, Any],
        model_data: dict[str, Any],
    ) -> dict[str, Any] | None:
        with self.connect() as conn:
            conn.execute(
                """
                UPDATE building_designs
                SET variant_name = ?, category = ?, floors = ?, floor_height_m = ?,
                    ground_coverage_pct = ?, parking_spaces = ?, include_solar = ?,
                    include_rainwater = ?, design_json = ?, model_json = ?
                WHERE id = ?
                """,
                (
                    design_params.get("variant_name", "Updated Concept"),
                    design_params["category"],
                    design_params["floors"],
                    design_params["floor_height_m"],
                    design_summary["ground_coverage_pct"],
                    design_summary["parking_spaces"],
                    int(design_params.get("include_solar", True)),
                    int(design_params.get("include_rainwater", True)),
                    json.dumps(design_summary),
                    json.dumps(model_data),
                    design_id,
                ),
            )
            row = conn.execute("SELECT * FROM building_designs WHERE id = ?", (design_id,)).fetchone()
        if not row:
            return None
        return self._decode_design_row(row)

    def get_latest_design(self, site_id: int) -> dict[str, Any] | None:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT * FROM building_designs WHERE site_id = ? ORDER BY id DESC LIMIT 1",
                (site_id,),
            ).fetchone()
        return self._decode_design_row(row) if row else None

    def get_design(self, design_id: int) -> dict[str, Any] | None:
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM building_designs WHERE id = ?", (design_id,)).fetchone()
        return self._decode_design_row(row) if row else None

    @staticmethod
    def _decode_design_row(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "id": row["id"],
            "site_id": row["site_id"],
            "variant_name": row["variant_name"],
            "category": row["category"],
            "floors": row["floors"],
            "floor_height_m": row["floor_height_m"],
            "ground_coverage_pct": row["ground_coverage_pct"],
            "parking_spaces": row["parking_spaces"],
            "include_solar": bool(row["include_solar"]),
            "include_rainwater": bool(row["include_rainwater"]),
            "design": json.loads(row["design_json"]),
            "model": json.loads(row["model_json"]),
            "created_at": row["created_at"],
        }

    def save_cost_estimate(
        self,
        site_id: int,
        design_id: int | None,
        region_tier: str,
        finish_grade: str,
        total_cost_inr: float,
        estimate_data: dict[str, Any],
    ) -> int:
        now = utc_now_iso()
        with self.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO cost_estimates (
                    site_id, design_id, region_tier, finish_grade,
                    total_cost_inr, estimate_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (site_id, design_id, region_tier, finish_grade, total_cost_inr, json.dumps(estimate_data), now),
            )
            return int(cur.lastrowid)

    def get_latest_cost_estimate(self, site_id: int) -> dict[str, Any] | None:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT * FROM cost_estimates WHERE site_id = ? ORDER BY id DESC LIMIT 1",
                (site_id,),
            ).fetchone()
        if not row:
            return None
        return {
            "id": row["id"],
            "site_id": row["site_id"],
            "design_id": row["design_id"],
            "region_tier": row["region_tier"],
            "finish_grade": row["finish_grade"],
            "total_cost_inr": row["total_cost_inr"],
            "estimate": json.loads(row["estimate_json"]),
            "created_at": row["created_at"],
        }

    def save_compliance_result(
        self,
        site_id: int,
        design_id: int | None,
        overall_status: str,
        checklist_data: dict[str, Any],
    ) -> int:
        now = utc_now_iso()
        with self.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO compliance_results (
                    site_id, design_id, overall_status, checklist_json, created_at
                ) VALUES (?, ?, ?, ?, ?)
                """,
                (site_id, design_id, overall_status, json.dumps(checklist_data), now),
            )
            return int(cur.lastrowid)

    def get_latest_compliance_result(self, site_id: int) -> dict[str, Any] | None:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT * FROM compliance_results WHERE site_id = ? ORDER BY id DESC LIMIT 1",
                (site_id,),
            ).fetchone()
        if not row:
            return None
        return {
            "id": row["id"],
            "site_id": row["site_id"],
            "design_id": row["design_id"],
            "overall_status": row["overall_status"],
            "compliance": json.loads(row["checklist_json"]),
            "created_at": row["created_at"],
        }
