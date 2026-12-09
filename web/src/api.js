// The Spring Boot API (docs/openapi.yaml). In production nginx proxies /api; in dev, Vite does.
export class ApiError extends Error {
  constructor(status, code, message) {
    super(message);
    this.status = status;
    this.code = code;
  }
}

async function get(path, params = {}) {
  const qs = new URLSearchParams(Object.entries(params).filter(([, v]) => v != null && v !== ""));
  const url = path + (qs.size ? "?" + qs : "");
  let res;
  try {
    res = await fetch(url, { headers: { Accept: "application/json" } });
  } catch {
    throw new ApiError(0, "network", "The hotel service could not be reached.");
  }
  const body = await res.json().catch(() => null);
  if (!res.ok) {
    if (!body?.code && res.status >= 502 && res.status <= 504) {
      throw new ApiError(res.status, "unavailable", "The hotel service isn't answering right now.");
    }
    throw new ApiError(res.status, body?.code ?? "http_" + res.status,
      body?.message ?? `The hotel service answered with an error (HTTP ${res.status}).`);
  }
  return body;
}

export const api = {
  cities: () => get("/api/cities"),
  aspects: (cityId) => get("/api/aspects", { cityId }),
  recommendations: (cityId, aspect, page) => get("/api/recommendations", { cityId, aspect, page }),
  hotel: (id, aspect) => get(`/api/hotels/${id}`, { aspect }),
};
