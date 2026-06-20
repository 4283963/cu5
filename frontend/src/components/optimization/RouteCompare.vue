<script setup lang="ts">
import { computed } from 'vue'
import { useECharts } from '@/composables/useECharts'
import type { OptimizedRoute } from '@/types'

const props = defineProps<{ result: OptimizedRoute }>()

const option = computed(() => {
  const ptsOpt = props.result.ordered_points ?? []
  const ptsOrig = (props.result.original_points && props.result.original_points.length > 0)
    ? props.result.original_points
    : ptsOpt
  const origData = ptsOrig.map((p) => [p.longitude, p.latitude])
  const optData = ptsOpt.map((p) => [p.longitude, p.latitude])
  const scatterData = ptsOpt.map((p) => [p.longitude, p.latitude])

  return {
    tooltip: {
      trigger: 'item' as const,
      formatter: (p: { seriesName?: string; value: (string | number)[] }) => {
        const name = p.seriesName ?? ''
        const lng = Number(p.value[0]).toFixed(4)
        const lat = Number(p.value[1]).toFixed(4)
        return `${name}<br/>经度: ${lng}<br/>纬度: ${lat}`
      },
    },
    legend: { data: ['救助点', '优化后路径', '原始路径'], top: 0, textStyle: { color: '#64748b' } },
    grid: { left: '3%', right: '4%', top: '12%', bottom: '3%', containLabel: true },
    xAxis: { type: 'value' as const, name: '经度', axisLabel: { color: '#94a3b8' }, splitLine: { lineStyle: { color: '#f1f5f9' } } },
    yAxis: { type: 'value' as const, name: '纬度', axisLabel: { color: '#94a3b8' }, splitLine: { lineStyle: { color: '#f1f5f9' } } },
    series: [
      {
        name: '救助点',
        type: 'scatter' as const,
        data: scatterData,
        symbolSize: 14,
        itemStyle: { color: '#0d9488' },
        label: {
          show: true,
          formatter: (p: { dataIndex?: number }) => `${(p.dataIndex ?? 0) + 1}`,
          color: '#fff',
          fontSize: 10,
          fontWeight: 'bold' as const,
        },
        z: 10,
      },
      {
        name: '原始路径',
        type: 'line' as const,
        data: origData,
        smooth: true,
        symbol: 'none',
        lineStyle: { color: '#f59e0b', width: 2.5, type: 'dashed' as const },
        z: 1,
      },
      {
        name: '优化后路径',
        type: 'line' as const,
        data: optData,
        smooth: true,
        symbol: 'none',
        lineStyle: { color: '#0d9488', width: 3, type: 'solid' as const },
        emphasis: { lineStyle: { width: 4 } },
        z: 2,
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
