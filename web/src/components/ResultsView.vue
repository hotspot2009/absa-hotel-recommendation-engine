<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from "vue";
import L from "leaflet";
import Icon from "./Icon.vue";
import HotelDialog from "./HotelDialog.vue";
import { api } from "../api.js";
import { route, go } from "../router.js";
import { store } from "../store.js";
import { editDistance, haversineKm } from "../geo.js";
import { cap, km1, score, cityShort } from "../format.js";
import { createMap, pinIcon, rankIcon } from "../map.js";

const PAGE_SIZE = 10;
const view = ref("loading"); // loading | data | empty | unknown | error
const data = ref(null);
const errorMessage = ref("");
const closeMatches = ref([]);
const cityTop = ref([]);
const activeId = ref(null);
const pane = ref("list");
const detailRow = ref(null);
const mapEl = ref(null);
const headingEl = ref(null);
const listEl = ref(null);
let map = null, layer = null, markers = {}, request = 0;

const query = computed(() => {
  const q = route.value.query;
  return {
    aspect: (q.aspect || "").trim().toLowerCase(),
    cityId: Number(q.city), lat: Number(q.lat), lng: Number(q.lng),
    page: Math.max(1, Math.floor(Number(q.page) || 1)),
  };
});
const city = computed(() => store.cities.find((c) => c.id === query.value.cityId));
const cityName = computed(() => (city.value ? cityShort(city.value.name) : ""));
const pages = computed(() => (data.value ? Math.ceil(data.value.total / PAGE_SIZE) : 0));
const rows = computed(() => (data.value?.rows ?? []).map((r) => ({
  ...r,
  distKm: r.hotel.lat == null ? null : haversineKm(query.value.lat, query.value.lng, r.hotel.lat, r.hotel.lng),
})));
const first = computed(() => (query.value.page - 1) * PAGE_SIZE + 1);
// Page buttons: first, last, and two either side of the current page, with gaps between.
const pageItems = computed(() => {
  const p = query.value.page, n = pages.value, out = [];
  for (let i = 1; i <= n; i++) {
    if (i === 1 || i === n || Math.abs(i - p) <= 2) out.push(i);
    else if (out[out.length - 1] !== "gap") out.push("gap");
  }
  return out;
});

function setQuery(changes) {
  const q = { ...query.value, ...changes };
  go("/results", { aspect: q.aspect, city: q.cityId, lat: q.lat, lng: q.lng, page: q.page });
}

async function load() {
  const q = query.value;
  if (!q.aspect || !Number.isFinite(q.lat) || !Number.isFinite(q.lng) || !Number.isFinite(q.cityId)) { go("/"); return; }
  Object.assign(store.last, { aspect: q.aspect, lat: q.lat, lng: q.lng, cityId: q.cityId });
  const mine = ++request;
  view.value = "loading";
  activeId.value = null;
  try {
    const page = await api.recommendations(q.cityId, q.aspect, q.page);
    if (mine !== request) return; // a newer search replaced this one
    if (page.total > 0 && !page.rows.length) { setQuery({ page: Math.ceil(page.total / PAGE_SIZE) }); return; }
    data.value = page;
    if (page.total > 0) { view.value = "data"; return; }
    view.value = "empty";
    const inCity = await api.aspects(q.cityId).catch(() => []);
    if (mine === request) cityTop.value = inCity.map((a) => a.aspect).filter((a) => a !== q.aspect).slice(0, 5);
  } catch (e) {
    if (mine !== request) return;
    data.value = null;
    if (e.code === "unknown_aspect") {
      view.value = "unknown";
      closeMatches.value = store.aspects.map((a) => ({ a: a.aspect, d: editDistance(q.aspect, a.aspect) }))
        .sort((x, y) => x.d - y.d || 0).slice(0, 3).map((x) => x.a);
    } else if (e.code === "unknown_city") {
      go("/");
    } else {
      view.value = "error";
      errorMessage.value = e.message;
    }
  }
}

function drawMarkers() {
  if (!map) return;
  layer.clearLayers();
  markers = {};
  const q = query.value;
  L.marker([q.lat, q.lng], { icon: pinIcon, interactive: false, keyboard: false, zIndexOffset: -1000 }).addTo(layer);
  const points = [];
  if (view.value === "data") {
    for (const r of rows.value) {
      if (r.hotel.lat == null) continue;
      const m = L.marker([r.hotel.lat, r.hotel.lng], {
        icon: rankIcon(r.rank, r.hotel.id === activeId.value), title: `${r.rank}. ${r.hotel.name}`, riseOnHover: true,
      }).addTo(layer);
      m.on("click", () => openDetail(r));
      m.on("mouseover", () => { activeId.value = r.hotel.id; });
      markers[r.hotel.id] = m;
      points.push([r.hotel.lat, r.hotel.lng]);
    }
  }
  map.invalidateSize();
  // Fit only once the page's hotels are in. Fitting to the pin while loading started a zoom-in, and Leaflet drops a
  // second fit that arrives mid-animation, so a fast answer left the map zoomed in on every other page change.
  if (view.value === "loading") return;
  const pinLatLng = L.latLng(q.lat, q.lng);
  map.fitBounds(points.length ? L.latLngBounds(points).extend(pinLatLng) : pinLatLng.toBounds(4000), { padding: [28, 28] });
}

function openDetail(row) {
  activeId.value = row.hotel.id;
  document.querySelector(`.board tr[data-id="${row.hotel.id}"]`)?.scrollIntoView({ block: "nearest" });
  detailRow.value = row;
}

async function goToPage(p) {
  if (p < 1 || p > pages.value || p === query.value.page) return;
  setQuery({ page: p });
  await nextTick();
  listEl.value.scrollTop = 0;
  headingEl.value.focus({ preventScroll: true });
}

function showPane(p) {
  pane.value = p;
  if (p === "map") nextTick(drawMarkers);
}

watch(() => route.value.query, () => { detailRow.value = null; load(); }, { deep: true });
watch([view, rows], drawMarkers);
watch(activeId, (id) => {
  for (const [hid, m] of Object.entries(markers)) m.getElement()?.classList.toggle("is-active", Number(hid) === id);
});
watch([() => query.value.aspect, cityName], ([a, c]) => { if (c) document.title = `${cap(a)} in ${c}: Hotel aspects`; }, { immediate: true });
watch(() => store.citiesState, (s) => { if (s === "ready" && !city.value) go("/"); });

onMounted(() => {
  map = createMap(mapEl.value);
  layer = L.layerGroup().addTo(map);
  load();
});
onBeforeUnmount(() => { map?.remove(); map = null; });
</script>

<template>
  <main class="results" :data-pane="pane">
    <div class="query-bar">
      <p class="query" style="margin: 0">
        <span class="q-aspect">{{ query.aspect }}</span><span>in</span><span class="plate-inline">{{ cityName || "…" }}</span>
      </p>
      <div class="view-toggle" role="group" aria-label="Show">
        <button type="button" :aria-pressed="String(pane === 'list')" @click="showPane('list')"><Icon name="list" />List</button>
        <button type="button" :aria-pressed="String(pane === 'map')" @click="showPane('map')"><Icon name="map" />Map</button>
      </div>
      <a class="back-btn" href="#/" aria-label="Back to search"><Icon name="left" /></a>
    </div>
    <div class="results-grid">
      <div ref="mapEl" class="results-map map" aria-label="Map of the hotels on this page" />
      <section ref="listEl" class="results-list" aria-labelledby="results-h">
        <div class="list-head">
          <h1 id="results-h" ref="headingEl" tabindex="-1">Hotels ranked by {{ query.aspect }}</h1>
          <p aria-live="polite">
            <template v-if="view === 'loading'">Loading hotels…</template>
            <template v-else-if="view === 'data'">{{ data.total }} {{ data.total === 1 ? "hotel" : "hotels" }} in {{ cityName }} whose reviews mention {{ query.aspect }}.</template>
            <template v-else-if="view === 'empty' || view === 'unknown'">No hotels found</template>
          </p>
        </div>

        <div class="list-body" :aria-busy="String(view === 'loading')">
          <table v-if="view === 'loading' || view === 'data'" class="board">
            <caption class="sr-only">Hotels ranked by {{ query.aspect }} score</caption>
            <thead>
              <tr>
                <th scope="col" class="c-rank">#</th>
                <th scope="col">Hotel</th>
                <th scope="col" class="c-aspect">{{ cap(query.aspect) }} score</th>
                <th scope="col" class="c-num">Mentions</th>
              </tr>
            </thead>
            <tbody v-if="view === 'loading'">
              <tr v-for="n in PAGE_SIZE" :key="n" aria-hidden="true">
                <td class="c-rank"><span class="skel" style="width: 16px; margin: auto" /></td>
                <td><span class="skel" style="width: 60%; height: 14px" /><span class="skel" style="width: 30%; margin-top: 8px" /></td>
                <td class="c-aspect"><span class="skel" style="width: 36px; height: 18px; margin-left: auto" /></td>
                <td class="c-num"><span class="skel" style="width: 24px; margin-left: auto" /></td>
              </tr>
            </tbody>
            <tbody v-else>
              <tr v-for="r in rows" :key="r.hotel.id" :data-id="r.hotel.id" :class="{ 'is-active': r.hotel.id === activeId }"
                  @click="openDetail(r)" @mouseover="activeId = r.hotel.id">
                <td class="c-rank"><span class="rank-plate">{{ r.rank }}</span></td>
                <td>
                  <button type="button" class="hotel-link" @click.stop="openDetail(r)">{{ r.hotel.name }}</button>
                  <span v-if="r.distKm == null" class="hotel-sub no-loc">No map location</span>
                  <span v-else class="hotel-sub">{{ km1(r.distKm) }} km<span class="dist-long"> from your pin</span></span>
                </td>
                <td class="c-aspect">
                  <span class="score" :class="{ 'is-thin': r.mentions < 3 }">{{ score(r.score) }}</span>
                  <span v-if="r.mentions < 3" class="thin">{{ r.mentions === 1 ? "1 review" : r.mentions + " reviews" }}</span>
                </td>
                <td class="c-num">{{ r.mentions }}</td>
              </tr>
            </tbody>
          </table>

          <div v-else-if="view === 'error'" class="state is-error" role="alert">
            <h2>Could not load hotels</h2>
            <p>{{ errorMessage }} Your search is kept, so trying again is safe.</p>
            <div class="actions"><button type="button" class="btn btn-primary" @click="load">Try again</button></div>
          </div>

          <div v-else-if="view === 'unknown'" class="state">
            <h2>No reviews mention "{{ query.aspect }}"</h2>
            <p>The extractor hasn't found this aspect in any review.{{ closeMatches.length ? " Try a close match:" : "" }}</p>
            <div class="actions">
              <button v-for="a in closeMatches" :key="a" type="button" class="chip" @click="setQuery({ aspect: a, page: 1 })">{{ cap(a) }}</button>
              <a class="btn btn-ghost" href="#/">Change search</a>
            </div>
          </div>

          <div v-else-if="view === 'empty'" class="state">
            <h2>No hotels in {{ cityName }} mention {{ query.aspect }}</h2>
            <p>Reviews of {{ cityName }} hotels don't talk about {{ query.aspect }}. Rank by something reviewers there mention often.</p>
            <template v-if="cityTop.length">
              <h3>Often mentioned in {{ cityName }}</h3>
              <div class="actions">
                <button v-for="a in cityTop" :key="a" type="button" class="chip" @click="setQuery({ aspect: a, page: 1 })">{{ cap(a) }}</button>
              </div>
            </template>
          </div>
        </div>

        <nav v-if="view === 'data' && pages > 1" class="pager" aria-label="Result pages">
          <span class="pager-info">{{ first }} to {{ first + rows.length - 1 }} of {{ data.total }}</span>
          <div class="pager-pages">
            <button type="button" class="page-btn" :disabled="query.page === 1" aria-label="Previous page" @click="goToPage(query.page - 1)"><Icon name="left" /></button>
            <template v-for="(p, i) in pageItems" :key="i">
              <span v-if="p === 'gap'" class="pager-gap" aria-hidden="true">…</span>
              <button v-else type="button" class="page-btn" :aria-current="p === query.page ? 'page' : null"
                      :aria-label="`Page ${p}`" @click="goToPage(p)">{{ p }}</button>
            </template>
            <button type="button" class="page-btn" :disabled="query.page === pages" aria-label="Next page" @click="goToPage(query.page + 1)"><Icon name="right" /></button>
          </div>
        </nav>
      </section>
    </div>
    <HotelDialog v-if="detailRow" :row="detailRow" :aspect="query.aspect" :city-name="cityName"
                 :city-average="data?.cityAverage ?? null" :city-average-scope="data?.cityAverageScope ?? null"
                 @close="detailRow = null" />
  </main>
</template>
