import React, { useEffect, useRef, useState } from "react";
import htm from "htm";
import { api } from "../services/api.js?v=8";

const html = htm.bind(React.createElement);

function meterToLatOffset(meters) {
  return meters / 111320.0;
}

function meterToLonOffset(meters, lat) {
  return meters / (111320.0 * Math.cos((lat * Math.PI) / 180.0));
}

export function SiteMap({ latitude, longitude, plotWidth, plotDepth, onSelectLocation }) {
  const containerRef = useRef(null);
  const mapRef = useRef(null);
  const markerRef = useRef(null);
  const polygonRef = useRef(null);
  const streetLayerRef = useRef(null);
  const satLayerRef = useRef(null);
  const onSelectRef = useRef(onSelectLocation);
  onSelectRef.current = onSelectLocation;

  const [basemap, setBasemap] = useState("street");
  const [searchQuery, setSearchQuery] = useState("");
  const [searching, setSearching] = useState(false);
  const [results, setResults] = useState([]);
  const [searchNote, setSearchNote] = useState("");

  useEffect(() => {
    if (!containerRef.current || mapRef.current || !window.L) return;

    const L = window.L;
    const map = L.map(containerRef.current, { zoomControl: true }).setView([latitude, longitude], 17);

    const street = L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxNativeZoom: 19,
      maxZoom: 20,
      attribution: "&copy; OpenStreetMap contributors",
    });
    const satellite = L.tileLayer(
      "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
      {
        maxNativeZoom: 18,
        maxZoom: 20,
        attribution: "Tiles &copy; Esri",
      }
    );

    street.addTo(map);
    streetLayerRef.current = street;
    satLayerRef.current = satellite;

    map.on("click", (e) => {
      onSelectRef.current(
        Number(e.latlng.lat.toFixed(6)),
        Number(e.latlng.lng.toFixed(6))
      );
    });

    mapRef.current = map;

    setTimeout(() => map.invalidateSize(), 150);

    return () => {
      map.remove();
      mapRef.current = null;
    };
  }, []);

  useEffect(() => {
    const map = mapRef.current;
    if (!map || !streetLayerRef.current || !satLayerRef.current) return;
    if (basemap === "satellite") {
      if (map.hasLayer(streetLayerRef.current)) map.removeLayer(streetLayerRef.current);
      if (!map.hasLayer(satLayerRef.current)) satLayerRef.current.addTo(map);
    } else {
      if (map.hasLayer(satLayerRef.current)) map.removeLayer(satLayerRef.current);
      if (!map.hasLayer(streetLayerRef.current)) streetLayerRef.current.addTo(map);
    }
  }, [basemap]);

  useEffect(() => {
    const map = mapRef.current;
    const L = window.L;
    if (!map || !L) return;

    if (markerRef.current) markerRef.current.remove();
    if (polygonRef.current) polygonRef.current.remove();

    const pinIcon = L.divIcon({
      className: "",
      html: `<div style="width:18px;height:18px;border-radius:9999px;background:#0ea5e9;border:3px solid #ffffff;box-shadow:0 2px 8px rgba(0,0,0,0.6);cursor:grab;"></div>`,
      iconSize: [18, 18],
      iconAnchor: [9, 9],
    });

    markerRef.current = L.marker([latitude, longitude], {
      draggable: true,
      icon: pinIcon,
    })
      .addTo(map)
      .bindPopup(`Selected Plot Center<br/>${latitude.toFixed(6)}, ${longitude.toFixed(6)}`);

    markerRef.current.on("dragend", (e) => {
      const pos = e.target.getLatLng();
      onSelectRef.current(Number(pos.lat.toFixed(6)), Number(pos.lng.toFixed(6)));
    });

    const dLat = meterToLatOffset(plotDepth / 2);
    const dLon = meterToLonOffset(plotWidth / 2, latitude);
    const corners = [
      [latitude - dLat, longitude - dLon],
      [latitude - dLat, longitude + dLon],
      [latitude + dLat, longitude + dLon],
      [latitude + dLat, longitude - dLon],
    ];

    polygonRef.current = L.polygon(corners, {
      color: "#f59e0b",
      weight: 2.5,
      fillColor: "#fbbf24",
      fillOpacity: 0.28,
    }).addTo(map);

    const center = map.getCenter();
    const dist = Math.hypot(center.lat - latitude, center.lng - longitude);
    if (dist > 0.05) {
      map.setView([latitude, longitude], 16, { animate: false });
    } else {
      map.panTo([latitude, longitude], { animate: true });
    }
  }, [latitude, longitude, plotWidth, plotDepth]);

  async function handleSearch(e) {
    e.preventDefault();
    const q = searchQuery.trim();
    if (!q) return;
    setSearchNote("");

    // Support direct "lat, lon" paste
    const coordMatch = q.match(/^\s*(-?\d+(?:\.\d+)?)\s*[, ]\s*(-?\d+(?:\.\d+)?)\s*$/);
    if (coordMatch) {
      const lat = Number(coordMatch[1]);
      const lon = Number(coordMatch[2]);
      if (lat >= -90 && lat <= 90 && lon >= -180 && lon <= 180) {
        onSelectLocation(Number(lat.toFixed(6)), Number(lon.toFixed(6)));
        mapRef.current?.setView([lat, lon], 17);
        setResults([]);
        return;
      }
    }

    setSearching(true);
    try {
      const res = await api.geocode(q);
      const list = res.results || [];
      setResults(list);
      if (list.length === 0) {
        setSearchNote("No places found — try adding city name or paste lat, lon.");
      }
    } catch {
      setSearchNote("Geocoding unavailable offline — click directly on the map or enter coordinates.");
    } finally {
      setSearching(false);
    }
  }

  function handleUseMyLocation() {
    if (!navigator.geolocation) {
      setSearchNote("Browser geolocation is not available.");
      return;
    }
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        const lat = Number(pos.coords.latitude.toFixed(6));
        const lon = Number(pos.coords.longitude.toFixed(6));
        onSelectLocation(lat, lon);
        mapRef.current?.setView([lat, lon], 17);
      },
      () => setSearchNote("Location permission denied or unavailable.")
    );
  }

  return html`
    <div className="flex flex-col h-full gap-2.5">
      <!-- Search & Map Controls -->
      <div className="flex flex-wrap items-center gap-2 relative z-[500]">
        <form onSubmit=${handleSearch} className="flex-1 min-w-[240px] flex gap-1.5 relative">
          <input
            type="text"
            value=${searchQuery}
            onChange=${(e) => setSearchQuery(e.target.value)}
            placeholder="Search area/address (e.g. Madhapur Hyderabad) or paste lat, lon..."
            className="flex-1 bg-slate-950 border border-slate-700 rounded-lg px-3 py-1.5 text-xs text-slate-100 placeholder:text-slate-500"
          />
          <button
            type="submit"
            disabled=${searching}
            className="px-3 py-1.5 rounded-lg bg-sky-600 hover:bg-sky-500 text-xs font-medium text-white"
          >
            ${searching ? "Searching..." : "Find"}
          </button>

          ${results.length > 0 && html`
            <div className="absolute left-0 right-16 top-9 bg-slate-900 border border-slate-700 rounded-xl shadow-2xl overflow-hidden z-[600]">
              ${results.map((r, i) => html`
                <button
                  type="button"
                  key=${i}
                  onClick=${() => {
                    onSelectLocation(Number(r.latitude.toFixed(6)), Number(r.longitude.toFixed(6)), {
                      name: r.display_name.split(",")[0],
                      city: r.city,
                    });
                    mapRef.current?.setView([r.latitude, r.longitude], 17);
                    setResults([]);
                    setSearchQuery(r.display_name.split(",").slice(0, 2).join(","));
                  }}
                  className="w-full text-left px-3 py-2 text-xs hover:bg-slate-800 border-b border-slate-800 last:border-0 text-slate-200"
                >
                  <div className="font-medium truncate">${r.display_name}</div>
                  <div className="text-[10px] text-slate-400 font-mono">${r.latitude.toFixed(5)}, ${r.longitude.toFixed(5)}</div>
                </button>
              `)}
            </div>
          `}
        </form>

        <button
          type="button"
          onClick=${handleUseMyLocation}
          className="px-2.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700 text-xs text-slate-200"
        >
          Use My GPS
        </button>

        <div className="flex rounded-lg overflow-hidden border border-slate-700 text-xs">
          <button
            type="button"
            onClick=${() => setBasemap("street")}
            className=${`px-2.5 py-1.5 ${basemap === "street" ? "bg-sky-600 text-white" : "bg-slate-900 text-slate-300"}`}
          >
            Street
          </button>
          <button
            type="button"
            onClick=${() => setBasemap("satellite")}
            className=${`px-2.5 py-1.5 ${basemap === "satellite" ? "bg-sky-600 text-white" : "bg-slate-900 text-slate-300"}`}
          >
            Satellite
          </button>
        </div>
      </div>

      ${searchNote && html`<div className="text-xs text-amber-300">${searchNote}</div>`}

      <!-- Map Canvas -->
      <div className="relative flex-1 min-h-[380px]">
        <div ref=${containerRef} className="w-full h-full min-h-[380px] z-0 border border-slate-700/70 rounded-xl" />
        <div className="absolute bottom-3 left-3 z-[400] bg-slate-900/90 backdrop-blur px-3 py-1.5 rounded-lg border border-slate-700 text-xs text-slate-200">
          Click anywhere on the map or drag the blue pin to place the ${plotWidth}m × ${plotDepth}m plot
        </div>
      </div>
    </div>
  `;
}
