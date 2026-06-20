<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { Sparkles, Loader2, Zap, History, GitCompare, X, Trash2 } from 'lucide-vue-next'
import RouteList from '@/components/optimization/RouteList.vue'
import RouteDetail from '@/components/optimization/RouteDetail.vue'
import OptimizeResult from '@/components/optimization/OptimizeResult.vue'
import RouteCompare from '@/components/optimization/RouteCompare.vue'
import EfficiencyCompare from '@/components/optimization/EfficiencyCompare.vue'
import { useRoutesStore } from '@/stores/routes'
import type { RescuePoint } from '@/types'

const store = useRoutesStore()
const selectedIds = ref<Set<number>>(new Set())
const compareRouteIds = ref<Set<number>>(new Set())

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

function toggleCompareRoute(id: number) {
  if (compareRouteIds.value.has(id)) {
    compareRouteIds.value.delete(id)
  } else {
    if (compareRouteIds.value.size >= 2) {
      compareRouteIds.value.delete(compareRouteIds.value.values().next().value)
    }
    compareRouteIds.value.add(id)
  }
  compareRouteIds.value = new Set(compareRouteIds.value)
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

async function runCompare() {
  const ids = Array.from(compareRouteIds.value)
  if (ids.length !== 2) return
  await store.compareRoutes(ids[0], ids[1])
}

const canOptimize = computed(() => selectedIds.value.size >= 2)
const canCompare = computed(() => compareRouteIds.value.size === 2)
const routeAName = computed(() => {
  const ids = Array.from(compareRouteIds.value)
  if (!store.compareResult || ids.length !== 2) return ''
  return store.routes.find((r) => r.id === ids[0])?.route_name || ''
})
const routeBName = computed(() => {
  const ids = Array.from(compareRouteIds.value)
  if (!store.compareResult || ids.length !== 2) return ''
  return store.routes.find((r) => r.id === ids[1])?.route_name || ''
})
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

        <!-- 空状态 / 加载中 -->
        <div v-if="!store.optimized && !store.loading && !store.compareResult" class="card p-12 text-center">
          <div class="text-5xl mb-3">🧭</div>
          <p class="text-ink-500 font-medium">选择救助点后点击「开始优化」</p>
          <p class="text-xs text-ink-400 mt-1">系统将基于 TSP 最近邻算法生成最优访问路径</p>
        </div>

        <div v-if="store.loading" class="card p-12 text-center">
          <Loader2 class="w-10 h-10 text-primary-500 animate-spin mx-auto mb-3" />
          <p class="text-ink-500">正在计算最优路径与诊断指标…</p>
        </div>

        <!-- 单条优化结果 -->
        <template v-if="store.optimized && !store.loading">
          <OptimizeResult :result="store.optimized" />
          <RouteCompare :result="store.optimized" />
        </template>

        <!-- 历史路线对比区 -->
        <div class="card p-6">
          <div class="flex items-center justify-between flex-wrap gap-3 mb-4">
            <div class="flex items-center gap-2">
              <History class="w-5 h-5 text-primary-600" />
              <h3 class="font-serif text-base text-ink-800">历史优化路线</h3>
              <span class="text-xs text-ink-400 ml-1">（勾选 2 条进行对比）</span>
            </div>
            <div class="flex items-center gap-2">
              <span v-if="compareRouteIds.size > 0" class="text-xs text-ink-500">
                已选 {{ compareRouteIds.size }} 条
              </span>
              <button
                class="btn-primary text-xs !py-2 !px-4"
                :disabled="!canCompare || store.compareLoading"
                @click="runCompare"
              >
                <component :is="store.compareLoading ? Loader2 : GitCompare" class="w-3.5 h-3.5" :class="{ 'animate-spin': store.compareLoading }" />
                <span>对比诊断</span>
              </button>
              <button
                v-if="compareRouteIds.size > 0"
                class="btn-ghost text-xs !py-2 !px-3"
                @click="compareRouteIds = new Set()"
              >
                <X class="w-3.5 h-3.5" /> 清除
              </button>
            </div>
          </div>

          <div v-if="store.routes.length === 0" class="py-6 text-center text-ink-400 text-sm">
            暂无保存的优化路线
          </div>

          <div v-else class="space-y-2 max-h-72 overflow-y-auto pr-1">
            <div
              v-for="route in store.routes"
              :key="route.id"
              class="flex items-center gap-3 p-3 rounded-xl border transition-colors cursor-pointer"
              :class="compareRouteIds.has(route.id) ? 'border-primary-500 bg-primary-50/60 ring-2 ring-primary-200' : 'border-ink-200 hover:bg-primary-50/40'"
              @click="toggleCompareRoute(route.id)"
            >
              <input
                type="checkbox"
                class="w-4 h-4 accent-primary-600 shrink-0"
                :checked="compareRouteIds.has(route.id)"
                @click.stop
                @change="toggleCompareRoute(route.id)"
              />
              <div class="w-9 h-9 rounded-lg bg-primary-100 flex items-center justify-center text-primary-600 text-sm font-bold">
                {{ route.point_count }}
              </div>
              <div class="flex-1 min-w-0">
                <p class="text-sm font-medium text-ink-800 truncate">{{ route.route_name || `路线 #${route.id}` }}</p>
                <p class="text-xs text-ink-400">
                  {{ (route.total_distance / 1000).toFixed(2) }}km · {{ Math.round(route.total_duration) }}min
                  <span class="mx-1 text-ink-300">|</span>
                  重复覆盖率 {{ (route.duplicate_coverage * 100).toFixed(1) }}%
                </p>
              </div>
              <span class="badge" :class="route.optimized ? 'bg-green-100 text-green-600' : 'bg-ink-100 text-ink-500'">
                {{ route.optimized ? '已优化' : '原始' }}
              </span>
              <button
                class="opacity-60 hover:opacity-100 text-ink-400 hover:text-red-500 transition-opacity"
                @click.stop="store.deleteRoute(route.id)"
              >
                <Trash2 class="w-4 h-4" />
              </button>
            </div>
          </div>
        </div>

        <!-- 对比结果：能效对比柱状图 -->
        <div v-if="store.compareLoading" class="card p-12 text-center">
          <Loader2 class="w-10 h-10 text-primary-500 animate-spin mx-auto mb-3" />
          <p class="text-ink-500">正在生成效益对比数据…</p>
        </div>
        <EfficiencyCompare
          v-else
          :data="store.compareResult"
          :route-a-name="routeAName"
          :route-b-name="routeBName"
        />
      </div>
    </div>
  </div>
</template>
