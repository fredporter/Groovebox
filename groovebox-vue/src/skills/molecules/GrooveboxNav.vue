<template>
  <header class="groovebox-nav usx-topbar" aria-label="Main">
    <div class="groovebox-nav-top">
      <div class="groovebox-nav-brand">
        <span class="groovebox-nav-title">Groovebox</span>
      </div>
      <nav class="groovebox-nav-links" aria-label="Pages">
        <button
          v-for="item in navItems"
          :key="item.id"
          type="button"
          class="usx-btn usx-btn--sm"
          role="tab"
          :aria-selected="currentPage === item.id"
          :class="{ 'is-active': currentPage === item.id }"
          @click="$emit('navigate', item.id)"
          :title="item.id === 'songscribe' && !songscribeRunning ? 'Songscribe is offline' : item.label"
        >
          <span>{{ item.label }}</span>
          <span
            v-if="item.id === 'songscribe'"
            class="groovebox-nav-status"
          >
            <span
              :class="['groovebox-nav-dot', songscribeRunning ? 'dot-online' : 'dot-offline']"
              aria-hidden="true"
            />
            <span class="usx-visually-hidden">{{ songscribeRunning ? 'Running' : 'Offline' }}</span>
          </span>
        </button>
      </nav>
      <button
        type="button"
        class="usx-btn usx-btn--sm usx-icon-button"
        :class="{ 'is-active': filePickerOpen }"
        @click="$emit('toggleFilePicker')"
        title="Toggle file picker"
        aria-label="Toggle file picker"
        :aria-pressed="filePickerOpen"
      >
        <UIcon name="folder_open" title="Toggle file picker" />
      </button>
      <label class="groovebox-theme">
        <span class="usx-visually-hidden">Colour scheme</span>
        <span class="usx-picker">
          <select
            :value="theme.mode"
            aria-label="Colour scheme"
            @change="onThemeChange"
          >
            <option value="light">Light</option>
            <option value="dark">Dark</option>
            <option value="system">System</option>
          </select>
          <span class="usx-picker__chevron-box" aria-hidden="true">
            <UIcon name="expand_more" />
          </span>
        </span>
      </label>
    </div>
  </header>
</template>

<script setup lang="ts">
import UIcon from '../atoms/UIcon.vue';
import { useThemeStore, type ThemeMode } from '../../stores/theme';

defineProps<{
  currentPage: string;
  songscribeRunning: boolean;
  filePickerOpen: boolean;
}>();

defineEmits<{
  navigate: [page: string];
  toggleFilePicker: [];
}>();

const theme = useThemeStore();

const navItems = [
  { id: 'composer', label: 'Compose' },
  { id: 'vault', label: 'Vault' },
  { id: 'library', label: 'Library' },
  { id: 'songscribe', label: 'Songscribe' },
  { id: 'overview', label: 'Status' },
];

function onThemeChange(event: Event) {
  const value = (event.target as HTMLSelectElement).value as ThemeMode;
  theme.setMode(value);
}
</script>
