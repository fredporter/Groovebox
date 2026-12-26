<template>
  <div
    class="groovebox-library-reader"
    :class="{ 'groovebox-library-reader--open': Boolean(selected) }"
  >
    <div class="usx-page usx-page--6col">
      <div class="groovebox-card groovebox-card--hero usx-page__span-full">
        <p class="groovebox-eyebrow">Library</p>
        <h2 class="groovebox-page-title">Pattern Library</h2>
        <p class="usx-prose">Browse saved patterns. Open a pattern to read it, then edit in the Composer.</p>
      </div>

      <div v-if="groovebox.library.length === 0" class="groovebox-card usx-page__span-full">
        <p class="groovebox-lede">No patterns in library yet. Save a pattern from the Composer to see it here.</p>
      </div>

      <article
        v-for="entry in groovebox.library"
        :key="entry.id"
        class="groovebox-card"
      >
        <h3 class="groovebox-page-title">{{ entry.name }}</h3>
        <p class="groovebox-lede mb-2">
          {{ entry.tempo }} BPM · {{ entry.track_count }} tracks
        </p>
        <p v-if="entry.description" class="usx-prose mb-2">{{ entry.description }}</p>
        <button type="button" class="usx-btn" @click="openPattern(entry.id)">
          Open
        </button>
      </article>

      <div v-if="loading" class="groovebox-lede usx-page__span-full">Loading...</div>
    </div>

    <div v-if="selected" class="usx-page usx-page--1col">
      <div class="groovebox-card usx-page__span-full">
        <div class="groovebox-row mb-2">
          <h3 class="groovebox-page-title">{{ selected.name }}</h3>
          <button type="button" class="usx-btn usx-btn--sm" @click="selected = null">Close</button>
        </div>
        <div class="usx-prose-frame">
          <article class="usx-prose">
            <h1>{{ selected.name }}</h1>
            <p>Tempo {{ selected.tempo }} BPM · {{ selected.track_count }} tracks</p>
            <p v-if="selected.description">{{ selected.description }}</p>
          </article>
        </div>
        <pre class="groovebox-source">{{ selectedDocument }}</pre>
        <div class="drop-panel-actions">
          <button type="button" class="usx-btn usx-btn--primary" @click="$emit('editPattern', selected.id)">
            Edit
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue';
import { useGrooveboxStore } from '../../stores/groovebox';
import type { LibraryEntry } from '../../types';
import * as api from '../../api/groovebox';

defineEmits<{ editPattern: [id: string] }>();

const groovebox = useGrooveboxStore();
const loading = ref(false);
const selected = ref<LibraryEntry | null>(null);
const selectedDocument = ref('');

onMounted(async () => {
  loading.value = true;
  await groovebox.loadLibrary();
  loading.value = false;
});

async function openPattern(id: string) {
  const entry = groovebox.library.find((item) => item.id === id) ?? null;
  selected.value = entry;
  selectedDocument.value = '';
  if (!entry) return;
  try {
    const detail = await api.fetchPattern(id);
    selectedDocument.value = groovebox.patternDocumentText(detail);
  } catch {
    selectedDocument.value = 'Pattern document could not be loaded.';
  }
}
</script>
