<script setup lang="ts">
import { computed } from 'vue'
import { useECharts } from '@/composables/useECharts'
import type { LocationStats } from '@/types'

const props = defineProps<{ locations: LocationStats[] }>()

const option = computed(() => {
  const data = props.locations
    .filter((l) => l.longitude !== null && l.latitude !== null)
    .map((l) => [l.longitude as number, l.latitude as number, l.count])
  const lngs = data.map((d) => d[0])
  const lats = data.map((d) => d[1])
  return {
    tooltip: {
      formatter: (p: { value: number[] }) =>
        `坐标: ${p.value[0].toFixed(4)}, ${p.value[1].toFixed(4)}<br/>数量: ${p.value[2]}`,
    },
    grid: { left: '3%', right: '4%', top: '8%', bottom: '3%', containLabel: true },
    xAxis: {
      type: 'value' as const,
      name: '经度',
      min: lngs.length ? Math.min(...lngs) - 0.02 : undefined,
      max: lngs.length ? Math.max(...lngs) + 0.02 : undefined,
      axisLabel: { color: '#94a3b8' },
      splitLine: { lineStyle: { color: '#f1f5f9' } },
    },
    yAxis: {
      type: 'value' as const,
      name: '纬度',
      min: lats.length ? Math.min(...lats) - 0.02 : undefined,
      max: lats.length ? Math.max(...lats) + 0.02 : undefined,
      axisLabel: { color: '#94a3b8' },
      splitLine: { lineStyle: { color: '#f1f5f9' } },
    },
    series: [
      {
        type: 'scatter' as const,
        data,
        symbolSize: (val: number[]) => Math.max(12, Math.min(50, val[2] * 2)),
        itemStyle: {
          color: '#0d9488',
          opacity: 0.7,
          shadowBlur: 12,
          shadowColor: 'rgba(13,148,136,0.5)',
        },
        emphasis: { itemStyle: { color: '#f59e0b', shadowBlur: 18 } },
      },
    ],
  }
})

const { el } = useECharts(option)
</script>

<template>
  <div ref="el" class="w-full h-72"></div>
</template>
