<script setup lang="ts">
import { computed } from 'vue'
import { useECharts } from '@/composables/useECharts'
import type { HealthDistribution } from '@/types'

const props = defineProps<{ distribution: HealthDistribution }>()

const option = computed(() => {
  const d = props.distribution
  return {
    tooltip: { trigger: 'item' as const },
    legend: { bottom: 0, textStyle: { color: '#64748b' } },
    series: [
      {
        type: 'pie' as const,
        radius: ['45%', '70%'],
        center: ['50%', '45%'],
        avoidLabelOverlap: true,
        itemStyle: { borderRadius: 8, borderColor: '#fff', borderWidth: 2 },
        label: { show: true, formatter: '{b}\n{d}%', color: '#475569' },
        data: [
          { value: d.healthy, name: '健康', itemStyle: { color: '#0d9488' } },
          { value: d.minor_injury, name: '轻伤', itemStyle: { color: '#f59e0b' } },
          { value: d.serious_injury, name: '重伤', itemStyle: { color: '#ef4444' } },
          { value: d.sick, name: '患病', itemStyle: { color: '#8b5cf6' } },
          { value: d.unknown, name: '未知', itemStyle: { color: '#94a3b8' } },
        ],
      },
    ],
  }
})

const { el } = useECharts(option)
</script>

<template>
  <div ref="el" class="w-full h-72"></div>
</template>
