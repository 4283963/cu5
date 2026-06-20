<script setup lang="ts">
import { onMounted } from 'vue'
import { Trash2, MapPin, Route as RouteIcon } from 'lucide-vue-next'
import { useRoutesStore } from '@/stores/routes'
import type { RescuePoint } from '@/types'

const store = useRoutesStore()

const emit = defineEmits<{ (e: 'select', point: RescuePoint): void }>()

onMounted(() => {
  store.fetchPoints()
})

function selectAll() {
  store.points.forEach((p) => emit('select', p))
}
</script>

<template>
  <div class="card p-5">
    <div class="flex items-center justify-between mb-4">
      <div class="flex items-center gap-2">
        <MapPin class="w-5 h-5 text-primary-600" />
        <h3 class="font-serif text-base text-ink-800">救助点列表</h3>
      </div>
      <button class="btn-ghost text-xs" @click="selectAll">
        <RouteIcon class="w-3.5 h-3.5" /> 全选参与优化
      </button>
    </div>

    <div v-if="store.points.length === 0" class="py-8 text-center text-ink-400 text-sm">
      暂无救助点数据
    </div>

    <div v-else class="space-y-2 max-h-[420px] overflow-y-auto pr-1">
      <div
        v-for="point in store.points"
        :key="point.id"
        class="flex items-center gap-3 p-3 rounded-xl border border-ink-200 hover:border-primary-400 hover:bg-primary-50/40 transition-all group cursor-pointer"
        @click="emit('select', point)"
      >
        <div class="w-9 h-9 rounded-lg bg-primary-100 flex items-center justify-center shrink-0">
          <MapPin class="w-4 h-4 text-primary-600" />
        </div>
        <div class="flex-1 min-w-0">
          <p class="text-sm font-medium text-ink-800 truncate">{{ point.name }}</p>
          <p class="text-xs text-ink-400 truncate">
            {{ point.latitude.toFixed(4) }}, {{ point.longitude.toFixed(4) }}
          </p>
        </div>
        <span v-if="point.is_hospital" class="badge bg-red-100 text-red-600">医院</span>
        <button
          class="opacity-0 group-hover:opacity-100 transition-opacity text-ink-400 hover:text-red-500"
          @click.stop="store.deletePoint(point.id)"
        >
          <Trash2 class="w-4 h-4" />
        </button>
      </div>
    </div>
  </div>
</template>
