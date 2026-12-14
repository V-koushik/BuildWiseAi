// API client for BuildWise AI FastAPI backend

async function request(url, options = {}) {
  const res = await fetch(url, options);
  if (!res.ok) {
    const errText = await res.text();
    throw new Error(errText || `HTTP ${res.status}`);
  }
  return res.json();
}

export const api = {
  health: () => request("/api/health"),
  geocode: (q) => request(`/api/geocode?q=${encodeURIComponent(q)}`),
  getLocationProfile: (lat, lon, city = "") =>
    request(`/api/location/profile?lat=${lat}&lon=${lon}&city=${encodeURIComponent(city)}`),
  listSites: () => request("/api/sites"),
  getSiteBundle: (siteId) => request(`/api/sites/${siteId}`),

  createSite: (payload) =>
    request("/api/sites", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),

  analyzeSite: (payload) =>
    request("/api/sites/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),

  uploadSoilReport: (siteId, file) => {
    const fd = new FormData();
    fd.append("site_id", String(siteId));
    fd.append("file", file);
    return request("/api/soil/upload", { method: "POST", body: fd });
  },

  generateDesign: (payload) =>
    request("/api/design/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),

  updateModel: (payload) =>
    request("/api/model/update", {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),

  estimateCost: (payload) =>
    request("/api/cost/estimate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),

  analyzeLegal: (payload) =>
    request("/api/legal/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),

  getReportMarkdown: async (siteId) => {
    const res = await fetch(`/api/reports/final?site_id=${siteId}&format=md`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return res.text();
  },
};
