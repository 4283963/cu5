<script setup lang="ts">
import { computed } from 'vue'
import { useECharts } from '@/composables/useECharts'
import type { TrendData } from '@/types'

const props = defineProps<{
  rescueTrend: TrendData[]
  discoveryTrend: TrendData[]
}>()

const option = computed(() => ({
  tooltip: { trigger: 'axis' as const },
  legend: { data: ['救助数', '发现数'], top: 0, textStyle: { color: '#64748b' } },
  grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
  xAxis: {
    type: 'category' as const,
    boundaryGap: false,
    data: props.rescueTrend.map((t) => t.date),
    axisLine: { lineStyle: { color: '#cbd5e1' } },
    axisLabel: { color: '#94a3b8' },
  },
  yAxis: { type: 'value' as const, axisLabel: { color: '#94a3b8' }, splitLine: { lineStyle: { color: '#f1f5f9' } } },
  series: [
    {
      name: '救助数',
      type: 'line' as const,
      smooth: true,
      symbol: 'circle' as const,
      symbolSize: 6,
      data: props.rescueTrend.map((t) => t.count),
      itemStyle: { color: '#0d9488' },
      areaStyle: {
        color: { type: 'linear' as const, x: 0, y: 0, x2: 0, y2: 1, colorStops: [
          { offset: 0, color: 'rgba(13,148,136,0.25)' },
          { offset: 1, color: 'rgba(13,148,136,0)' },
        ] },
      },
    },
    {
      name: '发现数',
      type: 'line' as const,
      smooth: true,
      symbol: 'circle' as const,
      symbolSize: 6,
      data: props.discoveryTrend.map((t) => t.count),
      itemStyle: { color: '#f59e0b' },
      areaStyle: {
        color: { type: 'linear' as const, x: 0, y: 0, x2: 0, y2: 1, colorStops: [
          { offset: 0, color: 'rgba(245,158,11,0.2)' },
          { offset: 1, color: 'rgba(245,158,11,0)' },
        ] },
      },
    },
  ],
}))

const { el } = useECharts(option)
</script>

<template>
  <div ref="el" class="w-full h-72"></div>
</template>
