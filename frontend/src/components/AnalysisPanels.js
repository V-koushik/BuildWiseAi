import React from "react";
import htm from "htm";

const html = htm.bind(React.createElement);

function Badge({ text, tone = "slate" }) {
  const tones = {
    green: "bg-emerald-500/15 text-emerald-300 border-emerald-500/40",
    amber: "bg-amber-500/15 text-amber-300 border-amber-500/40",
    red: "bg-rose-500/15 text-rose-300 border-rose-500/40",
    sky: "bg-sky-500/15 text-sky-300 border-sky-500/40",
    slate: "bg-slate-800 text-slate-300 border-slate-700",
  };
  return html`<span className=${`px-2 py-0.5 text-xs font-medium rounded-full border ${tones[tone] || tones.slate}`}>${text}</span>`;
}

export function SiteIntelligencePanel({ analysis, soilParams, onUploadSoil, uploadingSoil }) {
  if (!analysis) {
    return html`<div className="p-6 text-sm text-slate-400">Run site analysis to inspect soil, drainage, location, and growth screening.</div>`;
  }
  const { soil, location, drainage, growth, suitability_score, suitability_band } = analysis;
  const bandTone = suitability_score >= 76 ? "green" : suitability_score >= 56 ? "amber" : "red";

  return html`
    <div className="space-y-4">
      <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
        <div className="bg-slate-900/90 border border-slate-800 rounded-xl p-4">
          <div className="text-xs text-slate-400">Site Suitability Score</div>
          <div className="text-2xl font-bold text-white mt-1">${suitability_score} <span className="text-sm font-normal text-slate-400">/ 100</span></div>
          <div className="mt-2"><${Badge} text=${suitability_band} tone=${bandTone} /></div>
        </div>
        <div className="bg-slate-900/90 border border-slate-800 rounded-xl p-4">
          <div className="text-xs text-slate-400">Soil Screening</div>
          <div className="text-2xl font-bold text-white mt-1">${soil.soil_score} <span className="text-sm font-normal text-slate-400">/ 100</span></div>
          <div className="mt-2"><${Badge} text=${`Class: ${soil.suitability_class}`} tone="sky" /></div>
        </div>
        <div className="bg-slate-900/90 border border-slate-800 rounded-xl p-4">
          <div className="text-xs text-slate-400">Drainage & Flood Risk</div>
          <div className="text-2xl font-bold text-white mt-1">${drainage.drainage_score} <span className="text-sm font-normal text-slate-400">/ 100</span></div>
          <div className="mt-2"><${Badge} text=${`Risk: ${drainage.flood_waterlogging_risk}`} tone=${drainage.flood_waterlogging_risk === "Low" ? "green" : "amber"} /></div>
        </div>
        <div className="bg-slate-900/90 border border-slate-800 rounded-xl p-4">
          <div className="text-xs text-slate-400">Growth Screening</div>
          <div className="text-2xl font-bold text-white mt-1">${growth.development_potential}</div>
          <div className="mt-2 text-xs text-slate-400">Connectivity Index: ${growth.growth_index}/100</div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="bg-slate-900/90 border border-slate-800 rounded-xl p-4 space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="font-semibold text-white">Soil & Foundation Screening</h3>
            <label className="cursor-pointer text-xs px-3 py-1.5 rounded-lg bg-sky-600 hover:bg-sky-500 text-white font-medium">
              ${uploadingSoil ? "Parsing..." : "Upload Soil Report (.json/.csv/.txt)"}
              <input type="file" accept=".json,.csv,.txt" className="hidden" onChange=${onUploadSoil} />
            </label>
          </div>
          <div className="text-xs text-slate-300 grid grid-cols-2 gap-2 bg-slate-950/60 p-3 rounded-lg border border-slate-800">
            <div>Soil Type: <span className="text-white font-medium">${soil.soil_type}</span></div>
            <div>Bearing: <span className="text-white font-medium">${soilParams.bearing_capacity_kpa} kPa</span></div>
            <div>Clay/Sand/Silt: <span className="text-white font-medium">${soilParams.clay_pct}/${soilParams.sand_pct}/${soilParams.silt_pct}%</span></div>
            <div>Water Table: <span className="text-white font-medium">${soilParams.water_table_depth_m} m</span></div>
          </div>
          <div className="text-xs text-emerald-300 bg-emerald-950/30 border border-emerald-800/50 rounded-lg p-2.5">
            <strong>Preliminary Foundation:</strong> ${soil.foundation_recommendation}
          </div>
          ${soil.risk_flags?.length > 0 && html`
            <ul className="text-xs text-amber-300 space-y-1 list-disc pl-4">
              ${soil.risk_flags.map((f, i) => html`<li key=${i}>${f}</li>`)}
            </ul>
          `}
          <div className="text-[11px] text-slate-400">${soil.model_provenance}. ${soil.disclaimer}</div>
        </div>

        <div className="bg-slate-900/90 border border-slate-800 rounded-xl p-4 space-y-3">
          <h3 className="font-semibold text-white">Drainage, Rainwater & Location Context</h3>
          <div className="text-xs text-slate-300 space-y-1.5">
            <div><strong>Slope:</strong> ${drainage.slope_classification} (${drainage.slope_percent}%)</div>
            <div><strong>Peak Storm Runoff:</strong> ${drainage.estimated_peak_runoff_m3_hr} m³/hr (${drainage.design_storm_intensity_mm_hr} mm/hr design storm)</div>
            <div><strong>Rainwater Harvesting:</strong> ~${drainage.rainwater_harvesting.annual_harvest_potential_liters.toLocaleString()} L/yr · Recommended Sump: <strong>${drainage.rainwater_harvesting.recommended_storage_tank_liters.toLocaleString()} L</strong></div>
            <div><strong>Road Access:</strong> ${location.road_access_class} (${location.road_width_m} m) · Mode: ${location.data_mode}</div>
          </div>
          <div className="grid grid-cols-5 gap-2 text-center pt-1">
            ${Object.entries(location.nearby_counts_2km).map(([k, v]) => html`
              <div key=${k} className="bg-slate-950/60 border border-slate-800 rounded-lg p-2">
                <div className="text-base font-bold text-sky-300">${v}</div>
                <div className="text-[10px] text-slate-400 capitalize">${k.replaceAll("_", " ")}</div>
              </div>
            `)}
          </div>
          <ul className="text-xs text-slate-300 list-disc pl-4 space-y-1">
            ${drainage.recommendations.map((r, i) => html`<li key=${i}>${r}</li>`)}
          </ul>
        </div>
      </div>
    </div>
  `;
}

export function CostAndVariantsPanel({
  costEstimate,
  variants,
  regionTier,
  finishGrade,
  onChangeRegion,
  onChangeGrade,
  onApplyVariant,
}) {
  return html`
    <div className="space-y-4">
      <div className="bg-slate-900/90 border border-slate-800 rounded-xl p-4">
        <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
          <div>
            <h3 className="font-semibold text-white">Indicative Construction Cost & BOQ</h3>
            <p className="text-xs text-slate-400">Adjust region tier and finish grade for instant budget recalculation.</p>
          </div>
          <div className="flex items-center gap-2 text-xs">
            <select
              value=${regionTier}
              onChange=${(e) => onChangeRegion(e.target.value)}
              className="bg-slate-800 border border-slate-700 rounded-lg px-2.5 py-1.5 text-slate-200"
            >
              <option value="metro">Metro City (1.12x)</option>
              <option value="tier2">Tier-2 City (1.00x)</option>
              <option value="semi_urban">Semi-Urban (0.90x)</option>
            </select>
            <select
              value=${finishGrade}
              onChange=${(e) => onChangeGrade(e.target.value)}
              className="bg-slate-800 border border-slate-700 rounded-lg px-2.5 py-1.5 text-slate-200"
            >
              <option value="economy">Economy Spec</option>
              <option value="standard">Standard Spec</option>
              <option value="premium">Premium Spec</option>
            </select>
          </div>
        </div>

        ${costEstimate ? html`
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3 mb-4">
            <div className="bg-slate-950/70 border border-slate-800 rounded-lg p-3">
              <div className="text-xs text-slate-400">Total Indicative Budget</div>
              <div className="text-2xl font-bold text-emerald-300">₹${costEstimate.total_cost_lakhs} Lakhs</div>
              <div className="text-[11px] text-slate-400">₹${costEstimate.total_cost_inr.toLocaleString()}</div>
            </div>
            <div className="bg-slate-950/70 border border-slate-800 rounded-lg p-3">
              <div className="text-xs text-slate-400">Effective Unit Rate</div>
              <div className="text-xl font-bold text-white">₹${costEstimate.effective_rate_inr_per_sqft.toLocaleString()} / sq.ft</div>
              <div className="text-[11px] text-slate-400">₹${costEstimate.effective_rate_inr_per_sqm.toLocaleString()} / m²</div>
            </div>
            <div className="bg-slate-950/70 border border-slate-800 rounded-lg p-3">
              <div className="text-xs text-slate-400">Built-up Area</div>
              <div className="text-xl font-bold text-sky-300">${costEstimate.builtup_area_sqm} m²</div>
              <div className="text-[11px] text-slate-400">Includes 8% contingency</div>
            </div>
          </div>

          <div className="space-y-2">
            ${costEstimate.boq_breakdown.map((b, idx) => html`
              <div key=${idx} className="text-xs">
                <div className="flex justify-between text-slate-200 mb-1">
                  <span>${b.item}</span>
                  <span className="font-mono">₹${b.amount_inr.toLocaleString()} (${b.share_pct}%)</span>
                </div>
                <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden">
                  <div className="h-full bg-sky-500 rounded-full" style=${{ width: `${Math.min(100, b.share_pct * 2.4)}%` }} />
                </div>
              </div>
            `)}
          </div>
        ` : html`<div className="text-xs text-slate-400">Generate a building design first to calculate BOQ costs.</div>`}
      </div>

      ${variants?.length > 0 && html`
        <div className="bg-slate-900/90 border border-slate-800 rounded-xl p-4">
          <h3 className="font-semibold text-white mb-3">Multi-Design Comparison (Residential vs Commercial vs Mixed-Use)</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead>
                <tr className="text-slate-400 border-b border-slate-800">
                  <th className="py-2 pr-3">Concept</th>
                  <th className="py-2 pr-3">Floors</th>
                  <th className="py-2 pr-3">Built-up (m²)</th>
                  <th className="py-2 pr-3">FAR</th>
                  <th className="py-2 pr-3">Parking</th>
                  <th className="py-2 pr-3">Solar (kWp)</th>
                  <th className="py-2">Action</th>
                </tr>
              </thead>
              <tbody>
                ${variants.map((v, i) => html`
                  <tr key=${i} className="border-b border-slate-800/60 text-slate-200">
                    <td className="py-2 pr-3 font-medium text-white">${v.variant_name}</td>
                    <td className="py-2 pr-3">${v.floors}</td>
                    <td className="py-2 pr-3">${v.total_builtup_sqm}</td>
                    <td className="py-2 pr-3">${v.far_achieved}</td>
                    <td className="py-2 pr-3">${v.parking_spaces}</td>
                    <td className="py-2 pr-3">${v.sustainability.solar_kwp}</td>
                    <td className="py-2">
                      <button
                        onClick=${() => onApplyVariant(v)}
                        className="px-2.5 py-1 rounded bg-sky-600/80 hover:bg-sky-500 text-white"
                      >
                        Load in 3D
                      </button>
                    </td>
                  </tr>
                `)}
              </tbody>
            </table>
          </div>
        </div>
      `}
    </div>
  `;
}

export function StructuralAndCompliancePanel({ designSummary, compliance, onRunCompliance, docNotes, onChangeDocNotes }) {
  const sr = designSummary?.structural_review;
  return html`
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
      <div className="bg-slate-900/90 border border-slate-800 rounded-xl p-4 space-y-3">
        <h3 className="font-semibold text-white">Structural Engineering Review Indicators</h3>
        ${sr ? html`
          <div className="grid grid-cols-2 gap-2 text-xs bg-slate-950/70 p-3 rounded-lg border border-slate-800">
            <div>Column Grid: <strong className="text-white">${sr.column_grid}</strong></div>
            <div>Max Span: <strong className="text-white">${sr.max_span_m} m</strong></div>
            <div>Column Size (est.): <strong className="text-white">${sr.assumed_column_size_mm} mm</strong></div>
            <div>Slab Thickness: <strong className="text-white">${sr.assumed_slab_thickness_mm} mm</strong></div>
            <div>Dead / Live Load: <strong className="text-white">${sr.dead_load_kn_m2} / ${sr.live_load_kn_m2} kN/m²</strong></div>
            <div>Avg Column Load: <strong className="text-sky-300">${sr.avg_column_axial_load_kn} kN</strong></div>
          </div>
          <div className="text-xs text-emerald-300 bg-emerald-950/30 border border-emerald-800/40 rounded-lg p-2.5">
            <strong>Foundation Assumption:</strong> ${sr.foundation_system}
          </div>
          <ul className="text-xs text-amber-300 list-disc pl-4 space-y-1">
            ${sr.review_flags.map((f, i) => html`<li key=${i}>${f}</li>`)}
          </ul>
          <p className="text-[11px] text-slate-400">Structural calculations and reinforcement detailing must be verified by a licensed structural engineer.</p>
        ` : html`<div className="text-xs text-slate-400">Generate a building model first.</div>`}
      </div>

      <div className="bg-slate-900/90 border border-slate-800 rounded-xl p-4 space-y-3">
        <div className="flex items-center justify-between">
          <h3 className="font-semibold text-white">Regulatory & Compliance Assistant</h3>
          ${compliance && html`<${Badge} text=${compliance.overall_status} tone=${compliance.overall_status === "PRELIMINARY_PASS" ? "green" : "amber"} />`}
        </div>
        <div className="flex gap-2">
          <input
            type="text"
            value=${docNotes}
            onChange=${(e) => onChangeDocNotes(e.target.value)}
            placeholder="Optional: list available docs (e.g. Sale Deed, EC, Soil, Survey)"
            className="flex-1 bg-slate-950 border border-slate-700 rounded-lg px-3 py-1.5 text-xs text-slate-200"
          />
          <button
            onClick=${onRunCompliance}
            className="px-3 py-1.5 rounded-lg bg-sky-600 hover:bg-sky-500 text-xs font-medium text-white"
          >
            Re-check
          </button>
        </div>

        ${compliance ? html`
          <div className="space-y-1.5 text-xs">
            ${compliance.rule_checks.map((c, i) => html`
              <div key=${i} className="flex items-center justify-between bg-slate-950/60 border border-slate-800 rounded-lg px-3 py-2">
                <div>
                  <div className="font-medium text-white">${c.rule}</div>
                  <div className="text-[11px] text-slate-400">Proposed: ${c.proposed} · Ref: ${c.required}</div>
                </div>
                <${Badge} text=${c.status} tone=${c.status === "PASS" ? "green" : "amber"} />
              </div>
            `)}
          </div>
          <div className="pt-1">
            <div className="text-xs font-medium text-slate-300 mb-1.5">Approval Document Checklist</div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-1.5 text-[11px]">
              ${compliance.document_checklist.map((d, i) => html`
                <div key=${i} className="flex items-center justify-between bg-slate-950/40 border border-slate-800/80 rounded px-2.5 py-1.5">
                  <span className="text-slate-300 truncate pr-2">${d.document}</span>
                  <span className=${d.status === "NOTED_IN_SUBMISSION" ? "text-emerald-400" : "text-amber-400"}>
                    ${d.status === "NOTED_IN_SUBMISSION" ? "Noted" : "Pending"}
                  </span>
                </div>
              `)}
            </div>
          </div>
          <p className="text-[11px] text-slate-400">${compliance.disclaimer}</p>
        ` : html`<div className="text-xs text-slate-400">Run compliance check to view setback and FAR screening.</div>`}
      </div>
    </div>
  `;
}

export function FinalReportPanel({ siteId, reportMarkdown, onRefreshReport }) {
  return html`
    <div className="bg-slate-900/90 border border-slate-800 rounded-xl p-4 space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h3 className="font-semibold text-white">Final AI Planning Report</h3>
          <p className="text-xs text-slate-400">Unified summary of site suitability, soil, drainage, 3D concept, BOQ cost, and compliance.</p>
        </div>
        <div className="flex items-center gap-2 text-xs">
          <button
            onClick=${onRefreshReport}
            className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700 text-slate-200"
          >
            Refresh Preview
          </button>
          ${siteId && html`
            <a
              href=${`/api/reports/final?site_id=${siteId}&format=html`}
              target="_blank"
              rel="noreferrer"
              className="px-3 py-1.5 rounded-lg bg-sky-600 hover:bg-sky-500 text-white font-medium"
            >
              Open Printable HTML
            </a>
            <a
              href=${`/api/reports/final?site_id=${siteId}&format=md`}
              className="px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white font-medium"
            >
              Download .md
            </a>
          `}
        </div>
      </div>

      <pre className="bg-slate-950 border border-slate-800 rounded-xl p-4 text-xs text-slate-200 overflow-auto max-h-[460px] whitespace-pre-wrap font-mono leading-relaxed">
        ${reportMarkdown || "Click 'Run Full Pipeline' or 'Refresh Preview' to compile the report."}
      </pre>
    </div>
  `;
}
