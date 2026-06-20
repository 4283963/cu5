<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { Sparkles, Loader2, Zap, History } from 'lucide-vue-next'
import RouteList from '@/components/optimization/RouteList.vue'
import RouteDetail from '@/components/optimization/RouteDetail.vue'
import OptimizeResult from '@/components/optimization/OptimizeResult.vue'
import RouteCompare from '@/components/optimization/RouteCompare.vue'
import { useRoutesStore } from '@/stores/routes'
import type { RescuePoint } from '@/types'

const store = useRoutesStore()
const selectedIds = ref<Set<number>>(new Set())

onMounted(() => {
  store.fetchRoutes()
})

function toggleSelect(point: RescuePoint) {
  if (selectedIds.value.has(point.id)) {
    selectedIds.value.delete(point.id)
  } else {
    selectedIds.value.add(point.id)
  }
  selectedIds.value = new Set(selectedIds.value)
}

async function runOptimize() {
  const selected = store.points.filter((p) => selectedIds.value.has(p.id))
  if (selected.length < 2) return
  await store.optimizeRoute({
    points: selected.map((p, idx) => ({
      point_id: p.id,
      name: p.name,
      latitude: p.latitude,
      longitude: p.longitude,
      sequence: idx,
    })),
    return_to_start: false,
    speed_kmh: 30,
  })
}

const canOptimize = computed(() => selectedIds.value.size >= 2)
</script>

<template>
  <div class="max-w-7xl mx-auto space-y-6">
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <!-- 左侧：救助点管理 -->
      <div class="space-y-6">
        <RouteDetail />
        <RouteList @select="toggleSelect" />
      </div>

      <!-- 右侧：优化操作与结果 -->
      <div class="lg:col-span-2 space-y-6">
        <!-- 操作区 -->
        <div class="card p-6">
          <div class="flex items-center justify-between flex-wrap gap-4">
            <div>
              <h3 class="font-serif text-lg text-ink-800 flex items-center gap-2">
                <Zap class="w-5 h-5 text-accent-500" /> 路线诊断优化
              </h3>
              <p class="text-sm text-ink-500 mt-1">
                已选择 <span class="font-bold text-primary-600">{{ selectedIds.size }}</span> 个救助点
              </p>
            </div>
            <button class="btn-primary" :disabled="!canOptimize || store.loading" @click="runOptimize">
              <component :is="store.loading ? Loader2 : Sparkles" class="w-4 h-4" :class="{ 'animate-spin': store.loading }" />
              <span>{{ store.loading ? '计算中…' : '开始优化' }}</span>
            </button>
          </div>
          <p v-if="!canOptimize" class="text-xs text-ink-400 mt-3">
            请至少选择 2 个救助点参与优化
          </p>
        </div>

        <!-- 空状态 -->
        <div v-if="!store.optimized && !store.loading" class="card p-12 text-center">
          <div class="text-5xl mb-3">🧭</div>
          <p class="text-ink-500 font-medium">选择救助点后点击「开始优化」</p>
          <p class="text-xs text-ink-400 mt-1">系统将基于 TSP 最近邻算法生成最优访问路径</p>
        </div>

        <!-- 加载中 -->
        <div v-if="store.loading" class="card p-12 text-center">
          <Loader2 class="w-10 h-10 text-primary-500 animate-spin mx-auto mb-3" />
          <p class="text-ink-500">正在计算最优路径与诊断指标…</p>
        </div>

        <!-- 优化结果 -->
        <template v-if="store.optimized && !store.loading">
          <OptimizeResult :result="store.optimized" />
          <RouteCompare :result="store.optimized" />
        </template>

        <!-- 历史优化记录 -->
        <div class="card p-6">
          <div class="flex items-center gap-2 mb-4">
            <History class="w-5 h-5 text-primary-600" />
            <h3 class="font-serif text-base text-ink-800">历史优化路线</h3>
          </div>
          <div v-if="store.routes.length === 0" class="py-6 text-center text-ink-400 text-sm">
            暂无保存的优化路线
          </div>
          <div v-else class="space-y-2">
            <div
              v-for="route in store.routes"
              :key="route.id"
              class="flex items-center gap-3 p-3 rounded-xl border border-ink-200 hover:bg-primary-50/40 transition-colors"
            >
              <div class="w-9 h-9 rounded-lg bg-primary-100 flex items-center justify-center text-primary-600 text-sm font-bold">
                {{ route.point_count }}
              </div>
              <div class="flex-1 min-w-0">
                <p class="text-sm font-medium text-ink-800 truncate">{{ route.route_name || '未命名路线' }}</p>
                <p class="text-xs text-ink-400">
                  {{ (route.total_distance / 1000).toFixed(2) }}km · {{ Math.round(route.total_duration / 60) }}min
                </p>
              </div>
              <span class="badge" :class="route.optimized ? 'bg-green-100 text-green-600' : 'bg-ink-100 text-ink-500'">
                {{ route.optimized ? '已优化' : '原始' }}
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
