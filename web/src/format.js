export const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);
export const km1 = (n) => n.toFixed(1);
export const count = (n) => n.toLocaleString("en-GB");
// "London, United Kingdom" -> "London" and "United Kingdom"
export const cityShort = (name) => name.split(",")[0].trim();
export const cityCountry = (name) => name.split(",").slice(1).join(",").trim();

// Scores are plain averages of review sentiment, roughly -1 to +1. A true minus sign keeps columns aligned.
export function score(n) {
  if (n == null) return "";
  const fixed = Math.abs(n).toFixed(2);
  if (fixed === "0.00") return "0.00";
  return (n > 0 ? "+" : "−") + fixed;
}

// Where a bar sits on a -range..+range track, growing from the centre line. A mention sums all of one
// review's opinions about the aspect, so a score can pass 1; the caller widens the range to fit.
export function barStyle(n, range = 1) {
  const v = Math.max(-1, Math.min(1, (n ?? 0) / range));
  return { left: (v >= 0 ? 50 : 50 + v * 50) + "%", width: Math.abs(v) * 50 + "%" };
}

// Split review text so the aspect (and its plural) can be wrapped in <mark> without v-html.
export function highlight(text, aspect) {
  const escaped = aspect.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const re = new RegExp(`\\b(${escaped}(?:e?s)?)\\b`, "gi");
  const parts = [];
  let last = 0;
  for (const m of text.matchAll(re)) {
    if (m.index > last) parts.push({ text: text.slice(last, m.index) });
    parts.push({ text: m[0], mark: true });
    last = m.index + m[0].length;
  }
  if (last < text.length) parts.push({ text: text.slice(last) });
  return parts;
}
