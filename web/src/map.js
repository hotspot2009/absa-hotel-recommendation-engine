import L from "leaflet";

export const OSM = {
  url: "https://tile.openstreetmap.org/{z}/{x}/{y}.png",
  options: { maxZoom: 19, attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors' },
};

export const pinIcon = L.divIcon({
  className: "pin-icon",
  iconSize: [32, 42], iconAnchor: [16, 40],
  html: '<svg width="32" height="42" viewBox="0 0 32 42" aria-hidden="true"><path d="M16 1C7.7 1 1 7.6 1 15.8 1 27 16 41 16 41s15-14 15-25.2C31 7.6 24.3 1 16 1Z" fill="#e8501b" stroke="#fff" stroke-width="2"/><circle cx="16" cy="16" r="5.5" fill="#b8e62e"/></svg>',
});

// Where the data has hotels: a smaller lava pin with a white dot. Your pin is larger, with a lime dot.
export const cityPinIcon = L.divIcon({
  className: "city-pin",
  iconSize: [24, 32], iconAnchor: [12, 30],
  html: '<svg width="24" height="32" viewBox="0 0 32 42" aria-hidden="true"><path d="M16 1C7.7 1 1 7.6 1 15.8 1 27 16 41 16 41s15-14 15-25.2C31 7.6 24.3 1 16 1Z" fill="#e8501b" stroke="#fff" stroke-width="2"/><circle cx="16" cy="16" r="5.5" fill="#fff"/></svg>',
});

export function rankIcon(rank, active) {
  return L.divIcon({ className: "rank-marker" + (active ? " is-active" : ""), iconSize: [34, 34], iconAnchor: [17, 17], html: `<span>${rank}</span>` });
}

export function createMap(el, view) {
  const map = L.map(el, { zoomControl: true });
  if (view) map.setView(view.center, view.zoom);
  L.tileLayer(OSM.url, OSM.options).addTo(map);
  return map;
}
