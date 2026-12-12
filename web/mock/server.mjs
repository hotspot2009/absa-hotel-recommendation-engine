// Mock of the Spring Boot API, built from docs/openapi.yaml's examples, so the web app runs without a database.
//   npm run mock                                    (listens on 8090)
//   API_TARGET=http://localhost:8090 npm run dev    (the only change needed to switch back is API_TARGET)
import { createServer } from "node:http";

const cities = [
  { id: 1, name: "Amsterdam, Netherlands", lat: 52.3676, lng: 4.9041, hotelCount: 105 },
  { id: 4, name: "London, United Kingdom", lat: 51.5072, lng: -0.1276, hotelCount: 395 },
];
const aspects = [
  { aspect: "room", mentions: 8321 },
  { aspect: "staff", mentions: 6754 },
  { aspect: "location", mentions: 5037 },
];
const hotel = { id: 812, name: "Arbor Hyde Park", address: "8 10 Talbot Square Westminster Borough London W2 1TS United Kingdom", lat: 51.515, lng: -0.172 };
const unknownAspect = (a) => [404, { code: "unknown_aspect", message: `No review mentions the aspect "${a}".` }];

function handle(url) {
  const q = url.searchParams;
  if (url.pathname === "/api/cities") return [200, cities];
  if (url.pathname === "/api/aspects") {
    if (q.has("cityId") && !cities.some((c) => c.id === Number(q.get("cityId")))) return [404, { code: "unknown_city", message: `No city with id ${q.get("cityId")}.` }];
    return [200, aspects];
  }
  if (url.pathname === "/api/recommendations") {
    const aspect = (q.get("aspect") || "").toLowerCase();
    if (!aspects.some((a) => a.aspect === aspect)) return unknownAspect(aspect);
    const page = Number(q.get("page") || 1);
    const london = Number(q.get("cityId")) === 4;
    const rows = london && page === 1 ? [{ rank: 1, score: 0.273, mentions: 5, hotel }] : [];
    return [200, { page, pageSize: 10, total: london ? 1 : 0, cityAverage: london ? 0.18 : null, cityAverageScope: london ? "city" : null, rows }];
  }
  const m = url.pathname.match(/^\/api\/hotels\/(\d+)$/);
  if (m) {
    if (Number(m[1]) !== 812) return [404, { code: "unknown_hotel", message: `No hotel with id ${m[1]}.` }];
    return [200, {
      hotel: { ...hotel, city: "London, United Kingdom" },
      aspect: { name: "room", score: 0.273, average: 0.504, mentions: 5, cityAverage: 0.18, cityAverageScope: "city" },
      strongest: [{ aspect: "staff", score: 0.71, mentions: 6 }, { aspect: "location", score: 0.58, mentions: 4 }],
      weakest: [{ aspect: "breakfast", score: -0.12, mentions: 3 }],
      reviews: [{ id: 40211, text: "Very comfortable beds and a spotless room.", score: 1.02 }],
    }];
  }
  return [404, { code: "bad_request", message: "No such endpoint." }];
}

createServer((req, res) => {
  const [status, body] = handle(new URL(req.url, "http://mock"));
  res.writeHead(status, { "Content-Type": "application/json" });
  res.end(JSON.stringify(body));
}).listen(8090, () => console.log("mock API on http://localhost:8090"));
