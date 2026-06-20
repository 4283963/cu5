<script setup lang="ts">
defineProps<{
  progress: number
  uploading: boolean
}>()
</script>

<template>
  <div class="card p-5">
    <div class="flex items-center justify-between mb-3">
      <span class="text-sm font-medium text-ink-700">
        {{ uploading ? '正在分片上传与解析…' : '上传完成' }}
      </span>
      <span class="text-sm font-bold text-primary-600">{{ progress }}%</span>
    </div>
    <div class="h-3 bg-ink-100 rounded-full overflow-hidden relative">
      <div
        class="h-full rounded-full transition-all duration-300 ease-out relative overflow-hidden"
        :class="progress >= 100 ? 'bg-primary-500' : 'bg-gradient-to-r from-primary-400 to-primary-600'"
        :style="{ width: progress + '%' }"
      >
        <div
          v-if="uploading"
          class="absolute inset-0 bg-gradient-to-r from-transparent via-white/40 to-transparent animate-shimmer"
          style="background-size: 200% 100%;"
        ></div>
      </div>
    </div>
  </div>
</template>
