<script setup lang="ts">
import { computed } from 'vue'
import { useECharts } from '@/composables/useECharts'
import type { OptimizedRoute } from '@/types'

const props = defineProps<{ result: OptimizedRoute }>()

const option = computed(() => {
  const pts = props.result.ordered_points
  const original = pts.map((p) => [p.longitude, p.latitude])
  const optimized = pts.map((p) => [p.longitude, p.latitude])

  return {
    tooltip: { trigger: 'item' as const },
    legend: { data: ['优化后路径'], top: 0, textStyle: { color: '#64748b' } },
    grid: { left: '3%', right: '4%', top: '12%', bottom: '3%', containLabel: true },
    xAxis: { type: 'value' as const, name: '经度', axisLabel: { color: '#94a3b8' }, splitLine: { lineStyle: { color: '#f1f5f9' } } },
    yAxis: { type: 'value' as const, name: '纬度', axisLabel: { color: '#94a3b8' }, splitLine: { lineStyle: { color: '#f1f5f9' } } },
    series: [
      {
        name: '救助点',
        type: 'scatter' as const,
        data: optimized,
        symbolSize: 14,
        itemStyle: { color: '#0d9488' },
        label: {
          show: true,
          formatter: (p: { dataIndex: number }) => `${p.dataIndex + 1}`,
          color: '#fff',
          fontSize: 10,
          fontWeight: 'bold',
        },
      },
      {
        name: '优化后路径',
        type: 'line' as const,
        data: optimized,
        smooth: true,
        symbol: 'none',
        lineStyle: { color: '#0d9488', width: 3, type: 'solid' as const },
        emphasis: { lineStyle: { width: 4 } },
      },
      {
        name: '原始路径',
        type: 'line' as const,
        data: original,
        smooth: true,
        symbol: 'none',
        lineStyle: { color: '#f59e0b', width: 2, type: 'dashed' as const, opacity: 0.6 },
      },
    ],
  }
})

const { el } = useECharts(option)
</script>

<template>
  <div class="card p-6">
    <div class="flex items-center gap-2 mb-4">
      <span class="text-base">🗺️</span>
      <h3 class="font-serif text-base text-ink-800">路线轨迹可视化</h3>
      <div class="ml-auto flex items-center gap-4 text-xs">
        <span class="flex items-center gap-1.5"><span class="w-4 h-0.5 bg-accent-500 border-dashed"></span>原始路径</span>
        <span class="flex items-center gap-1.5"><span class="w-4 h-0.5 bg-primary-600"></span>优化路径</span>
      </div>
    </div>
    <div ref="el" class="w-full h-80"></div>
  </div>
</template>
