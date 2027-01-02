<template>
  <aside
    class="groovebox-filepicker"
    aria-label="Vault files"
    data-usx-scroll-exception="navigation"
  >
    <div class="groovebox-filepicker-header">
      <span class="groovebox-filepicker-title">Vault</span>
      <button type="button" class="usx-btn usx-btn--sm usx-icon-button" @click="refresh" aria-label="Refresh Vault">
        <UIcon name="refresh" title="Refresh Vault" />
      </button>
      <button type="button" class="usx-btn usx-btn--sm usx-icon-button" @click="$emit('close')" aria-label="Close file picker">
        <UIcon name="close" title="Close file picker" />
      </button>
    </div>

    <div class="groovebox-filepicker-roots">
      <button
        v-for="root in vault.roots"
        :key="root.id"
        type="button"
        class="usx-btn usx-btn--sm groovebox-filepicker-root-btn"
        :aria-expanded="vault.currentRootId === root.id"
        @click="vault.currentRootId === root.id ? goUp() : vault.navigateTree(root.id)"
      >
        <UIcon :name="vault.currentRootId === root.id ? 'expand_more' : 'chevron_right'" />
        <span>{{ root.name }}</span>
      </button>
      <div v-if="vault.roots.length === 0 && !vault.loading" class="groovebox-filepicker-empty">
        No workspace roots configured
      </div>
    </div>

    <template v-if="vault.currentRootId">
      <div class="groovebox-filepicker-breadcrumb">
        <button type="button" class="usx-btn usx-btn--sm usx-icon-button" @click="goUp" title="Back to roots" aria-label="Back to roots">
          <UIcon name="arrow_back" title="Back to roots" />
        </button>
        <span class="groovebox-filepicker-breadcrumb-label">{{ currentRootName }}</span>
        <span class="groovebox-filepicker-breadcrumb-sep">/</span>
        <span class="groovebox-filepicker-breadcrumb-path" :title="vault.currentPath">{{ vault.currentPath || '.' }}</span>
      </div>

      <div class="groovebox-filepicker-tree">
        <button
          v-if="vault.currentPath"
          type="button"
          class="usx-btn usx-btn--sm groovebox-filepicker-tree-item"
          @click="navigateUp"
        >
          <UIcon name="arrow_upward" /> <span>..</span>
        </button>

        <button
          v-for="item in vault.items"
          :key="item.path"
          type="button"
          class="usx-btn usx-btn--sm groovebox-filepicker-tree-item"
          @click="item.is_dir ? vault.navigateTree(vault.currentRootId!, item.path) : selectFile(vault.currentRootId!, item.path)"
        >
          <UIcon :name="item.is_dir ? 'folder' : 'description'" />
          <span class="groovebox-filepicker-item-name" :title="item.name">{{ item.name }}</span>
          <span v-if="item.size !== undefined" class="groovebox-filepicker-tree-size">
            {{ formatSize(item.size) }}
          </span>
        </button>

        <div v-if="vault.loading" class="groovebox-filepicker-empty">Loading…</div>
        <div v-else-if="vault.items.length === 0" class="groovebox-filepicker-empty">
          Empty directory
        </div>
      </div>
    </template>
  </aside>
</template>

<script setup lang="ts">
import { computed, onMounted } from 'vue';
import { useVaultStore } from '../../stores/vault';
import UIcon from '../atoms/UIcon.vue';

const emit = defineEmits<{
  close: [];
  selectFile: [rootId: string, path: string, content: string];
}>();

const vault = useVaultStore();

onMounted(() => {
  vault.loadRoots();
});

const currentRootName = computed(() => {
  if (!vault.currentRootId) return '';
  const root = vault.roots.find(r => r.id === vault.currentRootId);
  return root?.name ?? vault.currentRootId;
});

async function refresh() {
  await vault.loadRoots();
  if (vault.currentRootId) await vault.navigateTree(vault.currentRootId, vault.currentPath);
}

async function selectFile(rootId: string, path: string) {
  try {
    const content = await vault.loadFile(rootId, path);
    emit('selectFile', rootId, path, content);
  } catch {
    // The vault store reports the failed read through SnackMachine.
  }
}

function goUp() {
  vault.currentRootId = null;
  vault.currentPath = '';
  vault.items = [];
}

function navigateUp() {
  if (!vault.currentRootId || !vault.currentPath) return;
  const parts = vault.currentPath.split('/');
  parts.pop();
  const parent = parts.join('/');
  vault.navigateTree(vault.currentRootId, parent);
}

function formatSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}
</script>
