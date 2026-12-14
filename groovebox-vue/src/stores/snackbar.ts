/**
 * @module stores/snackbar
 * @description Global snackbar notification queue — uCore-aligned pattern.
 * Adapted from uCore frontend-vue/src/stores/snackbar.ts.
 */
import { defineStore } from 'pinia';
import { ref } from 'vue';
import type { SnackbarEnvelope, SnackbarItem } from '../types';

/** Spool level -> snackbar type (mirrors app.event_envelope.level_to_type). */
const LEVEL_TO_TYPE: Record<SnackbarEnvelope['level'], SnackbarItem['type']> = {
  debug: 'info',
  info: 'info',
  warn: 'warning',
  error: 'error',
};

export const useSnackbarStore = defineStore('snackbar', () => {
  const items = ref<SnackbarItem[]>([]);
  const maxItems = 5;

  function show(message: string, type: SnackbarItem['type'] = 'info', duration = 4000, source = 'ui') {
    const item: SnackbarItem = {
      id: crypto.randomUUID(),
      message,
      type,
      duration,
      timestamp: Date.now(),
      source,
      status: 'pending',
    };
    items.value.push(item);
    if (items.value.length > maxItems) {
      items.value.shift();
    }

    if (duration > 0) {
      setTimeout(() => dismiss(item.id), duration);
    }
    return item;
  }

  /**
   * Render a server snackbar envelope: keeps the server id/source, maps the
   * spool ``level`` back to a frontend ``type`` when no valid type is present,
   * converts the ISO timestamp to epoch-ms, and marks status ``delivered``.
   * If the same envelope id is already visible, it is not shown twice.
   */
  function showEnvelope(envelope: SnackbarEnvelope, duration = 4000): SnackbarItem {
    const mapped = Date.parse(envelope.timestamp);
    const item: SnackbarItem = {
      id: envelope.id,
      message: envelope.message,
      type: envelope.type ?? LEVEL_TO_TYPE[envelope.level] ?? 'info',
      duration,
      timestamp: Number.isNaN(mapped) ? Date.now() : mapped,
      source: envelope.source,
      status: 'delivered',
    };
    const existing = items.value.findIndex(i => i.id === item.id);
    if (existing >= 0) {
      items.value[existing] = item;
    } else {
      items.value.push(item);
      if (items.value.length > maxItems) {
        items.value.shift();
      }
    }
    if (duration > 0) {
      setTimeout(() => dismiss(item.id), duration);
    }
    return item;
  }

  /**
   * Show exactly one snackbar for an operation: the server envelope when one
   * is present, otherwise a local fallback message. Returns true when the
   * envelope was shown.
   */
  function showFromPayload<T>(
    payload: T,
    fallback: { message: string; type?: SnackbarItem['type']; source?: string },
  ): boolean {
    const envelope = snackbarEnvelopeFrom(payload);
    if (envelope) {
      showEnvelope(envelope);
      return true;
    }
    show(fallback.message, fallback.type ?? 'info', 4000, fallback.source ?? 'ui');
    return false;
  }

  function snackbarEnvelopeFrom<T>(payload: T): SnackbarEnvelope | undefined {
    if (payload !== null && typeof payload === 'object' && 'snackbar' in payload) {
      const envelope = (payload as { snackbar?: SnackbarEnvelope }).snackbar;
      if (envelope && typeof envelope === 'object' && 'id' in envelope && 'message' in envelope) {
        return envelope;
      }
    }
    return undefined;
  }

  function dismiss(id: string) {
    items.value = items.value.filter(i => i.id !== id);
  }

  function clear() {
    items.value = [];
  }

  return { items, maxItems, show, showEnvelope, showFromPayload, snackbarEnvelopeFrom, dismiss, clear };
});