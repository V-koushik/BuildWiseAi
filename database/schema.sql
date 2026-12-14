-- BuildWise AI Vertical Slice Schema (SQLite compatible, PostgreSQL/PostGIS ready)

CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT 'residential',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sites (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    plot_width_m REAL NOT NULL,
    plot_depth_m REAL NOT NULL,
    plot_area_sqm REAL NOT NULL,
    road_width_m REAL NOT NULL DEFAULT 12.0,
    slope_percent REAL NOT NULL DEFAULT 2.5,
    annual_rainfall_mm REAL NOT NULL DEFAULT 820.0,
    city TEXT NOT NULL DEFAULT 'Hyderabad',
    zone_type TEXT NOT NULL DEFAULT 'residential',
    created_at TEXT NOT NULL,
    FOREIGN KEY (project_id) REFERENCES projects(id)
);

CREATE TABLE IF NOT EXISTS soil_reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    site_id INTEGER NOT NULL,
    source_name TEXT NOT NULL,
    soil_type TEXT NOT NULL,
    clay_pct REAL NOT NULL,
    sand_pct REAL NOT NULL,
    silt_pct REAL NOT NULL,
    moisture_pct REAL NOT NULL,
    bearing_capacity_kpa REAL NOT NULL,
    water_table_depth_m REAL NOT NULL,
    analysis_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (site_id) REFERENCES sites(id)
);

CREATE TABLE IF NOT EXISTS site_analysis (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    site_id INTEGER NOT NULL,
    suitability_score REAL NOT NULL,
    suitability_band TEXT NOT NULL,
    location_json TEXT NOT NULL,
    drainage_json TEXT NOT NULL,
    growth_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (site_id) REFERENCES sites(id)
);

CREATE TABLE IF NOT EXISTS building_designs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    site_id INTEGER NOT NULL,
    variant_name TEXT NOT NULL,
    category TEXT NOT NULL,
    floors INTEGER NOT NULL,
    floor_height_m REAL NOT NULL,
    ground_coverage_pct REAL NOT NULL,
    parking_spaces INTEGER NOT NULL,
    include_solar INTEGER NOT NULL DEFAULT 1,
    include_rainwater INTEGER NOT NULL DEFAULT 1,
    design_json TEXT NOT NULL,
    model_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (site_id) REFERENCES sites(id)
);

CREATE TABLE IF NOT EXISTS cost_estimates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    site_id INTEGER NOT NULL,
    design_id INTEGER,
    region_tier TEXT NOT NULL,
    finish_grade TEXT NOT NULL,
    total_cost_inr REAL NOT NULL,
    estimate_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (site_id) REFERENCES sites(id)
);

CREATE TABLE IF NOT EXISTS compliance_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    site_id INTEGER NOT NULL,
    design_id INTEGER,
    overall_status TEXT NOT NULL,
    checklist_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (site_id) REFERENCES sites(id)
);
