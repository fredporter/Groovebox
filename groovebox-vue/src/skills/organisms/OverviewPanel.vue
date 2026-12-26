<template>
  <div class="usx-page usx-page--6col">
    <div class="groovebox-card groovebox-card--hero usx-page__span-full">
      <p class="groovebox-eyebrow">Status</p>
      <h2 class="groovebox-page-title">System Overview</h2>
      <p class="usx-prose">Groovebox bootstrap status, Songscribe bridge, and runtime health.</p>
    </div>

    <div class="groovebox-card usx-page__span-3">
      <h3 class="groovebox-page-title mb-2">Bootstrap</h3>
      <div v-if="!groovebox.bootstrapStatus" class="groovebox-lede">Loading...</div>
      <div v-else class="groovebox-lede">
        <div>Version: {{ groovebox.bootstrapStatus.groovebox_version }}</div>
        <div class="groovebox-nav-status">
          Songscribe:
          <span :class="['groovebox-nav-dot', groovebox.bootstrapStatus.songscribe_running ? 'dot-online' : 'dot-offline']" aria-hidden="true" />
          {{ groovebox.bootstrapStatus.songscribe_running ? 'Running' : 'Offline' }}
        </div>
        <div v-if="groovebox.bootstrapStatus.songscribe_cloned">
          Cloned: Yes · URL: {{ groovebox.bootstrapStatus.songscribe_url }}
        </div>
      </div>
      <button type="button" class="usx-btn mt-2" @click="groovebox.loadBootstrap()">Refresh</button>
    </div>

    <DiagnosticsPanel />
  </div>
</template>

<script setup lang="ts">
import { onMounted } from 'vue';
import { useGrooveboxStore } from '../../stores/groovebox';
import DiagnosticsPanel from './DiagnosticsPanel.vue';

defineEmits<{ navigate: [page: string] }>();

const groovebox = useGrooveboxStore();

onMounted(() => {
  groovebox.loadBootstrap();
});
</script>
