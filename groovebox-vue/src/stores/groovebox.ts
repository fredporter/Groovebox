/**
 * @module stores/groovebox
 * @description Core Groovebox state — pattern, compilation, playback, navigation.
 */
import { defineStore } from 'pinia';
import { ref, computed } from 'vue';
import * as api from '../api/groovebox';
import type {
  BootstrapStatus,
  CompiledPattern,
  PlaybackPreview,
  LibraryEntry,
  PatternDetailPayload,
  PatternLibraryPayload,
} from '../types';
import { useSnackbarStore } from './snackbar';

export type GrooveboxPage = 'composer' | 'vault' | 'library' | 'overview' | 'songscribe';

export const useGrooveboxStore = defineStore('groovebox', () => {
  // Navigation
  const currentPage = ref<GrooveboxPage>('composer');
  const filePickerOpen = ref(false);

  // Bootstrap
  const bootstrapStatus = ref<BootstrapStatus | null>(null);
  const loading = ref(false);

  // Markdown editor
  const markdown = ref('');
  const patternName = ref('');

  // Compilation result
  const compiled = ref<CompiledPattern | null>(null);
  const playback = ref<PlaybackPreview | null>(null);

  // Library
  const library = ref<LibraryEntry[]>([]);

  // Computed
  const songscribeRunning = computed(() => bootstrapStatus.value?.songscribe_running ?? false);
  const songscribeCloned = computed(() => bootstrapStatus.value?.songscribe_cloned ?? false);
  const songscribeUrl = computed(() => bootstrapStatus.value?.songscribe_url ?? '');

  // Actions
  function normalizeCompiled(raw: CompiledPattern | Record<string, unknown> | null | undefined): CompiledPattern | null {
    if (!raw || typeof raw !== 'object') return null;
    const source = raw as CompiledPattern & { tracks?: Array<Record<string, unknown>> };
    const tracks = Array.isArray(source.tracks) ? source.tracks : [];
    return {
      pattern_id: String(source.pattern_id ?? ''),
      title: String(source.title ?? source.pattern_id ?? 'Pattern'),
      tempo: Number(source.tempo ?? 120),
      bars: Number(source.bars ?? 0),
      tracks: tracks.map((track) => {
        const notes = Array.isArray(track.notes)
          ? track.notes
          : Array.isArray(track.steps)
            ? (track.steps as number[]).flatMap((step, index) => (
              step
                ? [{ time: index, pitch: 60, velocity: 96, duration: 1 }]
                : []
            ))
            : [];
        return {
          id: String(track.id ?? track.track_id ?? track.name ?? 'track'),
          name: String(track.name ?? track.track_id ?? 'track'),
          instrument: String(track.instrument ?? ''),
          notes: notes as CompiledPattern['tracks'][number]['notes'],
        };
      }),
    };
  }

  function normalizePlayback(raw: PlaybackPreview | Record<string, unknown> | null | undefined): PlaybackPreview | null {
    if (!raw || typeof raw !== 'object') return null;
    const source = raw as PlaybackPreview & { transport?: { state?: string } };
    return {
      pattern_id: String(source.pattern_id ?? ''),
      title: String(source.title ?? 'Pattern'),
      tempo: Number(source.tempo ?? 120),
      total_duration_seconds: Number(source.total_duration_seconds ?? 0),
      total_ticks: Number(source.total_ticks ?? 16),
      tracks: Array.isArray(source.tracks) ? source.tracks : [],
      waveform: source.waveform,
    };
  }

  async function loadBootstrap() {
    loading.value = true;
    try {
      const [payload, health] = await Promise.all([
        api.fetchBootstrapStatus(),
        api.fetchHealth().catch(() => null),
      ]);
      bootstrapStatus.value = {
        songscribe_running: Boolean(payload.songscribe_running ?? payload.songscribe?.running),
        songscribe_cloned: Boolean(payload.songscribe_cloned ?? payload.songscribe?.cloned),
        songscribe_url: String(payload.songscribe_url ?? payload.songscribe?.browser_url ?? ''),
        songscribe_docker_available: Boolean(payload.songscribe_docker_available ?? payload.docker?.cli_on_path),
        groovebox_version: String(payload.groovebox_version ?? health?.version ?? ''),
      };
    } catch {
      // snackbar handled by caller
    } finally {
      loading.value = false;
    }
  }

  function asLibraryEntries(payload: LibraryEntry[] | PatternLibraryPayload | undefined): LibraryEntry[] {
    const patterns = Array.isArray(payload)
      ? payload
      : (payload?.patterns ?? []);
    return patterns.map((pattern) => {
      const record = pattern as LibraryEntry & {
        pattern_id?: string;
        title?: string;
      };
      return {
        id: record.id || record.pattern_id || record.name,
        name: record.name || record.title || record.pattern_id || 'Untitled',
        title: record.title || record.name || record.pattern_id || 'Untitled',
        tempo: record.tempo ?? 0,
        bars: record.bars ?? 1,
        track_count: record.track_count ?? 0,
        description: record.description,
      };
    });
  }

  function stepsToSpec(steps: unknown): string {
    if (!Array.isArray(steps)) return '';
    return steps.map((step) => (step ? 'x' : '.')).join('');
  }

  function patternDocumentText(detail: PatternDetailPayload): string {
    if (detail.markdown) return detail.markdown;
    const document = detail.document ?? {};
    if (typeof document.markdown === 'string') return document.markdown;
    const title = String(document.title || document.name || detail.summary?.name || detail.pattern_id || 'Pattern');
    const tempo = document.tempo ?? detail.summary?.tempo ?? 120;
    const tracks = Array.isArray(document.tracks) ? document.tracks : [];
    const lines = [
      '---',
      `tempo: ${tempo}`,
      '---',
      '',
      `# ${title}`,
      '',
    ];
    for (const track of tracks) {
      if (!track || typeof track !== 'object') continue;
      const row = track as { name?: string; track_id?: string; steps?: unknown };
      const name = row.name || row.track_id || 'track';
      lines.push(`- ${name}: ${stepsToSpec(row.steps)}`);
    }
    return lines.join('\n');
  }

  async function loadLibrary() {
    try {
      const data = await api.fetchPatterns();
      library.value = asLibraryEntries(data.library);
    } catch {
      // silent fail for library
    }
  }

  async function parseAndCompile(md: string) {
    const snackbar = useSnackbarStore();
    try {
      const result = await api.compileSpec(md);
      compiled.value = normalizeCompiled(result);
      const preview = await api.previewPlayback(md);
      playback.value = normalizePlayback(preview);
      snackbar.show('Pattern compiled', 'success');
      return result;
    } catch (e: unknown) {
      const msg = e instanceof Error ? e.message : 'Compilation failed';
      snackbar.show(msg, 'error');
      throw e;
    }
  }

  async function savePattern(name: string, md: string) {
    const snackbar = useSnackbarStore();
    try {
      const result = await api.savePattern(name, md);
      compiled.value = normalizeCompiled(result.compiled);
      playback.value = normalizePlayback(result.playback);
      snackbar.showFromPayload(result, {
        message: `Saved: "${name}"`,
        type: 'success',
        source: 'skill:groovebox_pattern_save',
      });
      return result;
    } catch (e: unknown) {
      const msg = e instanceof Error ? e.message : 'Save failed';
      snackbar.show(msg, 'error');
      throw e;
    }
  }

  async function loadPattern(id: string) {
    const snackbar = useSnackbarStore();
    try {
      const result = await api.fetchPattern(id);
      const name = result.name || result.summary?.name || result.pattern_id || id;
      markdown.value = patternDocumentText(result);
      patternName.value = name;
      compiled.value = normalizeCompiled(result.compiled);
      playback.value = normalizePlayback(result.playback);
      snackbar.showFromPayload(result, {
        message: `Loaded: "${name}"`,
        type: 'success',
        source: 'skill:groovebox_pattern_get',
      });
      return result;
    } catch (e: unknown) {
      const msg = e instanceof Error ? e.message : 'Load failed';
      snackbar.show(msg, 'error');
      throw e;
    }
  }

  function navigate(page: GrooveboxPage) {
    currentPage.value = page;
  }

  function toggleFilePicker() {
    filePickerOpen.value = !filePickerOpen.value;
  }

  function setMarkdown(md: string) {
    markdown.value = md;
  }

  return {
    currentPage,
    filePickerOpen,
    bootstrapStatus,
    loading,
    markdown,
    patternName,
    compiled,
    playback,
    library,
    songscribeRunning,
    songscribeCloned,
    songscribeUrl,
    loadBootstrap,
    loadLibrary,
    parseAndCompile,
    savePattern,
    loadPattern,
    navigate,
    toggleFilePicker,
    setMarkdown,
    patternDocumentText,
  };
});