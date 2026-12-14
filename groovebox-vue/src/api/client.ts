/**
 * @module api/client
 * @description Typed HTTP fetch wrapper for Groovebox FastAPI backend.
 * Mirrors uCore frontend-vue/src/api/client.ts pattern.
 */
import type { SnackbarEnvelope } from '../types';

const API_BASE = '/api';

export interface ApiError {
  status: number;
  detail: string;
}

export class ApiClientError extends Error {
  status: number;
  detail: string;
  snackbar?: SnackbarEnvelope;

  constructor(status: number, detail: string, snackbar?: SnackbarEnvelope) {
    super(`API ${status}: ${detail}`);
    this.name = 'ApiClientError';
    this.status = status;
    this.detail = detail;
    this.snackbar = snackbar;
  }
}

/** Extract the additive ``snackbar`` envelope from a response payload, if any. */
export function snackbarFrom<T>(payload: T): SnackbarEnvelope | undefined {
  if (payload !== null && typeof payload === 'object' && 'snackbar' in payload) {
    const envelope = (payload as { snackbar?: SnackbarEnvelope }).snackbar;
    if (envelope && typeof envelope === 'object' && 'id' in envelope && 'message' in envelope) {
      return envelope;
    }
  }
  return undefined;
}

async function request<T>(method: string, path: string, body?: unknown): Promise<T> {
  const url = `${API_BASE}${path}`;
  const headers: Record<string, string> = {};

  if (body !== undefined) {
    headers['Content-Type'] = 'application/json';
  }

  const res = await fetch(url, {
    method,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  if (!res.ok) {
    let detail = `HTTP ${res.status}`;
    let snackbar: SnackbarEnvelope | undefined;
    try {
      const err = await res.json();
      detail = (err as { detail?: string }).detail || detail;
      snackbar = snackbarFrom(err);
    } catch {
      // use default detail
    }
    throw new ApiClientError(res.status, detail, snackbar);
  }

  return res.json() as Promise<T>;
}

export const api = {
  get<T>(path: string): Promise<T> {
    return request<T>('GET', path);
  },

  post<T>(path: string, body?: unknown): Promise<T> {
    return request<T>('POST', path, body);
  },

  put<T>(path: string, body?: unknown): Promise<T> {
    return request<T>('PUT', path, body);
  },

  delete<T>(path: string): Promise<T> {
    return request<T>('DELETE', path);
  },
};