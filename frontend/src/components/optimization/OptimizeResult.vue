<script setup lang="ts">
import { computed } from 'vue'
import { CheckCircle2, AlertTriangle, Navigation, Clock, Gauge, Ruler } from 'lucide-vue-next'
import type { OptimizedRoute } from '@/types'

const props = defineProps<{ result: OptimizedRoute }>()

const distanceKm = computed(() => (props.result.total_distance / 1000).toFixed(2))
const durationMin = computed(() => Math.round(props.result.total_duration / 60))
const dupPercent = computed(() => (props.result.duplicate_coverage * 100).toFixed(1))
const detourPercent = computed(() => (props.result.detour_ratio * 100).toFixed(1))
const efficiencyScore = computed(() => {
  const dup = props.result.duplicate_coverage
  const detour = props.result.detour_ratio
  const score = Math.max(0, 100 - dup * 100 - detour * 50)
  return Math.round(score)
})

const stats = computed(() => [
  { label: '总距离', value: distanceKm.value, suffix: 'km', icon: Ruler, color: 'text-primary-600 bg-primary-100' },
  { label: '预计耗时', value: durationMin.value, suffix: 'min', icon: Clock, color: 'text-blue-600 bg-blue-100' },
  { label: '重复覆盖率', value: dupPercent.value, suffix: '%', icon: Gauge, color: 'text-accent-600 bg-accent-100' },
  { label: '绕行系数', value: detourPercent.value, suffix: '%', icon: Navigation, color: 'text-purple-600 bg-purple-100' },
])
</script>

<template>
  <div class="space-y-5">
    <!-- 效率评分 -->
    <div class="card p-6 bg-gradient-to-br from-primary-600 to-primary-800 text-white relative overflow-hidden">
      <div class="absolute -right-8 -bottom-8 text-9xl opacity-10">🎯</div>
      <div class="relative flex items-center gap-5">
        <div class="text-5xl font-bold font-serif">{{ efficiencyScore }}</div>
        <div>
          <p class="text-primary-100 text-sm">路线效率综合评分</p>
          <p class="text-xs text-primary-200 mt-1">
            {{ efficiencyScore >= 80 ? '优秀 · 路线高效' : efficiencyScore >= 60 ? '良好 · 存在优化空间' : '待优化 · 建议调整' }}
          </p>
        </div>
        <div class="ml-auto flex items-center gap-2 text-sm bg-white/15 px-3 py-1.5 rounded-full">
          <CheckCircle2 class="w-4 h-4" />
          <span>{{ result.point_count }} 个救助点</span>
        </div>
      </div>
    </div>

    <!-- 关键指标 -->
    <div class="grid grid-cols-2 lg:grid-cols-4 gap-4">
      <div v-for="s in stats" :key="s.label" class="card p-4 card-hover">
        <div class="flex items-center gap-2 mb-2">
          <div class="w-9 h-9 rounded-lg flex items-center justify-center" :class="s.color">
            <component :is="s.icon" class="w-4 h-4" />
          </div>
          <span class="text-xs text-ink-500">{{ s.label }}</span>
        </div>
        <p class="text-2xl font-bold text-ink-800 font-serif">
          {{ s.value }}<span class="text-sm font-normal text-ink-400 ml-1">{{ s.suffix }}</span>
        </p>
      </div>
    </div>

    <!-- 优化路径站点 -->
    <div class="card p-6">
      <h4 class="font-serif text-base text-ink-800 mb-4">优化后访问顺序</h4>
      <div class="flex flex-wrap items-center gap-2">
        <template v-for="(p, idx) in result.ordered_points" :key="idx">
          <div class="flex items-center gap-2 px-3 py-2 rounded-xl bg-primary-50 border border-primary-200 animate-fade-in-up" :style="{ animationDelay: idx * 0.08 + 's', opacity: 0 }">
            <span class="w-6 h-6 rounded-full bg-primary-600 text-white text-xs flex items-center justify-center font-bold">{{ idx + 1 }}</span>
            <span class="text-sm text-ink-700">{{ p.name }}</span>
          </div>
          <span v-if="idx < result.ordered_points.length - 1" class="text-ink-300">→</span>
        </template>
      </div>
    </div>

    <!-- 警告提示 -->
    <div v-if="result.warnings.length > 0" class="card p-5 border-l-4 border-accent-400 bg-accent-50/50">
      <div class="flex items-center gap-2 text-accent-700 mb-2">
        <AlertTriangle class="w-5 h-5" />
        <span class="font-medium">诊断提示</span>
      </div>
      <ul class="space-y-1.5 text-sm text-accent-700">
        <li v-for="(w, i) in result.warnings" :key="i" class="flex items-start gap-2">
          <span class="text-accent-400 mt-1">•</span>
          <span>{{ w }}</span>
        </li>
      </ul>
    </div>
  </div>
</template>
