<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from "vue";
import L from "leaflet";
import Icon from "./Icon.vue";
import { store, loadCities, loadAspects } from "../store.js";
import { go } from "../router.js";
import { resolveCity } from "../geo.js";
import { cap, count, km1, cityShort, cityCountry } from "../format.js";
import { createMap, pinIcon, cityPinIcon } from "../map.js";
import { HOME_ICONS } from "../tabler-icons.js";

const input = ref(store.last.aspect);
const aspect = ref(store.last.aspect);
const listOpen = ref(false);
const active = ref(-1);
const invalid = ref(false);
const stepShown = ref(!!store.last.aspect);
const entering = ref(false);
const pin = ref(store.last.lat != null ? { lat: store.last.lat, lng: store.last.lng } : null);
const inputEl = ref(null);
const mapEl = ref(null);
const stepEl = ref(null);
let map = null, pinMarker = null, cityLayer = null;
const CITY_PINS_BELOW_ZOOM = 10; // past city level the city pins would sit on top of hotels

const known = (name) => store.aspects.find((a) => a.aspect === name);
// The extractor keeps the jar's habit of taking a pronoun subject as an aspect ("it", "we"). Those stay
// searchable, but they make poor examples, so the chips skip them (the data fix is in backlog.md).
const PRONOUNS = new Set(["i", "we", "you", "he", "she", "it", "they", "this", "that", "which", "who", "everything", "everyone"]);
const popular = computed(() => store.aspects.filter((a) => !PRONOUNS.has(a.aspect)).slice(0, 8));
const suggestions = computed(() => {
  const q = input.value.trim().toLowerCase();
  return q ? store.aspects.filter((a) => a.aspect.includes(q)).slice(0, 6) : [];
});
const hit = computed(() => (pin.value ? resolveCity(store.cities, pin.value.lat, pin.value.lng) : null));
const cityId = computed(() => hit.value?.city.id ?? null);

const hint = computed(() => {
  if (invalid.value) return "Type an aspect, or pick one of the popular ones below.";
  if (aspect.value) {
    const k = known(aspect.value);
    if (k) return `${count(k.mentions)} reviews mention ${aspect.value}. Now choose the area.`;
    if (store.aspectsState === "ready") return `No reviews mention "${aspect.value}" yet. You can still search, or pick another aspect.`;
  }
  if (store.aspectsState === "error") return "The aspect list didn't load, so there are no suggestions. You can still type an aspect.";
  return "Start typing to see aspects reviewers mention.";
});
const searchWhy = computed(() => {
  if (!aspect.value) return "Enter an aspect first.";
  if (store.citiesState === "error") return "The city list didn't load. Try again below.";
  if (!pin.value) return "Drop a pin to continue.";
  if (!cityId.value) return "Move the pin into a city we have hotels for.";
  return `Hotels across ${cityShort(hit.value.city.name)}.`;
});
const cityNames = computed(() => store.cities.map((c) => cityShort(c.name)).join(", "));

function openList() { listOpen.value = !!input.value.trim(); active.value = -1; }
function closeList() { listOpen.value = false; active.value = -1; }
function move(step) {
  if (!listOpen.value) openList();
  const n = suggestions.value.length;
  if (n) active.value = (active.value + step + n) % n;
}
function onKey(e) {
  if (e.key === "ArrowDown") { e.preventDefault(); move(1); }
  else if (e.key === "ArrowUp") { e.preventDefault(); move(-1); }
  else if (e.key === "Escape") closeList();
  else if (e.key === "Enter" && listOpen.value && active.value >= 0) {
    e.preventDefault();
    setAspect(suggestions.value[active.value].aspect);
  }
}
function onInput() { invalid.value = false; openList(); }
function onBlur() { setTimeout(closeList, 120); }

function setAspect(name) {
  const value = name.trim().toLowerCase();
  if (!value) { invalid.value = true; inputEl.value.focus(); return; }
  invalid.value = false;
  aspect.value = value;
  input.value = value;
  store.last.aspect = value;
  closeList();
  showStep();
}

async function showStep() {
  const wasHidden = !stepShown.value;
  stepShown.value = true;
  entering.value = wasHidden;
  await nextTick();
  initMap();
  requestAnimationFrame(() => {
    map.invalidateSize();
    if (wasHidden) {
      const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
      stepEl.value.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "start" });
    }
  });
}

function initMap() {
  if (map) return;
  map = createMap(mapEl.value, { center: [48.6, 7.5], zoom: 5 });
  map.on("click", (e) => placePin(e.latlng.lat, e.latlng.lng, true));
  cityLayer = L.layerGroup();
  map.on("zoomend", showCityPins);
  drawCityPins();
  if (pin.value) { drawPin(); map.setView([pin.value.lat, pin.value.lng], 12); }
  showCityPins();
}

// One pin per city at its centre, in place of a city dropdown; the city's name shows on hover. Leaflet's keyboard
// option makes each one a focusable role="button", but Leaflet 1.9 doesn't turn Enter into a click, so the keydown
// handler does.
function drawCityPins() {
  if (!cityLayer) return;
  cityLayer.clearLayers();
  for (const city of store.cities) {
    // The city your pin is in has no city pin of its own, so the two lava pins never sit on top of each other.
    if (city.lat == null || city.id === cityId.value) continue;
    const name = cityShort(city.name);
    const m = L.marker([city.lat, city.lng], { icon: cityPinIcon, keyboard: true, riseOnHover: true, title: name });
    m.on("add", () => {
      const el = m.getElement();
      el?.setAttribute("aria-label", `Choose ${name}`);
      el?.addEventListener("keydown", (e) => {
        if (e.key !== "Enter" && e.key !== " ") return;
        e.preventDefault();
        pickCity(city);
      });
    });
    m.on("click", () => pickCity(city));
    m.addTo(cityLayer);
  }
}

function showCityPins() {
  if (!map || !cityLayer) return;
  if (map.getZoom() < CITY_PINS_BELOW_ZOOM) cityLayer.addTo(map);
  else cityLayer.remove();
}

function drawPin() {
  const { lat, lng } = pin.value;
  if (!pinMarker) {
    pinMarker = L.marker([lat, lng], { icon: pinIcon, draggable: true, keyboard: true, title: "Your pin" }).addTo(map);
    pinMarker.on("dragend", () => { const p = pinMarker.getLatLng(); placePin(p.lat, p.lng, false); });
  } else {
    pinMarker.setLatLng([lat, lng]);
  }
}

function placePin(lat, lng, zoomIn) {
  pin.value = { lat, lng };
  Object.assign(store.last, { lat, lng });
  drawPin();
  if (zoomIn && hit.value && map.getZoom() < 10) map.setView([lat, lng], 12);
}

// One zoom level closer, centred on the city (Niaz, 2026-12-11), with your pin at its centre.
function pickCity(city) {
  placePin(city.lat, city.lng, false);
  // Focus the pin only once the zoom has finished: Leaflet pans a focused marker into view, and a pan during the
  // zoom animation cuts the zoom short and leaves the city off centre.
  map.once("moveend", () => pinMarker?.getElement()?.focus({ preventScroll: true }));
  map.setView([city.lat, city.lng], map.getZoom() + 1);
}

function search() {
  store.last.cityId = cityId.value;
  go("/results", { aspect: aspect.value, city: cityId.value, lat: pin.value.lat.toFixed(5), lng: pin.value.lng.toFixed(5) });
}

watch(cityId, (id) => { store.last.cityId = id; });
watch([() => store.cities, cityId], drawCityPins);

// The decorative icon beside the heading (build-plan F02, D6). It stops while hovered and stays still under
// reduced motion. Niaz removed its pause button, so WCAG 2.2.2's pause control is a known gap (DESIGN.md).
const iconAt = ref(0);
const iconHovered = ref(false);
const motionQuery = matchMedia("(prefers-reduced-motion: reduce)");
const reduceMotion = ref(motionQuery.matches);
const onMotionChange = (e) => { reduceMotion.value = e.matches; };
let iconTimer = null;
onMounted(() => {
  motionQuery.addEventListener("change", onMotionChange);
  iconTimer = setInterval(() => {
    if (!iconHovered.value && !reduceMotion.value) iconAt.value = (iconAt.value + 1) % HOME_ICONS.length;
  }, 3000);
});
onBeforeUnmount(() => { clearInterval(iconTimer); motionQuery.removeEventListener("change", onMotionChange); });
onMounted(() => { if (stepShown.value) showStep(); });
onBeforeUnmount(() => { map?.remove(); map = null; });
</script>

<template>
  <main>
    <div class="first" :class="{ 'is-compact': stepShown }">
      <section class="intro" aria-labelledby="intro-h">
        <div class="intro-head">
          <div class="icon-cycle">
            <div class="icon-tile" aria-hidden="true" @mouseenter="iconHovered = true" @mouseleave="iconHovered = false">
              <Transition name="icon-fade" mode="out-in"><Icon :key="HOME_ICONS[iconAt]" :name="HOME_ICONS[iconAt]" /></Transition>
            </div>
          </div>
          <h1 id="intro-h">Find hotels by what matters most</h1>
        </div>
        <p class="lede">Name an aspect. We rank hotels by what reviewers said about it.</p>
        <form class="searchbar" role="search" novalidate :aria-invalid="invalid ? 'true' : null" @submit.prevent="setAspect(input)">
          <div class="searchbar-field">
            <Icon name="search" />
            <label for="aspect-input" class="sr-only">Aspect</label>
            <input id="aspect-input" ref="inputEl" v-model="input" type="text" role="combobox"
                   aria-autocomplete="list" :aria-expanded="String(listOpen)" aria-controls="aspect-list"
                   aria-describedby="aspect-hint" :aria-activedescendant="active >= 0 ? `opt-${active}` : null"
                   autocomplete="off" spellcheck="false" placeholder="breakfast, staff, quiet room"
                   @input="onInput" @keydown="onKey" @blur="onBlur">
            <button class="btn btn-primary" type="submit">Next: choose area <Icon name="arrow" /></button>
          </div>
          <ul v-show="listOpen" id="aspect-list" class="suggest" role="listbox" aria-label="Aspects in reviews">
            <li v-for="(a, i) in suggestions" :id="`opt-${i}`" :key="a.aspect" role="option"
                :aria-selected="String(i === active)" @mousedown.prevent="setAspect(a.aspect)">
              <span>{{ a.aspect }}</span><span class="count">{{ count(a.mentions) }} mentions</span>
            </li>
            <li v-if="!suggestions.length" class="empty" role="option" aria-disabled="true" aria-selected="false">
              No reviews mention "{{ input.trim() }}". You can still search for it.
            </li>
          </ul>
        </form>
        <p id="aspect-hint" class="hint" :class="{ 'is-error': invalid }" aria-live="polite">{{ hint }}</p>
      </section>
      <section class="examples" aria-labelledby="examples-h">
        <h2 id="examples-h">Popular aspects</h2>
        <ul v-if="store.aspectsState === 'loading'" class="chips" aria-busy="true">
          <li v-for="n in 8" :key="n"><span class="skel" style="width: 92px; height: 40px" /></li>
        </ul>
        <p v-else-if="store.aspectsState === 'error'" class="hint is-error">
          Popular aspects didn't load.
          <button type="button" class="btn btn-ghost" style="min-height: 32px; margin-left: 8px" @click="loadAspects">Try again</button>
        </p>
        <ul v-else class="chips">
          <li v-for="a in popular" :key="a.aspect">
            <button type="button" class="chip" :aria-pressed="String(a.aspect === aspect)" @click="setAspect(a.aspect)">
              {{ cap(a.aspect) }}<span class="count">{{ count(a.mentions) }}</span>
            </button>
          </li>
        </ul>
      </section>
    </div>

    <section v-show="stepShown" ref="stepEl" class="location" :class="{ 'is-entering': entering }"
             aria-labelledby="loc-h" @animationend="entering = false">
      <div ref="mapEl" class="map" role="application" aria-label="Map. Click to drop a pin." />
      <aside class="loc-panel">
        <div>
          <h2 id="loc-h">Where are you staying?</h2>
          <p class="step-aspect">Ranking by <b>{{ aspect }}</b>.</p>
        </div>
        <p>Click the map to drop a pin, or click one of the city pins to start there. Drag the pin to move it. We work out the city from the pin.</p>
        <div v-if="store.citiesState === 'error'" class="plate is-none" role="alert">
          <span class="plate-name">The city list didn't load</span>
          <span class="plate-sub">Without it we can't tell which city the pin is in.</span>
          <button type="button" class="btn btn-ghost" style="margin-top: 8px; align-self: flex-start" @click="loadCities">Try again</button>
        </div>
        <div v-else-if="!pin" class="plate is-empty" aria-live="polite"><span class="plate-name">No pin yet</span></div>
        <div v-else-if="!hit" class="plate is-none" aria-live="polite">
          <span class="plate-name">No hotels near this pin</span>
          <span class="plate-sub">The data covers {{ cityNames }}. Drop the pin in one of them.</span>
        </div>
        <div v-else class="plate" aria-live="polite">
          <span class="plate-name">{{ cityShort(hit.city.name) }}</span>
          <span class="plate-sub">{{ cityCountry(hit.city.name) }}, pin {{ km1(hit.km) }} km from the centre</span>
        </div>
        <button id="search-btn" class="btn btn-primary btn-block" type="button" :disabled="!aspect || !cityId"
                aria-describedby="search-why" @click="search">Search hotels</button>
        <p id="search-why" class="why">{{ searchWhy }}</p>
      </aside>
    </section>
  </main>
</template>
