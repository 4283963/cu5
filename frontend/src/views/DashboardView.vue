<script setup lang="ts">
import { onMounted, computed } from 'vue'
import { RefreshCw, HeartPulse } from 'lucide-vue-next'
import KPICard from '@/components/dashboard/KPICard.vue'
import TrendChart from '@/components/dashboard/TrendChart.vue'
import RegionChart from '@/components/dashboard/RegionChart.vue'
import HeatMap from '@/components/dashboard/HeatMap.vue'
import SterilizationChart from '@/components/dashboard/SterilizationChart.vue'
import PredictionPanel from '@/components/dashboard/PredictionPanel.vue'
import { useDashboardStore } from '@/stores/dashboard'

const store = useDashboardStore()

onMounted(() => {
  store.fetchOverview()
})

const ov = computed(() => store.data?.overview)
const rescueRate = computed(() => (ov.value ? (ov.value.rescue_rate * 100).toFixed(1) : '0'))

const breedData = computed(() => {
  const map = store.data?.breed_distribution ?? {}
  return Object.entries(map).map(([name, count]) => ({ name, count }))
})
</script>

<template>
  <div class="max-w-7xl mx-auto space-y-6">
    <div class="flex items-center justify-between">
      <p class="text-sm text-ink-500">实时统计流浪猫救助效益与区域分布趋势</p>
      <button class="btn-ghost" :disabled="store.loading" @click="store.fetchOverview()">
        <RefreshCw class="w-4 h-4" :class="{ 'animate-spin': store.loading }" />
        <span>刷新</span>
      </button>
    </div>

    <!-- KPI 区域 -->
    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      <KPICard
        title="流浪猫总数"
        :value="ov?.total_cats ?? 0"
        suffix="只"
        :trend="12"
        gradient="bg-primary-100 text-primary-600"
        emoji="🐾"
        :delay="0"
      />
      <KPICard
        title="已救助数"
        :value="ov?.rescued_cats ?? 0"
        suffix="只"
        :trend="8"
        gradient="bg-green-100 text-green-600"
        emoji="🤝"
        :delay="0.1"
      />
      <KPICard
        title="救助率"
        :value="rescueRate"
        suffix="%"
        :trend="5"
        gradient="bg-accent-100 text-accent-600"
        emoji="📈"
        :delay="0.2"
      />
      <KPICard
        title="治疗中"
        :value="ov?.in_treatment ?? 0"
        suffix="只"
        :trend="-3"
        gradient="bg-purple-100 text-purple-600"
        emoji="💊"
        :delay="0.3"
      />
    </div>

    <!-- 趋势图 + 绝育/健康分布 -->
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <div class="card p-6 lg:col-span-2">
        <h3 class="font-serif text-base text-ink-800 mb-4">救助与发现趋势</h3>
        <TrendChart
          v-if="store.data"
          :rescue-trend="store.data.rescue_trend"
          :discovery-trend="store.data.discovery_trend"
        />
      </div>
      <div class="card p-6">
        <h3 class="font-serif text-base text-ink-800 mb-4">健康状况分布</h3>
        <SterilizationChart v-if="store.data" :distribution="store.data.health_distribution" />
      </div>
    </div>

    <!-- 区域对比 + 热力分布 -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <div class="card p-6">
        <div class="flex items-center gap-2 mb-4">
          <HeartPulse class="w-4 h-4 text-primary-600" />
          <h3 class="font-serif text-base text-ink-800">各区域救助点数量对比</h3>
        </div>
        <RegionChart v-if="store.data" :locations="store.data.top_locations" />
      </div>
      <div class="card p-6">
        <div class="flex items-center gap-2 mb-4">
          <span class="text-base">📍</span>
          <h3 class="font-serif text-base text-ink-800">流浪猫 GPS 分布热力图</h3>
        </div>
        <HeatMap v-if="store.data" :locations="store.data.top_locations" />
      </div>
    </div>

    <!-- 未来繁衍趋势预测 -->
    <PredictionPanel />

    <!-- 品种分布 -->
    <div class="card p-6">
      <h3 class="font-serif text-base text-ink-800 mb-4">品种分布概览</h3>
      <div v-if="breedData.length" class="flex flex-wrap gap-3">
        <div
          v-for="(item, idx) in breedData"
          :key="item.name"
          class="flex items-center gap-2 px-4 py-2 rounded-xl bg-ink-50 border border-ink-200 animate-fade-in-up"
          :style="{ animationDelay: idx * 0.05 + 's', opacity: 0 }"
        >
          <span class="w-2.5 h-2.5 rounded-full" :style="{ background: `hsl(${idx * 47}, 70%, 50%)` }"></span>
          <span class="text-sm text-ink-700">{{ item.name }}</span>
          <span class="text-sm font-bold text-primary-600">{{ item.count }}</span>
        </div>
      </div>
      <p v-else class="text-center text-ink-400 text-sm py-6">暂无品种数据</p>
    </div>
  </div>
</template>
