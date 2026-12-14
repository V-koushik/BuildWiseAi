import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import htm from "htm";
import { api } from "./services/api.js?v=8";
import { SiteMap } from "./maps/SiteMap.js?v=8";
import { BuildingViewer } from "./threeD/BuildingViewer.js?v=8";
import {
  CostAndVariantsPanel,
  FinalReportPanel,
  SiteIntelligencePanel,
  StructuralAndCompliancePanel,
} from "./components/AnalysisPanels.js?v=8";

const html = htm.bind(React.createElement);

const PRESETS = [
  { label: "Hyderabad — Gachibowli (18x24m)", city: "Hyderabad", lat: 17.4401, lon: 78.3489, w: 18, d: 24, road: 12, rain: 820 },
  { label: "Hyderabad — Kokapet (24x30m)", city: "Hyderabad", lat: 17.3923, lon: 78.3292, w: 24, d: 30, road: 18, rain: 820 },
  { label: "Bengaluru — Whitefield (15x20m)", city: "Bengaluru", lat: 12.9698, lon: 77.75, w: 15, d: 20, road: 12, rain: 970 },
];

const BUILDING_TYPES = [
  { id: "independent_house", label: "Independent House", category: "residential", floors: 2, fh: 3.1, stilt: false, tags: "home bungalow individual standalone" },
  { id: "duplex", label: "Duplex House", category: "residential", floors: 2, fh: 3.2, stilt: false, tags: "home two story family" },
  { id: "modern_villa", label: "Modern Villa", category: "residential", floors: 3, fh: 3.2, stilt: true, tags: "luxury home contemporary" },
  { id: "traditional_pitched", label: "Pitched Roof Home", category: "residential", floors: 2, fh: 3.1, stilt: false, tags: "gable sloped roof heritage" },
  { id: "courtyard_house", label: "Courtyard House", category: "residential", floors: 2, fh: 3.1, stilt: false, tags: "atrium garden traditional" },
  { id: "apartment_block", label: "Apartment Block", category: "residential", floors: 5, fh: 3.1, stilt: true, tags: "flats condo multi family residential" },
  { id: "highrise_residential", label: "High-Rise Tower", category: "residential", floors: 10, fh: 3.1, stilt: true, tags: "skyscraper flats condo residential" },
  { id: "row_house", label: "Townhouse / Row House", category: "residential", floors: 3, fh: 3.0, stilt: false, tags: "townhome residential" },
  { id: "penthouse_villa", label: "Sky Villa / Penthouse", category: "residential", floors: 4, fh: 3.4, stilt: true, tags: "luxury terrace" },
  { id: "tiny_cottage", label: "Eco Cottage", category: "residential", floors: 1, fh: 3.0, stilt: false, tags: "tiny house cabin studio" },
  { id: "shopping_mall", label: "Shopping Mall", category: "commercial", floors: 4, fh: 4.2, stilt: true, tags: "atrium retail complex multiplex shops" },
  { id: "office_tower", label: "Office Tower", category: "commercial", floors: 6, fh: 3.6, stilt: true, tags: "corporate business workplace" },
  { id: "it_tech_park", label: "IT / Tech Park", category: "commercial", floors: 7, fh: 3.8, stilt: true, tags: "software campus corporate" },
  { id: "retail_plaza", label: "Retail / Showroom", category: "commercial", floors: 3, fh: 3.8, stilt: true, tags: "shop store market commercial" },
  { id: "hotel_resort", label: "Hotel / Resort", category: "commercial", floors: 6, fh: 3.4, stilt: true, tags: "hospitality lodge rooms stay" },
  { id: "restaurant_cafe", label: "Restaurant / Cafe", category: "commercial", floors: 1, fh: 3.8, stilt: false, tags: "dining food court eatery" },
  { id: "multiplex_cinema", label: "Multiplex / Cinema", category: "commercial", floors: 3, fh: 4.5, stilt: true, tags: "theater entertainment auditorium" },
  { id: "bank_branch", label: "Bank / Finance Hub", category: "commercial", floors: 2, fh: 3.5, stilt: true, tags: "branch office finance" },
  { id: "mixed_use_tower", label: "Mixed-Use Complex", category: "mixed_use", floors: 5, fh: 3.3, stilt: true, tags: "retail apartments office podium" },
  { id: "hospital_clinic", label: "Hospital / Clinic", category: "institutional", floors: 3, fh: 3.6, stilt: true, tags: "medical healthcare pharmacy" },
  { id: "school_campus", label: "School / College", category: "institutional", floors: 3, fh: 3.5, stilt: false, tags: "university education academy" },
  { id: "library_museum", label: "Library / Museum", category: "institutional", floors: 2, fh: 4.0, stilt: false, tags: "cultural civic community hall" },
  { id: "sports_arena", label: "Sports Complex", category: "institutional", floors: 1, fh: 4.8, stilt: false, tags: "stadium gym indoor arena" },
  { id: "warehouse_shed", label: "Warehouse / Godown", category: "industrial", floors: 1, fh: 4.8, stilt: false, tags: "logistics storage shed" },
  { id: "factory_plant", label: "Factory / Plant", category: "industrial", floors: 2, fh: 4.6, stilt: false, tags: "manufacturing workshop industrial" },
  { id: "cold_storage", label: "Cold Storage", category: "industrial", floors: 1, fh: 4.5, stilt: false, tags: "chiller agri warehouse" },
  { id: "parking_garage", label: "Parking Structure", category: "commercial", floors: 4, fh: 3.0, stilt: true, tags: "mlcp car garage deck" },
];

function App() {
  const [activeTab, setActiveTab] = useState("3d");
  const [busy, setBusy] = useState(false);
  const [uploadingSoil, setUploadingSoil] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");
  const [statusMsg, setStatusMsg] = useState("Ready — adjust site or building parameters and click Run Full Pipeline.");

  // Site & soil inputs
  const [siteId, setSiteId] = useState(null);
  const [siteForm, setSiteForm] = useState({
    name: "Plot A-14 — Gachibowli",
    city: "Hyderabad",
    latitude: 17.4401,
    longitude: 78.3489,
    plot_width_m: 18,
    plot_depth_m: 24,
    road_width_m: 12,
    slope_percent: 2.2,
    annual_rainfall_mm: 820,
    zone_type: "residential",
  });

  const [soilForm, setSoilForm] = useState({
    source_name: "Initial Site Estimate",
    soil_type: "Red Sandy Loam",
    clay_pct: 22,
    sand_pct: 54,
    silt_pct: 24,
    moisture_pct: 14,
    bearing_capacity_kpa: 185,
    water_table_depth_m: 6.2,
  });

  // Parametric 3D design inputs
  const [designForm, setDesignForm] = useState({
    category: "residential",
    house_type: "modern_villa",
    floors: 3,
    floor_height_m: 3.1,
    front_setback_m: 3.0,
    side_setback_m: 1.5,
    rear_setback_m: 2.0,
    parking_stilt: true,
    include_solar: true,
    include_rainwater: true,
    variant_name: "Modern Villa",
  });

  const [regionTier, setRegionTier] = useState("metro");
  const [finishGrade, setFinishGrade] = useState("standard");
  const [jurisdiction, setJurisdiction] = useState("Telangana (TG-bPASS / G.O.Ms.No.168 Reference)");
  const [docNotes, setDocNotes] = useState("Sale Deed, Survey FMB, Soil Report");
  const [fetchLiveOsm, setFetchLiveOsm] = useState(false);
  const [autoSyncMap, setAutoSyncMap] = useState(true);
  const [typeFilter, setTypeFilter] = useState("all");
  const [buildingSearch, setBuildingSearch] = useState("");

  // Results state
  const [analysis, setAnalysis] = useState(null);
  const [designId, setDesignId] = useState(null);
  const [designSummary, setDesignSummary] = useState(null);
  const [modelData, setModelData] = useState(null);
  const [variants, setVariants] = useState([]);
  const [costEstimate, setCostEstimate] = useState(null);
  const [compliance, setCompliance] = useState(null);
  const [reportMarkdown, setReportMarkdown] = useState("");

  // Run full pipeline on initial mount for instant vertical-slice experience
  useEffect(() => {
    runFullPipeline();
  }, []);

  async function runFullPipeline({
    site = siteForm,
    soil = soilForm,
    design = designForm,
    region = regionTier,
    grade = finishGrade,
    juris = jurisdiction,
    liveOsm = fetchLiveOsm,
  } = {}) {
    setBusy(true);
    setErrorMsg("");
    try {
      setStatusMsg(`Analyzing ${site.name} — soil, drainage, structure, cost & compliance...`);
      const siteRes = await api.createSite(site);
      const newSiteId = siteRes.site.id;
      setSiteId(newSiteId);

      const analysisRes = await api.analyzeSite({
        site_id: newSiteId,
        soil,
        fetch_live_osm: liveOsm,
      });
      setAnalysis(analysisRes);

      const designRes = await api.generateDesign({
        site_id: newSiteId,
        ...design,
        compare_variants: true,
      });
      setDesignId(designRes.design_id);
      setDesignSummary(designRes.design);
      setModelData(designRes.model);
      setVariants(designRes.variants || []);

      const costRes = await api.estimateCost({
        site_id: newSiteId,
        design_id: designRes.design_id,
        region_tier: region,
        finish_grade: grade,
      });
      setCostEstimate(costRes.estimate);

      const legalRes = await api.analyzeLegal({
        site_id: newSiteId,
        design_id: designRes.design_id,
        jurisdiction: juris,
        document_notes: docNotes,
      });
      setCompliance(legalRes.compliance);

      const md = await api.getReportMarkdown(newSiteId);
      setReportMarkdown(md);
      setStatusMsg(
        `Updated all modules for ${site.city} — Suitability ${analysisRes.suitability_score}/100 · Est. ₹${costRes.estimate.total_cost_lakhs}L`
      );
    } catch (err) {
      setErrorMsg(err.message || "Pipeline execution failed.");
      setStatusMsg("Error encountered.");
    } finally {
      setBusy(false);
    }
  }

  async function handleMapLocationSelect(lat, lon, meta = null) {
    setStatusMsg(`Loading regional profile for ${lat.toFixed(4)}, ${lon.toFixed(4)}...`);
    try {
      const profile = await api.getLocationProfile(lat, lon, meta?.city || "");
      const nextSite = {
        ...siteForm,
        latitude: lat,
        longitude: lon,
        city: meta?.city || profile.city,
        name: meta?.name ? `${meta.name} (${profile.city})` : profile.site_name,
        slope_percent: profile.slope_percent,
        annual_rainfall_mm: profile.annual_rainfall_mm,
        road_width_m: profile.road_width_m,
      };
      const nextSoil = { ...profile.soil };
      const nextRegion = profile.region_tier;
      const nextJuris = profile.jurisdiction;

      setSiteForm(nextSite);
      setSoilForm(nextSoil);
      setRegionTier(nextRegion);
      setJurisdiction(nextJuris);

      if (autoSyncMap) {
        await runFullPipeline({
          site: nextSite,
          soil: nextSoil,
          design: designForm,
          region: nextRegion,
          grade: finishGrade,
          juris: nextJuris,
        });
      }
    } catch (err) {
      const fallbackSite = {
        ...siteForm,
        latitude: lat,
        longitude: lon,
        ...(meta?.name ? { name: meta.name } : {}),
        ...(meta?.city ? { city: meta.city } : {}),
      };
      setSiteForm(fallbackSite);
      if (autoSyncMap) {
        await runFullPipeline({ site: fallbackSite });
      }
    }
  }

  async function updateLiveModel(nextDesignForm) {
    setDesignForm(nextDesignForm);
    if (!siteId) return;
    try {
      const res = await api.updateModel({
        site_id: siteId,
        design_id: designId,
        ...nextDesignForm,
      });
      setDesignId(res.design_id);
      setDesignSummary(res.design);
      setModelData(res.model);

      const costRes = await api.estimateCost({
        site_id: siteId,
        design_id: res.design_id,
        region_tier: regionTier,
        finish_grade: finishGrade,
      });
      setCostEstimate(costRes.estimate);

      const legalRes = await api.analyzeLegal({
        site_id: siteId,
        design_id: res.design_id,
        jurisdiction,
        document_notes: docNotes,
      });
      setCompliance(legalRes.compliance);

      const md = await api.getReportMarkdown(siteId);
      setReportMarkdown(md);
      setStatusMsg(`Updated 3D model (${res.design.floors} floors, ${res.design.total_builtup_sqm} m²) & report.`);
    } catch (err) {
      setErrorMsg(err.message);
    }
  }

  async function handleSoilUpload(e) {
    const file = e.target.files?.[0];
    if (!file || !siteId) return;
    setUploadingSoil(true);
    setErrorMsg("");
    try {
      const res = await api.uploadSoilReport(siteId, file);
      const p = res.parameters;
      const nextSoil = {
        source_name: p.source_name,
        soil_type: p.soil_type,
        clay_pct: p.clay_pct,
        sand_pct: p.sand_pct,
        silt_pct: p.silt_pct,
        moisture_pct: p.moisture_pct,
        bearing_capacity_kpa: p.bearing_capacity_kpa,
        water_table_depth_m: p.water_table_depth_m,
      };
      setSoilForm(nextSoil);
      const analysisRes = await api.analyzeSite({ site_id: siteId, soil: p, fetch_live_osm: fetchLiveOsm });
      setAnalysis(analysisRes);
      const designRes = await api.generateDesign({ site_id: siteId, ...designForm, compare_variants: true });
      setDesignId(designRes.design_id);
      setDesignSummary(designRes.design);
      setModelData(designRes.model);
      setVariants(designRes.variants || []);
      const costRes = await api.estimateCost({
        site_id: siteId,
        design_id: designRes.design_id,
        region_tier: regionTier,
        finish_grade: finishGrade,
      });
      setCostEstimate(costRes.estimate);
      const md = await api.getReportMarkdown(siteId);
      setReportMarkdown(md);
      setStatusMsg(`Loaded soil report '${file.name}' — Suitability ${analysisRes.suitability_score}/100 & updated cost/report.`);
    } catch (err) {
      setErrorMsg(err.message);
    } finally {
      setUploadingSoil(false);
    }
  }

  async function refreshCost(nextRegion, nextGrade) {
    setRegionTier(nextRegion);
    setFinishGrade(nextGrade);
    if (!siteId || !designId) return;
    const costRes = await api.estimateCost({
      site_id: siteId,
      design_id: designId,
      region_tier: nextRegion,
      finish_grade: nextGrade,
    });
    setCostEstimate(costRes.estimate);
    const md = await api.getReportMarkdown(siteId);
    setReportMarkdown(md);
  }

  async function handleRunCompliance() {
    if (!siteId) return;
    const legalRes = await api.analyzeLegal({
      site_id: siteId,
      design_id: designId,
      jurisdiction,
      document_notes: docNotes,
    });
    setCompliance(legalRes.compliance);
    const md = await api.getReportMarkdown(siteId);
    setReportMarkdown(md);
  }

  const qBuild = buildingSearch.trim().toLowerCase();
  const filteredBuildingTypes = BUILDING_TYPES.filter((bt) => {
    const catOk =
      typeFilter === "all" ||
      (typeFilter === "other"
        ? bt.category === "mixed_use" || bt.category === "institutional" || bt.category === "industrial"
        : bt.category === typeFilter);
    if (!catOk) return false;
    if (!qBuild) return true;
    return (
      bt.label.toLowerCase().includes(qBuild) ||
      bt.category.replace("_", " ").toLowerCase().includes(qBuild) ||
      (bt.tags || "").toLowerCase().includes(qBuild)
    );
  });

  function selectBuildingPreset(bt) {
    updateLiveModel({
      ...designForm,
      category: bt.category,
      house_type: bt.id,
      floors: bt.floors,
      floor_height_m: bt.fh,
      parking_stilt: bt.stilt,
      variant_name: bt.label,
    });
  }

  function applyCustomBuildingSearch() {
    const raw = buildingSearch.trim();
    if (!raw) return;
    if (filteredBuildingTypes.length > 0) {
      selectBuildingPreset(filteredBuildingTypes[0]);
      return;
    }
    const lower = raw.toLowerCase();
    const inferredCat = /factory|plant|warehouse|industrial|godown|storage/.test(lower)
      ? "industrial"
      : /school|college|temple|church|mosque|hospital|clinic|library|museum|hall|civic|stadium/.test(lower)
      ? "institutional"
      : /mall|shop|hotel|office|bank|restaurant|cafe|cinema|store|showroom|parking/.test(lower)
      ? "commercial"
      : /mixed/.test(lower)
      ? "mixed_use"
      : "residential";
    updateLiveModel({
      ...designForm,
      category: inferredCat,
      house_type: inferredCat === "residential" ? "modern_villa" : "retail_plaza",
      variant_name: raw,
    });
  }

  const tabs = [
    { id: "3d", label: "3D Building Studio" },
    { id: "map", label: "Site Map & Location" },
    { id: "intel", label: "Site & Soil Intelligence" },
    { id: "cost", label: "Cost & Variants" },
    { id: "legal", label: "Structural & Compliance" },
    { id: "report", label: "Final Report" },
  ];

  return html`
    <div className="min-h-screen flex flex-col bg-slate-950 text-slate-100">
      <!-- Header -->
      <header className="border-b border-slate-800 bg-slate-900/80 backdrop-blur px-4 py-3 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-sky-500 to-indigo-600 flex items-center justify-center font-bold text-white shadow">
            BW
          </div>
          <div>
            <div className="font-bold text-white leading-tight">BuildWise AI</div>
            <div className="text-[11px] text-slate-400">From Empty Land to Intelligent Buildings · Planning & 3D Studio</div>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2 text-xs">
          ${analysis && html`
            <div className="px-3 py-1 rounded-lg bg-slate-800 border border-slate-700">
              Suitability: <strong className="text-emerald-300">${analysis.suitability_score}/100</strong>
            </div>
          `}
          ${costEstimate && html`
            <div className="px-3 py-1 rounded-lg bg-slate-800 border border-slate-700">
              Est. Budget: <strong className="text-sky-300">₹${costEstimate.total_cost_lakhs}L</strong>
            </div>
          `}
          <button
            disabled=${busy}
            onClick=${() => runFullPipeline()}
            className="px-4 py-2 rounded-lg bg-sky-600 hover:bg-sky-500 disabled:opacity-50 text-white font-semibold shadow"
          >
            ${busy ? "Running Pipeline..." : "Run Full Pipeline"}
          </button>
        </div>
      </header>

      <!-- Status / Disclaimer Strip -->
      <div className="px-4 py-1.5 bg-slate-900/40 border-b border-slate-800/70 flex flex-wrap justify-between items-center gap-2 text-[11px]">
        <span className="text-slate-300">${statusMsg}</span>
        <span className="text-amber-300/90">Conceptual planning aid only — verify soil, structure & municipal bylaws with licensed professionals.</span>
      </div>

      ${errorMsg && html`
        <div className="mx-4 mt-3 px-3 py-2 rounded-lg bg-rose-950/60 border border-rose-700 text-rose-200 text-xs">
          ${errorMsg}
        </div>
      `}

      <!-- Main Workspace -->
      <div className="flex-1 grid grid-cols-1 lg:grid-cols-12 gap-4 p-4">
        <!-- Left Control Rail -->
        <aside className="lg:col-span-3 space-y-4">
          <div className="bg-slate-900/90 border border-slate-800 rounded-xl p-3.5 space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-xs font-semibold uppercase tracking-wider text-sky-400">1. Site & Plot</h2>
              <select
                onChange=${(e) => {
                  const p = PRESETS[Number(e.target.value)];
                  if (!p) return;
                  const next = {
                    ...siteForm,
                    name: p.label,
                    city: p.city,
                    latitude: p.lat,
                    longitude: p.lon,
                    plot_width_m: p.w,
                    plot_depth_m: p.d,
                    road_width_m: p.road,
                    annual_rainfall_mm: p.rain,
                  };
                  setSiteForm(next);
                  handleMapLocationSelect(p.lat, p.lon, { city: p.city, name: p.label });
                }}
                className="bg-slate-800 border border-slate-700 rounded px-2 py-1 text-[11px] text-slate-200 max-w-[140px]"
              >
                <option value="">Presets...</option>
                ${PRESETS.map((p, idx) => html`<option key=${idx} value=${idx}>${p.label}</option>`)}
              </select>
            </div>

            <div className="grid grid-cols-2 gap-2 text-xs">
              <label className="col-span-2">
                <span className="text-slate-400 block mb-0.5">Site Name</span>
                <input
                  value=${siteForm.name}
                  onChange=${(e) => setSiteForm({ ...siteForm, name: e.target.value })}
                  className="w-full bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-1.5"
                />
              </label>
              <label>
                <span className="text-slate-400 block mb-0.5">Latitude</span>
                <input
                  type="number"
                  step="0.0001"
                  value=${siteForm.latitude}
                  onChange=${(e) => setSiteForm({ ...siteForm, latitude: Number(e.target.value) })}
                  className="w-full bg-slate-950 border border-slate-700 rounded-lg px-2 py-1.5 font-mono text-[11px]"
                />
              </label>
              <label>
                <span className="text-slate-400 block mb-0.5">Longitude</span>
                <input
                  type="number"
                  step="0.0001"
                  value=${siteForm.longitude}
                  onChange=${(e) => setSiteForm({ ...siteForm, longitude: Number(e.target.value) })}
                  className="w-full bg-slate-950 border border-slate-700 rounded-lg px-2 py-1.5 font-mono text-[11px]"
                />
              </label>
              <div className="col-span-2">
                <button
                  type="button"
                  onClick=${() => setActiveTab("map")}
                  className="w-full py-1.5 px-3 rounded-lg bg-slate-800 hover:bg-slate-700 border border-sky-500/40 text-sky-300 font-medium text-xs flex items-center justify-center gap-1.5"
                >
                  <span>Select Location on Interactive Map</span>
                </button>
              </div>
              <label>
                <span className="text-slate-400 block mb-0.5">Plot Width (m)</span>
                <input
                  type="number"
                  min="6"
                  max="200"
                  value=${siteForm.plot_width_m}
                  onChange=${(e) => setSiteForm({ ...siteForm, plot_width_m: Number(e.target.value) })}
                  className="w-full bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-1.5"
                />
              </label>
              <label>
                <span className="text-slate-400 block mb-0.5">Plot Depth (m)</span>
                <input
                  type="number"
                  min="6"
                  max="200"
                  value=${siteForm.plot_depth_m}
                  onChange=${(e) => setSiteForm({ ...siteForm, plot_depth_m: Number(e.target.value) })}
                  className="w-full bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-1.5"
                />
              </label>
              <label>
                <span className="text-slate-400 block mb-0.5">Road Width (m)</span>
                <input
                  type="number"
                  min="3"
                  max="60"
                  value=${siteForm.road_width_m}
                  onChange=${(e) => setSiteForm({ ...siteForm, road_width_m: Number(e.target.value) })}
                  className="w-full bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-1.5"
                />
              </label>
              <label>
                <span className="text-slate-400 block mb-0.5">Slope (%)</span>
                <input
                  type="number"
                  step="0.5"
                  min="0"
                  max="35"
                  value=${siteForm.slope_percent}
                  onChange=${(e) => setSiteForm({ ...siteForm, slope_percent: Number(e.target.value) })}
                  className="w-full bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-1.5"
                />
              </label>
              <label>
                <span className="text-slate-400 block mb-0.5">Soil Bearing (kPa)</span>
                <input
                  type="number"
                  min="40"
                  max="500"
                  value=${soilForm.bearing_capacity_kpa}
                  onChange=${(e) => setSoilForm({ ...soilForm, bearing_capacity_kpa: Number(e.target.value) })}
                  className="w-full bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-1.5"
                />
              </label>
              <label>
                <span className="text-slate-400 block mb-0.5">Clay (%)</span>
                <input
                  type="number"
                  min="0"
                  max="90"
                  value=${soilForm.clay_pct}
                  onChange=${(e) => setSoilForm({ ...soilForm, clay_pct: Number(e.target.value) })}
                  className="w-full bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-1.5"
                />
              </label>
            </div>
          </div>

          <!-- Parametric 3D Controls -->
          <div className="bg-slate-900/90 border border-slate-800 rounded-xl p-3.5 space-y-3">
            <h2 className="text-xs font-semibold uppercase tracking-wider text-emerald-400">2. Parametric 3D Design</h2>
            <div className="space-y-2.5 text-xs">
              <div>
                <div className="flex items-center justify-between mb-1.5">
                  <span className="text-slate-400">Building Type (${filteredBuildingTypes.length})</span>
                  <span className="text-[10px] uppercase tracking-wide text-emerald-300 font-semibold">${designForm.category.replace("_", " ")}</span>
                </div>
                <div className="relative mb-2">
                  <input
                    type="text"
                    value=${buildingSearch}
                    onChange=${(e) => setBuildingSearch(e.target.value)}
                    onKeyDown=${(e) => {
                      if (e.key === "Enter") {
                        e.preventDefault();
                        applyCustomBuildingSearch();
                      }
                    }}
                    placeholder="Search building (mall, duplex, hotel, factory...)"
                    className="w-full bg-slate-950 border border-slate-700 rounded-lg pl-2.5 pr-7 py-1.5 text-[11px] text-slate-100 placeholder:text-slate-500"
                  />
                  ${buildingSearch && html`
                    <button
                      type="button"
                      onClick=${() => setBuildingSearch("")}
                      className="absolute right-2 top-1.5 text-slate-400 hover:text-white text-xs"
                      title="Clear search"
                    >
                      ×
                    </button>
                  `}
                </div>
                <div className="flex flex-wrap gap-1 mb-2">
                  ${[
                    { id: "all", label: "All" },
                    { id: "residential", label: "Houses" },
                    { id: "commercial", label: "Commercial" },
                    { id: "other", label: "Public & Industrial" },
                  ].map((f) => html`
                    <button
                      type="button"
                      key=${f.id}
                      onClick=${() => setTypeFilter(f.id)}
                      className=${`px-2 py-0.5 rounded text-[10px] border ${
                        typeFilter === f.id
                          ? "bg-sky-600 border-sky-500 text-white"
                          : "bg-slate-950 border-slate-800 text-slate-400 hover:text-slate-200"
                      }`}
                    >
                      ${f.label}
                    </button>
                  `)}
                </div>
                <div className="grid grid-cols-2 gap-1.5 max-h-48 overflow-y-auto pr-0.5">
                  ${filteredBuildingTypes.map((bt) => html`
                    <button
                      type="button"
                      key=${bt.id}
                      onClick=${() => selectBuildingPreset(bt)}
                      className=${`px-2 py-1.5 rounded-lg border text-left text-[11px] font-medium transition ${
                        designForm.house_type === bt.id
                          ? "bg-emerald-500/20 border-emerald-400 text-emerald-200"
                          : "bg-slate-950 border-slate-800 text-slate-300 hover:bg-slate-800"
                      }`}
                    >
                      <div className="truncate">${bt.label}</div>
                      <div className="text-[9px] text-slate-400 font-normal capitalize">${bt.category.replace("_", " ")} · ${bt.floors}F</div>
                    </button>
                  `)}
                  ${filteredBuildingTypes.length === 0 && buildingSearch.trim() && html`
                    <button
                      type="button"
                      onClick=${applyCustomBuildingSearch}
                      className="col-span-2 px-2.5 py-2 rounded-lg border border-sky-500/50 bg-sky-500/15 text-sky-200 text-[11px] text-left hover:bg-sky-500/25"
                    >
                      Create custom building concept: <strong>${buildingSearch.trim()}</strong>
                    </button>
                  `}
                </div>
              </div>

              <label className="block">
                <div className="flex justify-between text-slate-400 mb-0.5">
                  <span>Floors</span>
                  <span className="text-sky-300 font-mono">${designForm.floors}</span>
                </div>
                <input
                  type="range"
                  min="1"
                  max="12"
                  value=${designForm.floors}
                  onChange=${(e) => updateLiveModel({ ...designForm, floors: Number(e.target.value) })}
                  className="w-full accent-sky-400"
                />
              </label>

              <label className="block">
                <div className="flex justify-between text-slate-400 mb-0.5">
                  <span>Floor Height (m)</span>
                  <span className="text-sky-300 font-mono">${designForm.floor_height_m}m</span>
                </div>
                <input
                  type="range"
                  min="2.7"
                  max="4.8"
                  step="0.1"
                  value=${designForm.floor_height_m}
                  onChange=${(e) => updateLiveModel({ ...designForm, floor_height_m: Number(e.target.value) })}
                  className="w-full accent-sky-400"
                />
              </label>

              <div className="grid grid-cols-3 gap-1.5">
                <label>
                  <span className="text-slate-400 block mb-0.5">Front SB</span>
                  <input
                    type="number"
                    step="0.5"
                    min="1"
                    max="15"
                    value=${designForm.front_setback_m}
                    onChange=${(e) => updateLiveModel({ ...designForm, front_setback_m: Number(e.target.value) })}
                    className="w-full bg-slate-950 border border-slate-700 rounded px-2 py-1"
                  />
                </label>
                <label>
                  <span className="text-slate-400 block mb-0.5">Side SB</span>
                  <input
                    type="number"
                    step="0.5"
                    min="0.5"
                    max="10"
                    value=${designForm.side_setback_m}
                    onChange=${(e) => updateLiveModel({ ...designForm, side_setback_m: Number(e.target.value) })}
                    className="w-full bg-slate-950 border border-slate-700 rounded px-2 py-1"
                  />
                </label>
                <label>
                  <span className="text-slate-400 block mb-0.5">Rear SB</span>
                  <input
                    type="number"
                    step="0.5"
                    min="0.5"
                    max="10"
                    value=${designForm.rear_setback_m}
                    onChange=${(e) => updateLiveModel({ ...designForm, rear_setback_m: Number(e.target.value) })}
                    className="w-full bg-slate-950 border border-slate-700 rounded px-2 py-1"
                  />
                </label>
              </div>

              <div className="space-y-1.5 pt-1">
                <label className="flex items-center gap-2 cursor-pointer">
                  <input
                    type="checkbox"
                    checked=${designForm.parking_stilt}
                    onChange=${(e) => updateLiveModel({ ...designForm, parking_stilt: e.target.checked })}
                    className="accent-sky-400"
                  />
                  <span>Stilt Ground Parking</span>
                </label>
                <label className="flex items-center gap-2 cursor-pointer">
                  <input
                    type="checkbox"
                    checked=${designForm.include_solar}
                    onChange=${(e) => updateLiveModel({ ...designForm, include_solar: e.target.checked })}
                    className="accent-sky-400"
                  />
                  <span>Rooftop Solar PV Array</span>
                </label>
                <label className="flex items-center gap-2 cursor-pointer">
                  <input
                    type="checkbox"
                    checked=${designForm.include_rainwater}
                    onChange=${(e) => updateLiveModel({ ...designForm, include_rainwater: e.target.checked })}
                    className="accent-sky-400"
                  />
                  <span>Rainwater Harvesting Tank</span>
                </label>
              </div>
            </div>
          </div>
        </aside>

        <!-- Center / Right Tabbed Workspace -->
        <main className="lg:col-span-9 flex flex-col">
          <div className="flex flex-wrap gap-1.5 mb-3">
            ${tabs.map((t) => html`
              <button
                key=${t.id}
                onClick=${() => setActiveTab(t.id)}
                className=${`px-3.5 py-1.5 rounded-lg text-xs font-medium border transition ${
                  activeTab === t.id
                    ? "bg-sky-600 border-sky-500 text-white shadow"
                    : "bg-slate-900 border-slate-800 text-slate-300 hover:bg-slate-800"
                }`}
              >
                ${t.label}
              </button>
            `)}
          </div>

          <div className="flex-1">
            ${activeTab === "3d" && html`
              <div className="flex flex-col h-full gap-2.5">
                <div className="bg-slate-900/90 border border-slate-800 rounded-xl px-3 py-2 flex flex-wrap items-center gap-1.5">
                  <div className="flex items-center gap-1.5 mr-1">
                    <span className="text-[11px] font-semibold text-slate-400">Building:</span>
                    <input
                      type="text"
                      value=${buildingSearch}
                      onChange=${(e) => setBuildingSearch(e.target.value)}
                      onKeyDown=${(e) => {
                        if (e.key === "Enter") {
                          e.preventDefault();
                          applyCustomBuildingSearch();
                        }
                      }}
                      placeholder="Search any building..."
                      className="w-44 bg-slate-950 border border-slate-700 rounded-lg px-2 py-1 text-[11px] text-slate-100 placeholder:text-slate-500"
                    />
                  </div>
                  ${filteredBuildingTypes.slice(0, 14).map((bt) => html`
                    <button
                      type="button"
                      key=${bt.id}
                      onClick=${() => selectBuildingPreset(bt)}
                      className=${`px-2.5 py-1 rounded-lg text-[11px] font-medium border transition ${
                        designForm.house_type === bt.id
                          ? "bg-emerald-500/20 border-emerald-400 text-emerald-200"
                          : "bg-slate-950 border-slate-800 text-slate-300 hover:bg-slate-800"
                      }`}
                    >
                      ${bt.label}
                    </button>
                  `)}
                  ${filteredBuildingTypes.length > 14 && html`
                    <span className="text-[10px] text-slate-400">+${filteredBuildingTypes.length - 14} more (search or scroll sidebar)</span>
                  `}
                  ${filteredBuildingTypes.length === 0 && buildingSearch.trim() && html`
                    <button
                      type="button"
                      onClick=${applyCustomBuildingSearch}
                      className="px-2.5 py-1 rounded-lg text-[11px] font-medium border border-sky-500/50 bg-sky-500/15 text-sky-200 hover:bg-sky-500/25"
                    >
                      + Use Custom: "${buildingSearch.trim()}"
                    </button>
                  `}
                </div>
                <div className="flex-1">
                  <${BuildingViewer} modelData=${modelData} designSummary=${designSummary} />
                </div>
              </div>
            `}

            ${activeTab === "map" && html`
              <div className="h-[560px] flex flex-col gap-3">
                <div className="flex flex-wrap items-center justify-between gap-2 text-xs bg-slate-900/90 border border-slate-800 rounded-xl px-4 py-2.5">
                  <div>
                    Selected Coordinates: <strong className="text-sky-300 font-mono">${siteForm.latitude}, ${siteForm.longitude}</strong>
                    <span className="text-slate-400 ml-2">(${siteForm.plot_width_m}m × ${siteForm.plot_depth_m}m = ${(siteForm.plot_width_m * siteForm.plot_depth_m).toFixed(0)} m²)</span>
                  </div>
                  <div className="flex flex-wrap items-center gap-2">
                    <label className="flex items-center gap-1.5 text-emerald-300 cursor-pointer mr-1">
                      <input
                        type="checkbox"
                        checked=${autoSyncMap}
                        onChange=${(e) => setAutoSyncMap(e.target.checked)}
                        className="accent-emerald-400"
                      />
                      <span>Auto-Update All on Map Select</span>
                    </label>
                    <label className="flex items-center gap-1.5 text-slate-300 cursor-pointer mr-1">
                      <input
                        type="checkbox"
                        checked=${fetchLiveOsm}
                        onChange=${(e) => {
                          const nextVal = e.target.checked;
                          setFetchLiveOsm(nextVal);
                          runFullPipeline({ liveOsm: nextVal });
                        }}
                        className="accent-sky-400"
                      />
                      <span>Live OSM Amenities</span>
                    </label>
                    <button
                      onClick=${() => runFullPipeline()}
                      className="px-3 py-1.5 rounded-lg bg-sky-600 hover:bg-sky-500 text-white font-medium"
                    >
                      Analyze Selected Location
                    </button>
                    <button
                      onClick=${async () => {
                        await runFullPipeline();
                        setActiveTab("3d");
                      }}
                      className="px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white font-medium"
                    >
                      Analyze & Open 3D
                    </button>
                  </div>
                </div>
                <div className="flex-1 min-h-[420px]">
                  <${SiteMap}
                    latitude=${siteForm.latitude}
                    longitude=${siteForm.longitude}
                    plotWidth=${siteForm.plot_width_m}
                    plotDepth=${siteForm.plot_depth_m}
                    onSelectLocation=${handleMapLocationSelect}
                  />
                </div>
              </div>
            `}

            ${activeTab === "intel" && html`
              <${SiteIntelligencePanel}
                analysis=${analysis}
                soilParams=${soilForm}
                onUploadSoil=${handleSoilUpload}
                uploadingSoil=${uploadingSoil}
              />
            `}

            ${activeTab === "cost" && html`
              <${CostAndVariantsPanel}
                costEstimate=${costEstimate}
                variants=${variants}
                regionTier=${regionTier}
                finishGrade=${finishGrade}
                onChangeRegion=${(r) => refreshCost(r, finishGrade)}
                onChangeGrade=${(g) => refreshCost(regionTier, g)}
                onApplyVariant=${(v) => {
                  const next = {
                    ...designForm,
                    category: v.category,
                    house_type: v.house_type || "modern_villa",
                    floors: v.floors,
                    parking_stilt: v.parking_stilt,
                    variant_name: v.variant_name,
                  };
                  updateLiveModel(next);
                  setActiveTab("3d");
                }}
              />
            `}

            ${activeTab === "legal" && html`
              <${StructuralAndCompliancePanel}
                designSummary=${designSummary}
                compliance=${compliance}
                docNotes=${docNotes}
                onChangeDocNotes=${setDocNotes}
                onRunCompliance=${handleRunCompliance}
              />
            `}

            ${activeTab === "report" && html`
              <${FinalReportPanel}
                siteId=${siteId}
                reportMarkdown=${reportMarkdown}
                onRefreshReport=${async () => {
                  if (!siteId) return;
                  const md = await api.getReportMarkdown(siteId);
                  setReportMarkdown(md);
                }}
              />
            `}
          </div>
        </main>
      </div>
    </div>
  `;
}

createRoot(document.getElementById("root")).render(html`<${App} />`);
