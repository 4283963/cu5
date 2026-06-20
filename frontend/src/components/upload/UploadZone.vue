<script setup lang="ts">
import { ref } from 'vue'
import { UploadCloud, FileSpreadsheet, AlertCircle } from 'lucide-vue-next'
import ProgressBar from './ProgressBar.vue'
import { useUploadStore } from '@/stores/upload'

const store = useUploadStore()
const isDragging = ref(false)

function handleDrop(e: DragEvent) {
  isDragging.value = false
  const files = e.dataTransfer?.files
  if (files && files.length > 0) {
    submitFile(files[0])
  }
}

function handleSelect(e: Event) {
  const target = e.target as HTMLInputElement
  if (target.files && target.files.length > 0) {
    submitFile(target.files[0])
  }
}

async function submitFile(file: File) {
  try {
    await store.uploadFile(file)
  } catch {
    /* 错误已存入 store.errorMessage */
  }
}

function formatSize(bytes: number) {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / 1024 / 1024).toFixed(2) + ' MB'
}
</script>

<template>
  <div class="space-y-6">
    <div
      class="card p-10 border-2 border-dashed transition-all duration-300"
      :class="isDragging ? 'border-primary-500 bg-primary-50/50 scale-[1.01]' : 'border-ink-300'"
      @dragover.prevent="isDragging = true"
      @dragleave.prevent="isDragging = false"
      @drop.prevent="handleDrop"
    >
      <div class="flex flex-col items-center text-center">
        <div
          class="w-16 h-16 rounded-2xl bg-primary-100 flex items-center justify-center mb-4 transition-transform"
          :class="{ 'scale-110': isDragging }"
        >
          <UploadCloud class="w-8 h-8 text-primary-600" />
        </div>
        <h3 class="font-serif text-lg text-ink-800 mb-1">拖拽文件至此处或点击上传</h3>
        <p class="text-sm text-ink-500 mb-5">支持 CSV / Excel 格式的流浪猫救助数据，自动分片上传与解析</p>

        <label class="btn-primary cursor-pointer">
          <FileSpreadsheet class="w-4 h-4" />
          <span>选择文件</span>
          <input type="file" class="hidden" accept=".csv,.xlsx,.xls" @change="handleSelect" :disabled="store.uploading" />
        </label>
      </div>
    </div>

    <ProgressBar v-if="store.uploading || store.progress > 0" :progress="store.progress" :uploading="store.uploading" />

    <div v-if="store.errorMessage" class="card p-5 border-l-4 border-red-400 bg-red-50/50">
      <div class="flex items-center gap-2 text-red-600">
        <AlertCircle class="w-5 h-5" />
        <span class="font-medium">上传失败</span>
      </div>
      <p class="text-sm text-red-500 mt-2">{{ store.errorMessage }}</p>
    </div>
  </div>
</template>
