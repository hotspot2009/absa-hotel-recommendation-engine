// The UI resolves a dropped pin to the nearest city centre within 30 km (openapi.yaml, /api/cities).
export const CITY_RESOLVE_KM = 30;

export function haversineKm(aLat, aLng, bLat, bLng) {
  const r = Math.PI / 180, dLat = (bLat - aLat) * r, dLng = (bLng - aLng) * r;
  const x = Math.sin(dLat / 2) ** 2 + Math.cos(aLat * r) * Math.cos(bLat * r) * Math.sin(dLng / 2) ** 2;
  return 6371 * 2 * Math.asin(Math.sqrt(x));
}

export function resolveCity(cities, lat, lng) {
  let best = null;
  for (const c of cities) {
    if (c.lat == null) continue;
    const km = haversineKm(lat, lng, c.lat, c.lng);
    if (!best || km < best.km) best = { city: c, km };
  }
  return best && best.km <= CITY_RESOLVE_KM ? best : null;
}

export function editDistance(a, b) {
  const d = Array.from({ length: a.length + 1 }, (_, i) => [i, ...Array(b.length).fill(0)]);
  for (let j = 1; j <= b.length; j++) d[0][j] = j;
  for (let i = 1; i <= a.length; i++)
    for (let j = 1; j <= b.length; j++)
      d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
  return d[a.length][b.length];
}
