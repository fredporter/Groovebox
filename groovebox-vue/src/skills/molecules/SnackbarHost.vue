<template>
  <TransitionGroup name="snack" tag="div" class="groovebox-snackbar-host">
    <div
      v-for="item in snackbar.items"
      :key="item.id"
      :class="['groovebox-snack', `groovebox-snack--${item.type}`]"
    >
      <span class="groovebox-snack-message">{{ item.message }}</span>
      <button
        type="button"
        class="usx-btn usx-btn--sm usx-icon-button"
        aria-label="Dismiss notification"
        @click="snackbar.dismiss(item.id)"
      >
        <UIcon name="close" title="Dismiss notification" />
      </button>
    </div>
  </TransitionGroup>
</template>

<script setup lang="ts">
import { useSnackbarStore } from '../../stores/snackbar';
import UIcon from '../atoms/UIcon.vue';

const snackbar = useSnackbarStore();
</script>
