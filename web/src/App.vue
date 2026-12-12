<script setup>
import { computed, onMounted, watchEffect } from "vue";
import { route } from "./router.js";
import { loadAspects, loadCities } from "./store.js";
import Icon from "./components/Icon.vue";
import SearchView from "./components/SearchView.vue";
import ResultsView from "./components/ResultsView.vue";

onMounted(() => { loadCities(); loadAspects(); });
const onResults = computed(() => route.value.path === "/results");
watchEffect(() => { if (!onResults.value) document.title = "Hotel aspects"; });
</script>

<template>
  <!-- The results page has no header: its query bar's back button returns to the search (build-plan F02, D3). -->
  <header v-if="!onResults" class="rail">
    <a class="brand" href="#/">Hotel aspects</a>
    <a class="rail-link" href="https://github.com/hotspot2009/absa-hotel-recommendation-engine" target="_blank"
       rel="noopener"><Icon name="brand-github" />GitHub</a>
  </header>
  <ResultsView v-if="onResults" :key="'results'" />
  <SearchView v-else />
</template>
