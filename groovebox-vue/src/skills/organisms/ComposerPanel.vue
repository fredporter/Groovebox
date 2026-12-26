<template>
  <div class="usx-page usx-page--1col" data-usx-scroll-exception="editor">
    <div class="groovebox-card groovebox-card--hero usx-page__span-full">
      <p class="groovebox-eyebrow">Composer</p>
      <h2 class="groovebox-page-title">Pattern Editor</h2>
      <p class="usx-prose">
        Write a Groovebox markdown spec or drop a pattern file below. Use frontmatter for tempo and bars.
      </p>
    </div>

    <div
      class="drop-panel usx-page__span-full"
      :class="{ 'drop-panel--drag-over': dragOver }"
      @dragover.prevent="dragOver = true"
      @dragleave.prevent="dragOver = false"
      @drop.prevent="handleDrop"
      @click="triggerFileInput"
      tabindex="0"
      @keydown.enter="triggerFileInput"
    >
      <input
        ref="fileInputRef"
        class="usx-visually-hidden"
        type="file"
        accept=".md,.txt,.gmd"
        @change="handleFileSelect"
      />
      <div class="drop-panel-zone">
        <p class="drop-panel-text">Drop a markdown spec here or click to open</p>
        <p class="drop-panel-text drop-panel-hint">
          .md, .txt, .gmd files supported
        </p>
      </div>
    </div>

    <div class="groovebox-field usx-page__span-full">
      <label class="form-label" for="groovebox-pattern-name">Pattern Name</label>
      <input
        id="groovebox-pattern-name"
        type="text"
        v-model="groovebox.patternName"
        placeholder="my-pattern"
      />
    </div>

    <div class="groovebox-field usx-page__span-full">
      <label class="form-label" for="groovebox-markdown-spec">Markdown Spec</label>
      <textarea
        id="groovebox-markdown-spec"
        class="groovebox-editor"
        v-model="groovebox.markdown"
        placeholder="---&#10;tempo: 120&#10;bars: 4&#10;---&#10;"
      />
    </div>

    <div class="drop-panel-actions usx-page__span-full">
      <button
        type="button"
        class="usx-btn usx-btn--primary"
        @click="compile"
        :disabled="!groovebox.markdown.trim() || compiling"
      >
        {{ compiling ? 'Compiling...' : 'Compile' }}
      </button>
      <button
        type="button"
        class="usx-btn"
        @click="save"
        :disabled="!groovebox.markdown.trim() || saving"
      >
        {{ saving ? 'Saving...' : 'Save' }}
      </button>
    </div>

    <div v-if="groovebox.compiled" class="groovebox-card usx-page__span-full">
      <h3 class="groovebox-page-title mb-2">Compiled: {{ groovebox.compiled.title }}</h3>
      <div class="groovebox-lede mb-1">Tempo: {{ groovebox.compiled.tempo }} BPM | Bars: {{ groovebox.compiled.bars }}</div>
      <div
        v-for="track in groovebox.compiled.tracks"
        :key="track.id"
        class="mb-2"
      >
        <strong>{{ track.name }}</strong> ({{ track.instrument }}) — {{ track.notes?.length ?? 0 }} notes
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue';
import { useGrooveboxStore } from '../../stores/groovebox';
import { usePlaybackStore } from '../../stores/playback';

const groovebox = useGrooveboxStore();
const playback = usePlaybackStore();

const dragOver = ref(false);
const compiling = ref(false);
const saving = ref(false);
const fileInputRef = ref<HTMLInputElement | null>(null);

function triggerFileInput() {
  fileInputRef.value?.click();
}

function handleFileSelect(e: Event) {
  const input = e.target as HTMLInputElement;
  const file = input.files?.[0];
  if (file) {
    const reader = new FileReader();
    reader.onload = () => {
      groovebox.setMarkdown(reader.result as string);
      if (file.name) {
        groovebox.patternName = file.name.replace(/\.[^.]+$/, '');
      }
    };
    reader.readAsText(file);
  }
}

function handleDrop(e: DragEvent) {
  dragOver.value = false;
  const file = e.dataTransfer?.files?.[0];
  if (file) {
    const reader = new FileReader();
    reader.onload = () => {
      groovebox.setMarkdown(reader.result as string);
      groovebox.patternName = file.name.replace(/\.[^.]+$/, '');
    };
    reader.readAsText(file);
  }
}

async function compile() {
  compiling.value = true;
  try {
    await groovebox.parseAndCompile(groovebox.markdown);
    if (groovebox.playback) {
      playback.setPreview(groovebox.playback);
    }
  } catch {
    // snackbar handled in store
  } finally {
    compiling.value = false;
  }
}

async function save() {
  saving.value = true;
  try {
    await groovebox.savePattern(groovebox.patternName || 'untitled', groovebox.markdown);
  } catch {
    // snackbar handled in store
  } finally {
    saving.value = false;
  }
}
</script>
