<script setup>
import { TABLER } from "../tabler-icons.js";

defineProps({ name: { type: String, required: true } });
const PATHS = {
  search: ["M18 11a7 7 0 1 1-14 0 7 7 0 0 1 14 0Z", "m20 20-3.5-3.5"],
  arrow: ["M5 12h14M13 6l6 6-6 6"],
  x: ["M6 6l12 12M18 6 6 18"],
  left: ["m15 6-6 6 6 6"],
  right: ["m9 6 6 6-6 6"],
  list: ["M8 6h12M8 12h12M8 18h12M4 6h.01M4 12h.01M4 18h.01"],
  map: ["M9 4 3 6v14l6-2 6 2 6-2V4l-6 2-6-2Z", "M9 4v14M15 6v14"],
};
</script>

<template>
  <!-- Tabler icons are static strings from tabler-icons.js, never user input, so v-html is safe here. -->
  <svg v-if="TABLER[name]" class="icon" viewBox="0 0 24 24" aria-hidden="true" v-html="TABLER[name]" />
  <svg v-else class="icon" viewBox="0 0 24 24" aria-hidden="true"><path v-for="d in PATHS[name]" :key="d" :d="d" /></svg>
</template>
