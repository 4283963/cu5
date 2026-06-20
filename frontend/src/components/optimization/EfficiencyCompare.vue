<script setup lang="ts">
import { computed } from 'vue'
import { useECharts } from '@/composables/useECharts'
import type { RouteCompareResponse } from '@/types'

interface Props {
  data: RouteCompareResponse | null
  routeAName?: string
  routeBName?: string
}

const props = withDefaults(defineProps<Props>(), {
  routeAName: '路线 A',
  routeBName: '路线 B',
})

const option = computed(() => {
  if (!props.data || !props.data.metrics || props.data.metrics.length === 0) {
    return {
      title: {
        text: '请先选择两条路线进行对比',
        left: 'center',
        top: 'center',
        textStyle: { color: '#94a3b8', fontSize: 14, fontWeight: 'normal' as const },
      },
    }
  }
  const metrics = props.data.metrics
  const labels = metrics.map((m) => m.label)
  const valuesA = metrics.map((m) => m.value_a)
  const valuesB = metrics.map((m) => m.value_b)
  const nameA = props.routeAName || props.data.route_a.route_name || `路线 #${props.data.route_a.id}`
  const nameB = props.routeBName || props.data.route_b.route_name || `路线 #${props.data.route_b.id}`
  return {
    tooltip: {
      trigger: 'axis' as const,
      axisPointer: { type: 'shadow' as const },
      valueFormatter: (v: number | string) => String(v),
    },
    legend: { data: [nameA, nameB], top: 0, textStyle: { color: '#64748b' } },
    grid: { left: '3%', right: '4%', top: '14%', bottom: '3%', containLabel: true },
    xAxis: {
      type: 'category' as const,
      data: labels,
      axisLabel: { color: '#475569', interval: 0, rotate: 20, fontSize: 11 },
      axisLine: { lineStyle: { color: '#cbd5e1' } },
    },
    yAxis: {
      type: 'value' as const,
      axisLabel: { color: '#94a3b8' },
      splitLine: { lineStyle: { color: '#f1f5f9' } },
    },
    series: [
      {
        name: nameA,
        type: 'bar' as const,
        data: valuesA,
        barWidth: '30%',
        itemStyle: {
          color: { type: 'linear' as const, x: 0, y: 0, x2: 0, y2: 1, colorStops: [
            { offset: 0, color: '#14b8a6' },
            { offset: 1, color: '#0d9488' },
          ] },
          borderRadius: [6, 6, 0, 0],
        },
        emphasis: { itemStyle: { shadowBlur: 10, shadowColor: 'rgba(13,148,136,0.4)' } },
        label: {
          show: true,
          position: 'top' as const,
          color: '#0f766e',
          fontSize: 11,
          fontWeight: 'bold' as const,
        },
      },
      {
        name: nameB,
        type: 'bar' as const,
        data: valuesB,
        barWidth: '30%',
        itemStyle: {
          color: { type: 'linear' as const, x: 0, y: 0, x2: 0, y2: 1, colorStops: [
            { offset: 0, color: '#fbbf24' },
            { offset: 1, color: '#f59e0b' },
          ] },
          borderRadius: [6, 6, 0, 0],
        },
        emphasis: { itemStyle: { shadowBlur: 10, shadowColor: 'rgba(245,158,11,0.4)' } },
        label: {
          show: true,
          position: 'top' as const,
          color: '#b45309',
          fontSize: 11,
          fontWeight: 'bold' as const,
        },
      },
    ],
  }
})

const { el } = useECharts(option)
</script>

<template>
  <div class="card p-6">
    <div class="flex items-center gap-2 mb-4">
      <span class="text-base">📊</span>
      <h3 class="font-serif text-base text-ink-800">能效指标对比</h3>
      <div v-if="data" class="ml-auto flex items-center gap-3 text-xs">
        <span class="flex items-center gap-1.5">
          <span class="w-3 h-3 rounded-sm bg-primary-600"></span>
          <span class="text-ink-600">{{ routeAName || data.route_a.route_name || `路线 #${data.route_a.id}` }}</span>
          <span class="badge bg-primary-100 text-primary-700">评分 {{ data.route_a.efficiency_score }}</span>
        </span>
        <span class="flex items-center gap-1.5">
          <span class="w-3 h-3 rounded-sm bg-accent-500"></span>
          <span class="text-ink-600">{{ routeBName || data.route_b.route_name || `路线 #${data.route_b.id}` }}</span>
          <span class="badge bg-accent-100 text-accent-700">评分 {{ data.route_b.efficiency_score }}</span>
        </span>
      </div>
    </div>
    <div ref="el" class="w-full h-80"></div>
  </div>
</template>
