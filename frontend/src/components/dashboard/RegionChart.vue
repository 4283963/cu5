<script setup lang="ts">
import { computed } from 'vue'
import { useECharts } from '@/composables/useECharts'
import type { LocationStats } from '@/types'

const props = defineProps<{ locations: LocationStats[] }>()

const option = computed(() => ({
  tooltip: { trigger: 'axis' as const, axisPointer: { type: 'shadow' as const } },
  grid: { left: '3%', right: '4%', bottom: '10%', containLabel: true },
  xAxis: {
    type: 'category' as const,
    data: props.locations.map((l) => l.location),
    axisLabel: { color: '#94a3b8', rotate: 30 },
    axisLine: { lineStyle: { color: '#cbd5e1' } },
  },
  yAxis: { type: 'value' as const, axisLabel: { color: '#94a3b8' }, splitLine: { lineStyle: { color: '#f1f5f9' } } },
  series: [
    {
      type: 'bar' as const,
      data: props.locations.map((l) => ({
        value: l.count,
        itemStyle: { color: { type: 'linear' as const, x: 0, y: 0, x2: 0, y2: 1, colorStops: [
          { offset: 0, color: '#14b8a6' },
          { offset: 1, color: '#0d9488' },
        ] } },
      })),
      barWidth: '45%',
      itemStyle: { borderRadius: [6, 6, 0, 0] },
    },
  ],
}))

const { el } = useECharts(option)
</script>

<template>
  <div ref="el" class="w-full h-72"></div>
</template>
