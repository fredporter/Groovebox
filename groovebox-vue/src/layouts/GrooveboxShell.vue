<template>
  <div class="usx-surface groovebox-surface">
    <GrooveboxNav
      :current-page="groovebox.currentPage"
      :songscribe-running="groovebox.songscribeRunning"
      :file-picker-open="groovebox.filePickerOpen"
      @navigate="handleNavigate"
      @toggle-file-picker="groovebox.toggleFilePicker()"
    />

    <div class="groovebox-body">
      <FilePickerSidebar
        v-if="groovebox.filePickerOpen"
        @close="groovebox.toggleFilePicker()"
        @select-file="handleSelectFile"
      />

      <main class="surface__content groovebox-pages">
        <OverviewPanel
          v-if="groovebox.currentPage === 'overview'"
          @navigate="handleNavigate"
        />

        <template v-if="groovebox.currentPage === 'composer'">
          <ComposerPanel />
          <ExportPanel />
        </template>

        <VaultPanel v-if="groovebox.currentPage === 'vault'" />

        <LibraryPanel
          v-if="groovebox.currentPage === 'library'"
          @edit-pattern="handleEditPattern"
        />

        <SongscribePanel v-if="groovebox.currentPage === 'songscribe'" />
      </main>
    </div>

    <PlaybackBar v-if="playback.preview" />

    <!-- SnackMachine Host -->
    <SnackbarHost />
  </div>
</template>

<script setup lang="ts">
/**
 * @component GrooveboxShell
 * @description Hosted Groovebox surface: tabs, collapsible vault rail,
 * catalogue → document → edit, playback, snackbar.
 */
import { onMounted, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import GrooveboxNav from '../skills/molecules/GrooveboxNav.vue';
import FilePickerSidebar from '../skills/molecules/FilePickerSidebar.vue';
import ComposerPanel from '../skills/organisms/ComposerPanel.vue';
import VaultPanel from '../skills/organisms/VaultPanel.vue';
import LibraryPanel from '../skills/organisms/LibraryPanel.vue';
import SongscribePanel from '../skills/organisms/SongscribePanel.vue';
import OverviewPanel from '../skills/organisms/OverviewPanel.vue';
import ExportPanel from '../skills/molecules/ExportPanel.vue';
import PlaybackBar from '../skills/molecules/PlaybackBar.vue';
import SnackbarHost from '../skills/molecules/SnackbarHost.vue';
import { useGrooveboxStore } from '../stores/groovebox';
import { usePlaybackStore } from '../stores/playback';
import { useVaultStore } from '../stores/vault';
import type { GrooveboxPage } from '../stores/groovebox';

const groovebox = useGrooveboxStore();
const playback = usePlaybackStore();
const vault = useVaultStore();
const route = useRoute();
const router = useRouter();

onMounted(() => {
  groovebox.loadBootstrap();
  groovebox.loadLibrary();
});

watch(
  () => route.name,
  (name) => {
    if (typeof name === 'string') {
      groovebox.navigate(name as GrooveboxPage);
    }
  },
  { immediate: true },
);

function handleNavigate(page: string) {
  router.push({ name: page });
}

function handleSelectFile(rootId: string, path: string, content: string) {
  vault.selectedFile = { rootId, path, content };
  router.push({ name: 'vault' });
}

async function handleEditPattern(id: string) {
  await groovebox.loadPattern(id);
  router.push({ name: 'composer' });
}
</script>
