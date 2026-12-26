<template>
  <span
    class="u-icon"
    :class="{ 'u-icon--spin': spin }"
    :title="title || undefined"
    role="img"
    :aria-label="title || name"
    aria-hidden="true"
  >
    <span class="material-symbols-outlined u-icon__glyph">{{ materialName }}</span>
  </span>
</template>

<script setup lang="ts">
/**
 * @component UIcon
 * @description Material Symbols icon. Size comes from --usx-icon-size tokens.
 */
import { computed } from 'vue';

const props = withDefaults(defineProps<{
  name: string;
  spin?: boolean;
  title?: string;
}>(), {
  spin: false,
  title: '',
});

const materialName = computed(() => props.name.replace(/-/g, '_'));
</script>

<style scoped>
.u-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  line-height: 1;
  vertical-align: middle;
  font-size: var(--usx-icon-size);
  inline-size: var(--usx-icon-size);
  block-size: var(--usx-icon-size);
}

.u-icon__glyph {
  font-family: "Material Symbols Outlined";
  font-feature-settings: "liga";
  letter-spacing: normal;
  text-transform: none;
  white-space: nowrap;
  font-size: 1em;
  line-height: 1;
  inline-size: 1em;
  block-size: 1em;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
}

.u-icon--spin {
  animation: u-icon-spin var(--usx-motion-duration-spin, 1s) linear infinite;
}

@keyframes u-icon-spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}
</style>
