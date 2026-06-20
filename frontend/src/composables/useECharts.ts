import { onMounted, onBeforeUnmount, ref, watch, type Ref } from 'vue'
import * as echarts from 'echarts'
import type { EChartsOption } from 'echarts'

export function useECharts(optionRef: Ref<EChartsOption | Record<string, unknown>>) {
  const el = ref<HTMLDivElement | null>(null)
  let chart: echarts.ECharts | null = null

  function render() {
    if (!el.value) return
    if (!chart) {
      chart = echarts.init(el.value)
    }
    chart.setOption(optionRef.value as EChartsOption, true)
  }

  function resize() {
    chart?.resize()
  }

  onMounted(() => {
    render()
    window.addEventListener('resize', resize)
  })

  onBeforeUnmount(() => {
    window.removeEventListener('resize', resize)
    chart?.dispose()
    chart = null
  })

  watch(optionRef, render, { deep: true })

  return { el, resize }
}
