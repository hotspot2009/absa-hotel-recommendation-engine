<script setup>
import { computed, nextTick, onMounted, ref } from "vue";
import Icon from "./Icon.vue";
import { api } from "../api.js";
import { barStyle, cap, highlight, km1, score } from "../format.js";

const props = defineProps({
  row: { type: Object, required: true },        // the results row: rank, score, mentions, hotel, distKm
  aspect: { type: String, required: true },
  cityName: { type: String, required: true },
  cityAverage: { type: Number, default: null },
  cityAverageScope: { type: String, default: null }, // "city" or "allCities"
});
const emit = defineEmits(["close"]);
const dlg = ref(null);
const closeBtn = ref(null);
const detail = ref(null);
const failed = ref("");
const returnFocus = document.activeElement;

const own = computed(() => detail.value?.aspect ?? {
  score: props.row.score, mentions: props.row.mentions, cityAverage: props.cityAverage, cityAverageScope: props.cityAverageScope,
});
// A thin city borrows the aspect's average across all cities, so the label says which one it is.
const avgLabel = computed(() => (own.value.cityAverageScope === "allCities" ? "All-cities average" : `${props.cityName} average`));
const avgName = computed(() => (own.value.cityAverageScope === "allCities" ? "all-cities average" : `${props.cityName} average`));
const diff = computed(() => (own.value.cityAverage == null ? null : own.value.score - own.value.cityAverage));
const where = computed(() => (props.row.distKm == null ? "no map location" : `${km1(props.row.distKm)} km from your pin`));

async function load() {
  failed.value = "";
  detail.value = null;
  try {
    detail.value = await api.hotel(props.row.hotel.id, props.aspect);
  } catch (e) {
    failed.value = e.message;
  }
}

function close() { dlg.value.close(); }
function onClose() {
  emit("close");
  if (returnFocus && document.contains(returnFocus)) returnFocus.focus();
}
function onClick(e) { if (e.target === dlg.value) close(); }

onMounted(async () => {
  dlg.value.showModal();
  await nextTick();
  closeBtn.value.focus();
  load();
});
</script>

<template>
  <dialog ref="dlg" class="detail" aria-labelledby="dlg-title" @close="onClose" @click="onClick">
    <div class="dlg-head">
      <div>
        <h2 id="dlg-title">{{ row.hotel.name }}</h2>
        <p class="sub">{{ cityName }}, {{ where }}. Ranked {{ row.rank }} for {{ aspect }}.</p>
      </div>
      <button ref="closeBtn" type="button" class="close-btn" aria-label="Close" style="margin-left: auto" @click="close"><Icon name="x" /></button>
    </div>

    <div class="dlg-body">
      <section class="dlg-section" aria-labelledby="s-aspect">
        <h3 id="s-aspect">How reviewers rate the <span class="asp-tag">{{ aspect }}</span></h3>
        <div class="aspect-grid">
          <div>
            <div class="compare-row is-hotel">
              <span class="label">This hotel</span>
              <div class="track"><div class="fill" :style="barStyle(own.score)" /></div>
              <span class="val">{{ score(own.score) }}</span>
            </div>
            <div v-if="own.cityAverage != null" class="compare-row">
              <span class="label">{{ avgLabel }}</span>
              <div class="track"><div class="fill is-city" :style="barStyle(own.cityAverage)" /></div>
              <span class="val">{{ score(own.cityAverage) }}</span>
            </div>
            <p v-if="diff != null" class="diff">
              <template v-if="Math.abs(diff) < 0.005">The same as the {{ avgName }}.</template>
              <template v-else><b>{{ Math.abs(diff).toFixed(2) }} {{ diff > 0 ? "above" : "below" }}</b> the {{ avgName }}.</template>
            </p>
            <p v-if="own.average != null" class="avg-line">Average of {{ own.mentions }} {{ own.mentions === 1 ? "mention" : "mentions" }}: <b>{{ score(own.average) }}</b></p>
            <p class="scale-note">0 is neutral. Above 0, reviewers were positive about the {{ aspect }}; below 0, negative. The score starts at the {{ avgName }} and moves toward this hotel's own average as more reviews come in.</p>
          </div>
          <div>
            <p class="mentions-line">{{ own.mentions }} {{ own.mentions === 1 ? "mention" : "mentions" }} <span>of {{ aspect }}</span></p>
            <p class="scale-note" style="margin: 0">A mention is one review's opinions about the {{ aspect }}, taken together.</p>
          </div>
        </div>
        <p v-if="own.mentions < 3" class="thin-note">
          Only {{ own.mentions === 1 ? "one review mentions" : own.mentions + " reviews mention" }} {{ aspect }} here, so this score is weak evidence.
        </p>
      </section>

      <p v-if="!detail && !failed" class="dlg-loading" aria-live="polite">Loading this hotel's reviews…</p>
      <div v-else-if="failed" class="state is-error" role="alert" style="margin-top: 20px">
        <h2>Could not load this hotel</h2>
        <p>{{ failed }}</p>
        <div class="actions"><button type="button" class="btn btn-primary" @click="load">Try again</button></div>
      </div>
      <template v-else>
        <section class="dlg-section" aria-labelledby="s-aspects">
          <h3 id="s-aspects">This hotel's strongest and weakest aspects</h3>
          <div class="aspect-cols">
            <table v-for="[caption, list] in [['Strongest', detail.strongest], ['Weakest', detail.weakest]]" :key="caption" class="mini">
              <caption>{{ caption }}</caption>
              <thead><tr><th scope="col">Aspect</th><th scope="col" class="n">Score</th><th scope="col" class="n">Mentions</th></tr></thead>
              <tbody>
                <tr v-for="a in list" :key="a.aspect"><td>{{ cap(a.aspect) }}</td><td class="n sc">{{ score(a.score) }}</td><td class="n">{{ a.mentions }}</td></tr>
                <tr v-if="!list.length"><td colspan="3" class="none">Not enough reviews yet.</td></tr>
              </tbody>
            </table>
          </div>
          <p class="mini-note">Only aspects with 2 or more mentions.</p>
        </section>
        <section class="dlg-section" aria-labelledby="s-reviews">
          <h3 id="s-reviews">Best reviews about the <span class="asp-tag">{{ aspect }}</span></h3>
          <ul v-if="detail.reviews.length" class="reviews">
            <li v-for="r in detail.reviews" :key="r.id" class="review">
              <p><template v-for="(part, i) in highlight(r.text, aspect)" :key="i"><mark v-if="part.mark">{{ part.text }}</mark><template v-else>{{ part.text }}</template></template></p>
              <div class="review-meta"><span>Positive opinion score for {{ aspect }}: <b>{{ score(r.score) }}</b></span></div>
            </li>
          </ul>
          <p v-else class="mini-note">No review of this hotel mentions {{ aspect }}.</p>
          <p class="review-legend">Highlighted: the aspect. Reviews are ordered by the positive opinions they hold about it.</p>
        </section>
      </template>
    </div>
  </dialog>
</template>
