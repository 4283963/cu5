<script setup lang="ts">
import { computed } from 'vue'
import { CheckCircle2, Database, FileSearch } from 'lucide-vue-next'
import { useUploadStore } from '@/stores/upload'

const store = useUploadStore()

const sampleRows = computed(() => store.parseResult?.sample_data ?? [])
const columns = computed<string[]>(() => {
  if (sampleRows.value.length === 0) return []
  return Object.keys(sampleRows.value[0])
})

function formatCell(value: unknown) {
  if (value === null || value === undefined) return '-'
  if (typeof value === 'object') return JSON.stringify(value)
  return String(value)
}
</script>

<template>
  <div v-if="store.parseResult || store.importResult" class="space-y-5">
    <!-- 统计卡片 -->
    <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
      <div class="card p-5 card-hover">
        <div class="flex items-center gap-3">
          <div class="w-11 h-11 rounded-xl bg-primary-100 flex items-center justify-center">
            <FileSearch class="w-5 h-5 text-primary-600" />
          </div>
          <div>
            <p class="text-xs text-ink-500">解析记录总数</p>
            <p class="text-xl font-bold text-ink-800">{{ store.parseResult?.total_records ?? 0 }}</p>
          </div>
        </div>
      </div>
      <div class="card p-5 card-hover">
        <div class="flex items-center gap-3">
          <div class="w-11 h-11 rounded-xl bg-green-100 flex items-center justify-center">
            <CheckCircle2 class="w-5 h-5 text-green-600" />
          </div>
          <div>
            <p class="text-xs text-ink-500">成功解析</p>
            <p class="text-xl font-bold text-green-600">{{ store.parseResult?.success_count ?? 0 }}</p>
          </div>
        </div>
      </div>
      <div class="card p-5 card-hover">
        <div class="flex items-center gap-3">
          <div class="w-11 h-11 rounded-xl bg-accent-100 flex items-center justify-center">
            <Database class="w-5 h-5 text-accent-600" />
          </div>
          <div>
            <p class="text-xs text-ink-500">已入库</p>
            <p class="text-xl font-bold text-accent-600">{{ store.importResult?.imported_records ?? 0 }}</p>
          </div>
        </div>
      </div>
    </div>

    <!-- 数据预览表格 -->
    <div v-if="columns.length > 0" class="card p-5">
      <div class="flex items-center justify-between mb-4">
        <h4 class="font-serif text-base text-ink-800">解析数据预览（前 5 条）</h4>
        <span class="badge bg-primary-100 text-primary-700">{{ sampleRows.length }} 条样本</span>
      </div>
      <div class="overflow-x-auto rounded-xl border border-ink-200">
        <table class="w-full text-sm">
          <thead class="bg-ink-50">
            <tr>
              <th
                v-for="col in columns"
                :key="col"
                class="px-4 py-3 text-left font-medium text-ink-600 whitespace-nowrap"
              >
                {{ col }}
              </th>
            </tr>
          </thead>
          <tbody class="divide-y divide-ink-100">
            <tr v-for="(row, idx) in sampleRows" :key="idx" class="hover:bg-primary-50/40 transition-colors">
              <td v-for="col in columns" :key="col" class="px-4 py-3 text-ink-700 whitespace-nowrap">
                {{ formatCell(row[col]) }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>
