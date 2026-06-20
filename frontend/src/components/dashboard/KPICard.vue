<script setup lang="ts">
import { computed } from 'vue'
import { TrendingUp, TrendingDown } from 'lucide-vue-next'

interface Props {
  title: string
  value: number | string
  suffix?: string
  trend?: number
  gradient: string
  emoji: string
  delay?: number
}

const props = withDefaults(defineProps<Props>(), { delay: 0 })

const trendUp = computed(() => (props.trend ?? 0) >= 0)
</script>

<template>
  <div
    class="card p-5 card-hover relative overflow-hidden animate-fade-in-up"
    :style="{ animationDelay: delay + 's', opacity: 0 }"
  >
    <div class="absolute -right-6 -top-6 w-24 h-24 rounded-full opacity-20" :class="gradient"></div>
    <div class="relative">
      <div class="flex items-start justify-between">
        <div>
          <p class="text-sm text-ink-500">{{ title }}</p>
          <p class="mt-2 text-3xl font-bold text-ink-800 font-serif">
            {{ value }}<span v-if="suffix" class="text-base font-normal text-ink-400 ml-1">{{ suffix }}</span>
          </p>
        </div>
        <div class="w-11 h-11 rounded-xl flex items-center justify-center text-xl" :class="gradient">
          {{ emoji }}
        </div>
      </div>
      <div v-if="trend !== undefined" class="mt-3 flex items-center gap-1.5 text-xs">
        <component :is="trendUp ? TrendingUp : TrendingDown" class="w-3.5 h-3.5" :class="trendUp ? 'text-green-500' : 'text-red-500'" />
        <span :class="trendUp ? 'text-green-600' : 'text-red-600'" class="font-medium">
          {{ trendUp ? '+' : '' }}{{ trend }}%
        </span>
        <span class="text-ink-400">较上期</span>
      </div>
    </div>
  </div>
</template>
