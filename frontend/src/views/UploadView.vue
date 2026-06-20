<script setup lang="ts">
import { onMounted } from 'vue'
import { Clock, HardDriveDownload, FileText } from 'lucide-vue-next'
import UploadZone from '@/components/upload/UploadZone.vue'
import DataPreview from '@/components/upload/DataPreview.vue'
import { useUploadStore } from '@/stores/upload'

const store = useUploadStore()

onMounted(() => {
  store.fetchFiles()
})

function formatSize(bytes: number | null) {
  if (!bytes) return '-'
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / 1024 / 1024).toFixed(2) + ' MB'
}

function statusBadge(status: string) {
  const map: Record<string, string> = {
    completed: 'bg-green-100 text-green-700',
    uploading: 'bg-accent-100 text-accent-700',
    pending: 'bg-ink-100 text-ink-600',
    error: 'bg-red-100 text-red-700',
  }
  return map[status] ?? 'bg-ink-100 text-ink-600'
}

function statusLabel(status: string) {
  const map: Record<string, string> = {
    completed: '已完成',
    uploading: '上传中',
    pending: '待处理',
    error: '失败',
  }
  return map[status] ?? status
}
</script>

<template>
  <div class="max-w-6xl mx-auto space-y-6">
    <div class="animate-fade-in-up">
      <UploadZone />
    </div>

    <div class="animate-fade-in-up" style="animation-delay: 0.1s; opacity: 0;">
      <DataPreview />
    </div>

    <!-- 历史文件列表 -->
    <div class="card p-6 animate-fade-in-up" style="animation-delay: 0.2s; opacity: 0;">
      <div class="flex items-center gap-2 mb-4">
        <HardDriveDownload class="w-5 h-5 text-primary-600" />
        <h3 class="font-serif text-lg text-ink-800">历史上传记录</h3>
      </div>

      <div v-if="store.fileList.length === 0" class="py-10 text-center text-ink-400 text-sm">
        暂无上传记录，快上传第一份数据吧 🐾
      </div>

      <div v-else class="overflow-x-auto rounded-xl border border-ink-200">
        <table class="w-full text-sm">
          <thead class="bg-ink-50">
            <tr>
              <th class="px-4 py-3 text-left font-medium text-ink-600"><div class="flex items-center gap-1.5"><FileText class="w-3.5 h-3.5" />文件名</div></th>
              <th class="px-4 py-3 text-left font-medium text-ink-600">大小</th>
              <th class="px-4 py-3 text-left font-medium text-ink-600">分片数</th>
              <th class="px-4 py-3 text-left font-medium text-ink-600"><div class="flex items-center gap-1.5"><Clock class="w-3.5 h-3.5" />上传时间</div></th>
              <th class="px-4 py-3 text-left font-medium text-ink-600">状态</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-ink-100">
            <tr v-for="file in store.fileList" :key="file.id" class="hover:bg-primary-50/40 transition-colors">
              <td class="px-4 py-3 text-ink-800 font-medium">{{ file.original_name }}</td>
              <td class="px-4 py-3 text-ink-600">{{ formatSize(file.file_size) }}</td>
              <td class="px-4 py-3 text-ink-600">{{ file.total_chunks }}</td>
              <td class="px-4 py-3 text-ink-500">{{ new Date(file.created_at).toLocaleString('zh-CN') }}</td>
              <td class="px-4 py-3">
                <span class="badge" :class="statusBadge(file.status)">{{ statusLabel(file.status) }}</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>
