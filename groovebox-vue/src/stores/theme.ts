/**
 * @module stores/theme
 * @description Light / Dark / System switcher for the hosted Groovebox surface.
 * Display rule: the light and dark switcher stays. This surface does not
 * invent local font or icon plus/minus controls.
 */
import { defineStore } from 'pinia';
import { ref } from 'vue';

export type ThemeMode = 'light' | 'dark' | 'system';

const STORAGE_KEY = 'groovebox-theme';

function readStoredTheme(): ThemeMode {
  try {
    const stored = localStorage.getItem(STORAGE_KEY);
    if (stored === 'light' || stored === 'dark' || stored === 'system') {
      return stored;
    }
  } catch {
    // Storage can be unavailable; System remains the default.
  }
  return 'system';
}

function applyTheme(mode: ThemeMode) {
  document.documentElement.setAttribute('data-theme', mode);
}

export const useThemeStore = defineStore('theme', () => {
  const mode = ref<ThemeMode>(readStoredTheme());

  function setMode(next: ThemeMode) {
    mode.value = next;
    applyTheme(next);
    try {
      localStorage.setItem(STORAGE_KEY, next);
    } catch {
      // Preference still applies for this session.
    }
  }

  function init() {
    applyTheme(mode.value);
  }

  return { mode, setMode, init };
});
