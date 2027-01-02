<template>
  <div class="groovebox-playback-bar">
    <button
      type="button"
      class="usx-btn usx-icon-button"
      :aria-label="playback.playing ? 'Stop' : 'Play'"
      @click="playback.playing ? playback.stop() : playback.play()"
    >
      <UIcon :name="playback.playing ? 'stop' : 'play_arrow'" :title="playback.playing ? 'Stop' : 'Play'" />
    </button>

    <button
      type="button"
      class="usx-btn usx-icon-button"
      :class="{ 'is-active': playback.loop }"
      aria-label="Loop"
      :aria-pressed="playback.loop"
      @click="playback.toggleLoop()"
    >
      <UIcon name="repeat" title="Loop" />
    </button>

    <label class="groovebox-playback-tempo">
      Tempo
      <input
        class="groovebox-tempo-input"
        type="number"
        :value="playback.tempo"
        @change="onTempoChange"
        min="20"
        max="300"
      />
      BPM
    </label>

    <div class="groovebox-playback-position">
      {{ playback.position }}
    </div>
  </div>
</template>

<script setup lang="ts">
import { usePlaybackStore } from '../../stores/playback';
import UIcon from '../atoms/UIcon.vue';

const playback = usePlaybackStore();

function onTempoChange(e: Event) {
  const target = e.target as HTMLInputElement;
  const bpm = parseInt(target.value, 10);
  if (!isNaN(bpm)) {
    playback.setTempo(bpm);
  }
}
</script>
