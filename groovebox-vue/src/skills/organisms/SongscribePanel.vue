<template>
  <div class="usx-page usx-page--6col">
    <div class="groovebox-card groovebox-card--hero usx-page__span-full">
      <p class="groovebox-eyebrow">Songscribe</p>
      <h2 class="groovebox-page-title">Audio Transcription</h2>
      <p class="usx-prose">
        Songscribe provides AI-powered stem isolation and audio transcription.
        It runs as a local Docker service or standalone runtime.
      </p>
    </div>

    <div class="groovebox-card usx-page__span-3">
      <h3 class="groovebox-page-title mb-2">Service Status</h3>
      <div class="groovebox-nav-status mb-2">
        <span class="groovebox-nav-dot" :class="songscribe.status?.running ? 'dot-online' : 'dot-offline'" aria-hidden="true" />
        <span>{{ songscribe.status?.running ? 'Running' : 'Offline' }}</span>
      </div>
      <span v-if="songscribe.status?.url" class="groovebox-muted">
        {{ songscribe.status.url }}
      </span>

      <div class="drop-panel-actions">
        <button
          type="button"
          class="usx-btn"
          @click="songscribe.startRuntime('local')"
          :disabled="songscribe.loading"
        >
          Start Runtime
        </button>
        <button
          type="button"
          class="usx-btn"
          @click="songscribe.stopRuntime('local')"
          :disabled="songscribe.loading"
        >
          Stop Runtime
        </button>
      </div>
    </div>

    <div class="groovebox-card usx-page__span-3" v-if="songscribe.dockerInfo">
      <h3 class="groovebox-page-title mb-2">Docker Control</h3>
      <p class="groovebox-lede mb-2">
        Docker compose available: {{ songscribe.dockerInfo.compose_exists ? 'Yes' : 'No' }}
        <br />Can control: {{ songscribe.dockerInfo.can_control ? 'Yes' : 'No' }}
      </p>
      <div class="drop-panel-actions">
        <button
          type="button"
          class="usx-btn"
          @click="songscribe.startDocker()"
          :disabled="!songscribe.dockerInfo.can_control || songscribe.loading"
        >
          Start Docker
        </button>
        <button
          type="button"
          class="usx-btn"
          @click="songscribe.stopDocker()"
          :disabled="!songscribe.dockerInfo.can_control || songscribe.loading"
        >
          Stop Docker
        </button>
      </div>
    </div>

    <div class="groovebox-card usx-page__span-full" v-if="songscribe.status?.running && songscribe.status?.url">
      <h3 class="groovebox-page-title mb-2">Songscribe UI</h3>
      <iframe
        class="songscribe-embed"
        :src="songscribe.status.url"
        title="Songscribe"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted } from 'vue';
import { useSongscribeStore } from '../../stores/songscribe';

const songscribe = useSongscribeStore();

onMounted(() => {
  songscribe.refreshAll();
});
</script>
