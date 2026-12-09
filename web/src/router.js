import { ref } from "vue";

// Two views, so a hash router is enough: #/ (search) and #/results?aspect=&city=&lat=&lng=&page=
function parse() {
  const [path, qs] = (location.hash.slice(1) || "/").split("?");
  return { path, query: Object.fromEntries(new URLSearchParams(qs || "")) };
}

export const route = ref(parse());
window.addEventListener("hashchange", () => { route.value = parse(); });

export function go(path, query) {
  location.hash = "#" + path + (query ? "?" + new URLSearchParams(query) : "");
}
