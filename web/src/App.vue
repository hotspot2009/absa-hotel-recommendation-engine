<script setup>
import { computed, onMounted, watchEffect } from "vue";
import { route } from "./router.js";
import { store, loadAspects, loadCities } from "./store.js";
import SearchView from "./components/SearchView.vue";
import ResultsView from "./components/ResultsView.vue";

onMounted(() => { loadCities(); loadAspects(); });
const onResults = computed(() => route.value.path === "/results");
const railNote = computed(() => store.citiesState === "ready" ? `Hotel reviews from ${store.cities.length} European cities` : "");
watchEffect(() => { if (!onResults.value) document.title = "Hotel aspects"; });
</script>

<template>
  <header class="rail">
    <a class="brand" href="#/">Hotel aspects</a>
    <span class="rail-note">{{ railNote }}</span>
  </header>
  <ResultsView v-if="onResults" :key="'results'" />
  <SearchView v-else />
</template>
