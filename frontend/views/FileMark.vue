<script setup lang="ts">
import { computed } from 'vue'
const props = defineProps<{ name: string }>()
const ext = computed(() => props.name.split('.').pop()?.slice(0, 4).toUpperCase() || 'FILE')
</script>

<template>
  <span class="file-mark" :data-ext="ext">{{ ext }}</span>
</template>

<style scoped>
.file-mark {
  display: grid; place-items: center; width: 42px; height: 44px; flex: none;
  border-radius: 7px; clip-path: polygon(0 0, 74% 0, 100% 24%, 100% 100%, 0 100%);
  color: #286953; background: #e3f2e9; font: 700 11px/1 system-ui;
}
[data-ext="PDF"] { color: #ac4939; background: #fcebe7; }
[data-ext="DOCX"] { color: #2d6399; background: #e6f0fb; }
[data-ext="PPTX"] { color: #a65926; background: #fff0db; }
[data-ext="TXT"] { color: #52616d; background: #eaedf0; }
</style>
