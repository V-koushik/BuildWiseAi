"""End-to-end tests for BuildWise AI engines and FastAPI endpoints."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from backend.main import create_app


class BuildWiseApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        db_path = Path(self.tmp_dir.name) / "test_buildwise.db"
        self.app = create_app(db_path=db_path)
        self.client = TestClient(self.app)

    def tearDown(self) -> None:
        self.tmp_dir.cleanup()

    def test_full_vertical_slice_workflow(self) -> None:
        # 1. Health check & frontend serving
        r_health = self.client.get("/api/health")
        self.assertEqual(r_health.status_code, 200)
        self.assertEqual(r_health.json()["status"], "ok")

        r_geo = self.client.get("/api/geocode?q=Hyderabad")
        self.assertEqual(r_geo.status_code, 200)
        self.assertIn("results", r_geo.json())

        # Location profile updates soil, rainfall, cost tier & jurisdiction by coordinates
        r_hyd = self.client.get("/api/location/profile?lat=17.4401&lon=78.3489")
        r_mum = self.client.get("/api/location/profile?lat=19.0760&lon=72.8777")
        self.assertEqual(r_hyd.status_code, 200)
        self.assertEqual(r_mum.status_code, 200)
        self.assertIn("Telangana", r_hyd.json()["jurisdiction"])
        self.assertIn("Maharashtra", r_mum.json()["jurisdiction"])
        self.assertGreater(r_mum.json()["annual_rainfall_mm"], r_hyd.json()["annual_rainfall_mm"])
        self.assertNotEqual(r_hyd.json()["soil"]["bearing_capacity_kpa"], r_mum.json()["soil"]["bearing_capacity_kpa"])

        r_home = self.client.get("/")
        self.assertEqual(r_home.status_code, 200)
        self.assertIn("BuildWise AI", r_home.text)

        for asset in (
            "/src/App.js",
            "/src/services/api.js",
            "/src/maps/SiteMap.js",
            "/src/threeD/BuildingViewer.js",
            "/src/components/AnalysisPanels.js",
        ):
            r_asset = self.client.get(asset)
            self.assertEqual(r_asset.status_code, 200, f"Missing static asset {asset}")

        # 2. Create site
        site_payload = {
            "name": "Test Plot Gachibowli",
            "latitude": 17.4401,
            "longitude": 78.3489,
            "plot_width_m": 18.0,
            "plot_depth_m": 24.0,
            "road_width_m": 12.0,
            "slope_percent": 2.0,
            "annual_rainfall_mm": 820.0,
            "city": "Hyderabad",
            "zone_type": "residential",
        }
        r_site = self.client.post("/api/sites", json=site_payload)
        self.assertEqual(r_site.status_code, 200)
        site_id = r_site.json()["site"]["id"]
        self.assertEqual(r_site.json()["site"]["plot_area_sqm"], 432.0)

        # 3. Upload soil report (JSON)
        soil_doc = json.dumps(
            {
                "source_name": "BH-Test",
                "soil_type": "Red Sandy Loam",
                "clay_pct": 20.0,
                "sand_pct": 55.0,
                "silt_pct": 25.0,
                "moisture_pct": 14.0,
                "bearing_capacity_kpa": 195.0,
                "water_table_depth_m": 6.5,
            }
        ).encode("utf-8")
        r_soil = self.client.post(
            "/api/soil/upload",
            data={"site_id": str(site_id)},
            files={"file": ("soil.json", soil_doc, "application/json")},
        )
        self.assertEqual(r_soil.status_code, 200)
        self.assertEqual(r_soil.json()["analysis"]["suitability_class"], "High")

        # 4. Analyze site & retrieve suitability
        r_analyze = self.client.post(
            "/api/sites/analyze",
            json={"site_id": site_id, "fetch_live_osm": False},
        )
        self.assertEqual(r_analyze.status_code, 200)
        self.assertGreater(r_analyze.json()["suitability_score"], 60.0)

        r_suit = self.client.get(f"/api/site/suitability?site_id={site_id}")
        self.assertEqual(r_suit.status_code, 200)
        self.assertIn("drainage", r_suit.json()["analysis"])

        # 5. Generate parametric design & 3D model + variants
        r_design = self.client.post(
            "/api/design/generate",
            json={
                "site_id": site_id,
                "category": "residential",
                "floors": 4,
                "floor_height_m": 3.1,
                "front_setback_m": 3.0,
                "side_setback_m": 1.5,
                "rear_setback_m": 2.0,
                "parking_stilt": True,
                "include_solar": True,
                "include_rainwater": True,
                "compare_variants": True,
            },
        )
        self.assertEqual(r_design.status_code, 200)
        design_data = r_design.json()
        design_id = design_data["design_id"]
        self.assertEqual(len(design_data["variants"]), 12)
        self.assertEqual(design_data["model"]["building"]["floors"], 4)
        self.assertGreater(len(design_data["model"]["building"]["columns"]), 4)

        # Verify pitched-roof, courtyard, mall, and hospital archetypes
        r_pitched = self.client.put(
            "/api/model/update",
            json={"design_id": design_id, "site_id": site_id, "category": "residential", "house_type": "traditional_pitched", "floors": 2},
        )
        self.assertEqual(r_pitched.status_code, 200)
        self.assertEqual(r_pitched.json()["model"]["building"]["roof_style"], "gable")

        r_court = self.client.put(
            "/api/model/update",
            json={"design_id": design_id, "site_id": site_id, "category": "residential", "house_type": "courtyard_house", "floors": 2},
        )
        self.assertEqual(r_court.status_code, 200)
        self.assertIsNotNone(r_court.json()["model"]["building"]["courtyard"])

        r_mall = self.client.put(
            "/api/model/update",
            json={"design_id": design_id, "site_id": site_id, "category": "commercial", "house_type": "shopping_mall", "floors": 4, "floor_height_m": 4.2},
        )
        self.assertEqual(r_mall.status_code, 200)
        self.assertEqual(r_mall.json()["model"]["building"]["roof_style"], "atrium_skylight")

        r_hosp = self.client.put(
            "/api/model/update",
            json={"design_id": design_id, "site_id": site_id, "category": "institutional", "house_type": "hospital_clinic", "floors": 3},
        )
        self.assertEqual(r_hosp.status_code, 200)
        self.assertEqual(r_hosp.json()["design"]["category"], "institutional")

        r_ind = self.client.put(
            "/api/model/update",
            json={"design_id": design_id, "site_id": site_id, "category": "industrial", "house_type": "factory_plant", "floors": 2, "floor_height_m": 4.6},
        )
        self.assertEqual(r_ind.status_code, 200)
        self.assertEqual(r_ind.json()["design"]["category"], "industrial")

        r_custom = self.client.put(
            "/api/model/update",
            json={"design_id": design_id, "site_id": site_id, "category": "institutional", "house_type": "community_temple", "floors": 2, "variant_name": "Community Temple"},
        )
        self.assertEqual(r_custom.status_code, 200)
        self.assertEqual(r_custom.json()["design"]["variant_name"], "Community Temple")

        # 6. Update parametric model live
        r_update = self.client.put(
            "/api/model/update",
            json={
                "design_id": design_id,
                "site_id": site_id,
                "category": "commercial",
                "floors": 5,
                "floor_height_m": 3.4,
                "front_setback_m": 3.5,
                "side_setback_m": 2.0,
                "rear_setback_m": 2.0,
                "parking_stilt": True,
                "include_solar": True,
                "include_rainwater": True,
                "variant_name": "Updated Commercial Tower",
            },
        )
        self.assertEqual(r_update.status_code, 200)
        self.assertEqual(r_update.json()["design"]["floors"], 5)
        self.assertEqual(r_update.json()["design"]["category"], "commercial")

        # 7. Estimate cost
        r_cost = self.client.post(
            "/api/cost/estimate",
            json={"site_id": site_id, "design_id": design_id, "region_tier": "metro", "finish_grade": "standard"},
        )
        self.assertEqual(r_cost.status_code, 200)
        self.assertGreater(r_cost.json()["estimate"]["total_cost_inr"], 1_000_000)

        # 8. Legal & compliance screening
        r_legal = self.client.post(
            "/api/legal/analyze",
            json={"site_id": site_id, "design_id": design_id, "document_notes": "Sale Deed, Soil Report"},
        )
        self.assertEqual(r_legal.status_code, 200)
        self.assertGreater(len(r_legal.json()["compliance"]["rule_checks"]), 3)

        # 9. Final report formats (JSON, Markdown, HTML)
        r_rep_json = self.client.get(f"/api/reports/final?site_id={site_id}&format=json")
        self.assertEqual(r_rep_json.status_code, 200)
        self.assertEqual(r_rep_json.json()["site"]["id"], site_id)

        r_rep_md = self.client.get(f"/api/reports/final?site_id={site_id}&format=md")
        self.assertEqual(r_rep_md.status_code, 200)
        self.assertIn("BuildWise AI", r_rep_md.text)

        r_rep_html = self.client.get(f"/api/reports/final?site_id={site_id}&format=html")
        self.assertEqual(r_rep_html.status_code, 200)
        self.assertIn("<html", r_rep_html.text.lower())

    def test_csv_soil_upload_and_low_bearing_warnings(self) -> None:
        r_site = self.client.post(
            "/api/sites",
            json={
                "name": "Clay Plot",
                "latitude": 17.4,
                "longitude": 78.3,
                "plot_width_m": 12.0,
                "plot_depth_m": 15.0,
            },
        )
        site_id = r_site.json()["site"]["id"]
        csv_bytes = (
            "source_name,soil_type,clay_pct,sand_pct,silt_pct,moisture_pct,bearing_capacity_kpa,water_table_depth_m\n"
            "Lab-2,Black Cotton Clay,52,20,28,28,90,1.8\n"
        ).encode("utf-8")
        r_soil = self.client.post(
            "/api/soil/upload",
            data={"site_id": str(site_id)},
            files={"file": ("clay.csv", csv_bytes, "text/csv")},
        )
        self.assertEqual(r_soil.status_code, 200)
        analysis = r_soil.json()["analysis"]
        self.assertEqual(analysis["suitability_class"], "Restricted")
        self.assertGreaterEqual(len(analysis["risk_flags"]), 3)


if __name__ == "__main__":
    unittest.main()
