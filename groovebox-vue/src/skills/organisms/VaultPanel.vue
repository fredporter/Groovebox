<template>
  <div class="groovebox-library-reader" :class="{ 'groovebox-library-reader--open': Boolean(vault.selectedFile) }">
    <div class="usx-page usx-page--6col">
      <div class="groovebox-card groovebox-card--hero usx-page__span-full">
        <p class="groovebox-eyebrow">Vault</p>
        <h2 class="groovebox-page-title">File Browser</h2>
        <p class="usx-prose">Browse configured workspace roots. Open a file to read it, then edit a markdown spec in the Composer.</p>
      </div>

      <div class="groovebox-card usx-page__span-full" v-if="!vault.currentRootId">
        <h3 class="groovebox-page-title mb-2">Workspace Roots</h3>
        <div v-if="vault.roots.length === 0 && !vault.loading" class="groovebox-lede">
          No workspace roots configured.
        </div>
        <button
          v-for="root in vault.roots"
          :key="root.id"
          type="button"
          class="usx-btn groovebox-list-btn mb-2"
          @click="vault.navigateTree(root.id)"
        >
          <UIcon name="folder" />
          <strong>{{ root.name }}</strong>
          <span class="groovebox-muted">{{ root.path }}</span>
        </button>
      </div>

      <div v-else class="groovebox-card usx-page__span-full">
        <div class="groovebox-row mb-2">
          <button type="button" class="usx-btn usx-btn--sm" @click="backToRoots">
            <UIcon name="arrow_back" /> Back
          </button>
          <span class="groovebox-page-title">{{ currentRootName }}/{{ vault.currentPath }}</span>
        </div>

        <button
          v-if="vault.currentPath"
          type="button"
          class="usx-btn usx-btn--sm groovebox-list-btn mb-2"
          @click="navigateUp"
        >
          <UIcon name="arrow_upward" /> ..
        </button>

        <button
          v-for="item in vault.items"
          :key="item.path"
          type="button"
          class="usx-btn groovebox-list-btn mb-1"
          @click="item.is_dir ? vault.navigateTree(vault.currentRootId!, item.path) : openFile(item.path)"
        >
          <UIcon :name="item.is_dir ? 'folder' : 'description'" />
          {{ item.name }}
          <span v-if="item.size !== undefined" class="groovebox-size">
            {{ formatSize(item.size) }}
          </span>
        </button>

        <div v-if="vault.loading" class="groovebox-lede mt-2">Loading...</div>
        <div v-else-if="vault.items.length === 0" class="groovebox-lede mt-2">Empty directory.</div>
      </div>
    </div>

    <div v-if="vault.selectedFile" class="usx-page usx-page--6col">
      <div class="groovebox-card usx-page__span-full">
        <div class="groovebox-row mb-2">
          <h3 class="groovebox-page-title">File: {{ vault.selectedFile.path }}</h3>
          <button type="button" class="usx-btn usx-btn--sm" @click="vault.clearSelection()">Close</button>
        </div>
        <div v-if="isMarkdown(vault.selectedFile.path)" class="usx-prose-frame">
          <article class="usx-prose">
            <pre class="groovebox-source">{{ vault.selectedFile.content }}</pre>
          </article>
        </div>
        <pre v-else class="groovebox-source">{{ vault.selectedFile.content }}</pre>
        <div class="drop-panel-actions" v-if="isMarkdown(vault.selectedFile.path)">
          <button type="button" class="usx-btn usx-btn--primary" @click="editSelected">
            Edit
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { useVaultStore } from '../../stores/vault';
import { useGrooveboxStore } from '../../stores/groovebox';
import UIcon from '../atoms/UIcon.vue';

const vault = useVaultStore();
const groovebox = useGrooveboxStore();
const router = useRouter();

onMounted(() => { vault.loadRoots(); });

const currentRootName = computed(() => {
  if (!vault.currentRootId) return '';
  return vault.roots.find(r => r.id === vault.currentRootId)?.name ?? vault.currentRootId;
});

function backToRoots() {
  vault.currentRootId = null; vault.currentPath = ''; vault.items = []; vault.clearSelection();
}

function navigateUp() {
  if (!vault.currentRootId || !vault.currentPath) return;
  const parts = vault.currentPath.split('/'); parts.pop();
  vault.navigateTree(vault.currentRootId, parts.join('/'));
}

async function openFile(path: string) {
  if (!vault.currentRootId) return;
  try { await vault.loadFile(vault.currentRootId, path); } catch { /* store handles snackbar */ }
}

function isMarkdown(path: string) {
  return /\.(md|txt|gmd)$/i.test(path);
}

function editSelected() {
  if (!vault.selectedFile) return;
  groovebox.setMarkdown(vault.selectedFile.content);
  groovebox.patternName = vault.selectedFile.path.replace(/\.[^.]+$/, '').split('/').pop() || '';
  router.push({ name: 'composer' });
}

function formatSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}
</script>
