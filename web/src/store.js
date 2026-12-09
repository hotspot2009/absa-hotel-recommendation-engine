import { reactive } from "vue";
import { api } from "./api.js";

// Loaded once: cities for resolving the pin, aspects for autocomplete and the popular chips.
export const store = reactive({
  cities: [], citiesState: "loading",
  aspects: [], aspectsState: "loading",
  // The last search, so coming back from results keeps it filled in.
  last: { aspect: "", lat: null, lng: null, cityId: null },
});

export async function loadCities() {
  store.citiesState = "loading";
  try {
    store.cities = await api.cities();
    store.citiesState = "ready";
  } catch {
    store.citiesState = "error";
  }
}

export async function loadAspects() {
  store.aspectsState = "loading";
  try {
    store.aspects = await api.aspects();
    store.aspectsState = "ready";
  } catch {
    store.aspectsState = "error";
  }
}
