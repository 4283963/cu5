<script setup lang="ts">
import { ref, computed } from 'vue'
import { Sparkles, Loader2, TrendingDown, TrendingUp } from 'lucide-vue-next'
import { useECharts } from '@/composables/useECharts'
import { useDashboardStore } from '@/stores/dashboard'

const store = useDashboardStore()

const sterilizationPct = ref(50)
const foodAmountKg = ref(500)

const sterilizationRate = computed(() => +(sterilizationPct.value / 100).toFixed(4))

const pred = computed(() => store.prediction)
const p = computed(() => pred.value?.prediction)
const coef = computed(() => pred.value?.historical_coefficients)

const gaugeMax = computed(() => {
  const base = p.value?.current_stray_base ?? 0
  const predicted = p.value?.predicted_count ?? 0
  return Math.max(Math.ceil(base * 2), Math.ceil(predicted * 1.4), 20)
})

const gaugeOption = computed(() => {
  const val = p.value?.predicted_count ?? 0
  const base = p.value?.current_stray_base ?? 0
  const max = gaugeMax.value
  let splitColor = '#f59e0b'
  if (base > 0) {
    const ratio = val / base
    if (ratio < 0.9) splitColor = '#10b981'
    else if (ratio < 1.1) splitColor = '#f59e0b'
    else splitColor = '#ef4444'
  }
  return {
    series: [
      {
        type: 'gauge' as const,
        min: 0,
        max,
        splitNumber: 5,
        progress: {
          show: true,
          width: 16,
          roundCap: true,
          itemStyle: { color: splitColor },
        },
        axisLine: {
          lineStyle: {
            width: 16,
            color: [
              [0.4, '#10b981'],
              [0.7, '#f59e0b'],
              [1, '#ef4444'],
            ],
          },
        },
        pointer: { width: 5, length: '65%', itemStyle: { color: '#0d9488' } },
        axisTick: { distance: -22, length: 6, lineStyle: { color: '#cbd5e1' } },
        splitLine: { distance: -26, length: 12, lineStyle: { color: '#94a3b8' } },
        axisLabel: { distance: -34, color: '#94a3b8', fontSize: 10 },
        detail: {
          valueAnimation: true,
          formatter: '{value} 只',
          color: '#0f766e',
          fontSize: 26,
          fontWeight: 'bold' as const,
          offsetCenter: [0, '38%'],
        },
        title: { offsetCenter: [0, '70%'], color: '#64748b', fontSize: 12 },
        data: [{ value: val, name: '预期流浪猫数量' }],
      },
    ],
  }
})

const { el } = useECharts(gaugeOption)

async function submit() {
  await store.runPrediction(sterilizationRate.value, foodAmountKg.value)
}

const growthUp = computed(() => (p.value?.growth_rate ?? 0) > 0)
</script>

<template>
  <div class="card p-6">
    <div class="flex items-center gap-2 mb-4">
      <Sparkles class="w-5 h-5 text-primary-600" />
      <h3 class="font-serif text-base text-ink-800">未来繁衍趋势预测</h3>
      <span class="text-xs text-ink-400 ml-1">基于历史系数在线推演</span>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- 左侧：输入 + 历史系数 -->
      <div class="space-y-4">
        <div>
          <label class="flex items-center justify-between text-sm text-ink-700 mb-2">
            <span>预计绝育比例</span>
            <span class="font-bold text-primary-600">{{ sterilizationPct }}%</span>
          </label>
          <input
            v-model.number="sterilizationPct"
            type="range"
            min="0"
            max="100"
            step="5"
            class="w-full h-2 bg-ink-200 rounded-lg appearance-none cursor-pointer accent-primary-600"
          />
          <div class="flex justify-between text-xs text-ink-400 mt-1">
            <span>0%</span><span>50%</span><span>100%</span>
          </div>
        </div>

        <div>
          <label class="block text-sm text-ink-700 mb-2">区域投放猫粮总量 (kg)</label>
          <input
            v-model.number="foodAmountKg"
            type="number"
            min="0"
            step="50"
            class="input-field"
            placeholder="例如 500"
          />
        </div>

        <button class="btn-primary w-full" :disabled="store.predictionLoading" @click="submit">
          <component :is="store.predictionLoading ? Loader2 : Sparkles" class="w-4 h-4" :class="{ 'animate-spin': store.predictionLoading }" />
          <span>{{ store.predictionLoading ? '推演中…' : '开始预测' }}</span>
        </button>

        <!-- 历史系数 -->
        <div v-if="coef" class="rounded-xl bg-primary-50/60 border border-primary-100 p-3">
          <p class="text-xs font-medium text-primary-700 mb-2">历史系数（自动提取）</p>
          <div class="grid grid-cols-2 gap-2 text-xs">
            <div class="flex justify-between"><span class="text-ink-500">流浪基数</span><span class="font-bold text-ink-800">{{ coef.stray_base }}</span></div>
            <div class="flex justify-between"><span class="text-ink-500">历史绝育率</span><span class="font-bold text-ink-800">{{ (coef.historical_sterilization_rate * 100).toFixed(1) }}%</span></div>
            <div class="flex justify-between"><span class="text-ink-500">可繁殖占比</span><span class="font-bold text-ink-800">{{ (coef.breeding_age_ratio * 100).toFixed(1) }}%</span></div>
            <div class="flex justify-between"><span class="text-ink-500">健康率</span><span class="font-bold text-ink-800">{{ (coef.health_ratio * 100).toFixed(1) }}%</span></div>
          </div>
        </div>
      </div>

      <!-- 右侧：仪表盘 + 明细 -->
      <div class="flex flex-col">
        <div ref="el" class="w-full h-64"></div>

        <div v-if="p" class="grid grid-cols-2 gap-2 mt-2">
          <div class="rounded-lg bg-ink-50 px-3 py-2 text-center">
            <p class="text-xs text-ink-400">年增长率</p>
            <p class="text-sm font-bold flex items-center justify-center gap-1" :class="growthUp ? 'text-red-500' : 'text-green-500'">
              <component :is="growthUp ? TrendingUp : TrendingDown" class="w-3.5 h-3.5" />
              {{ p.growth_rate > 0 ? '+' : '' }}{{ p.growth_rate }}%
            </p>
          </div>
          <div class="rounded-lg bg-ink-50 px-3 py-2 text-center">
            <p class="text-xs text-ink-400">净变化</p>
            <p class="text-sm font-bold" :class="p.net_change > 0 ? 'text-red-500' : 'text-green-500'">
              {{ p.net_change > 0 ? '+' : '' }}{{ p.net_change }}
            </p>
          </div>
          <div class="rounded-lg bg-ink-50 px-3 py-2 text-center">
            <p class="text-xs text-ink-400">年新增幼崽</p>
            <p class="text-sm font-bold text-accent-600">{{ p.annual_births }}</p>
          </div>
          <div class="rounded-lg bg-ink-50 px-3 py-2 text-center">
            <p class="text-xs text-ink-400">年自然死亡</p>
            <p class="text-sm font-bold text-ink-600">{{ p.annual_deaths }}</p>
          </div>
          <div class="rounded-lg bg-ink-50 px-3 py-2 text-center">
            <p class="text-xs text-ink-400">食物供给比</p>
            <p class="text-sm font-bold" :class="p.food_supply_ratio < 0.8 ? 'text-red-500' : 'text-green-500'">
              {{ (p.food_supply_ratio * 100).toFixed(0) }}%
            </p>
          </div>
          <div class="rounded-lg bg-ink-50 px-3 py-2 text-center">
            <p class="text-xs text-ink-400">承载系数</p>
            <p class="text-sm font-bold text-primary-600">{{ p.carrying_factor.toFixed(2) }}</p>
          </div>
        </div>

        <p v-else class="text-center text-ink-400 text-xs mt-4">
          输入参数后点击「开始预测」<br/>系统将基于历史系数推演未来繁衍趋势
        </p>
      </div>
    </div>
  </div>
</template>
