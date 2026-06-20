<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter, RouterView } from 'vue-router'
import { Upload, LayoutDashboard, Route, Cat } from 'lucide-vue-next'

const route = useRoute()
const router = useRouter()

const navItems = [
  { name: 'upload', label: '数据上传', path: '/upload', icon: Upload, emoji: '📤' },
  { name: 'dashboard', label: '指标看板', path: '/dashboard', icon: LayoutDashboard, emoji: '📊' },
  { name: 'optimization', label: '路线优化', path: '/optimization', icon: Route, emoji: '🗺️' },
]

const currentTitle = computed(() => (route.meta.title as string) || '流浪猫救助分析系统')

function navigate(path: string) {
  router.push(path)
}
</script>

<template>
  <div class="flex h-screen overflow-hidden bg-ink-100">
    <!-- 侧边导航 -->
    <aside class="w-64 shrink-0 bg-gradient-to-b from-primary-800 to-primary-900 text-white flex flex-col">
      <div class="px-6 py-7 border-b border-white/10">
        <div class="flex items-center gap-3">
          <div class="w-10 h-10 rounded-xl bg-white/15 backdrop-blur flex items-center justify-center text-xl">
            🐱
          </div>
          <div>
            <h1 class="font-serif text-lg leading-tight">喵途救助</h1>
            <p class="text-xs text-primary-100/70 mt-0.5">数据分析系统</p>
          </div>
        </div>
      </div>

      <nav class="flex-1 px-3 py-5 space-y-1">
        <button
          v-for="item in navItems"
          :key="item.name"
          @click="navigate(item.path)"
          class="w-full flex items-center gap-3 px-4 py-3 rounded-xl text-left transition-all duration-200 group"
          :class="
            route.name === item.name
              ? 'bg-white/20 text-white shadow-lg'
              : 'text-primary-100/80 hover:bg-white/10 hover:text-white'
          "
        >
          <component :is="item.icon" class="w-5 h-5 shrink-0" />
          <span class="text-sm font-medium">{{ item.label }}</span>
          <span class="ml-auto text-base opacity-60 group-hover:opacity-100 transition-opacity">{{ item.emoji }}</span>
        </button>
      </nav>

      <div class="px-6 py-4 border-t border-white/10 text-xs text-primary-100/50">
        <p>v1.0.0 · 社区救助协作</p>
      </div>
    </aside>

    <!-- 主内容区 -->
    <div class="flex-1 flex flex-col overflow-hidden">
      <header class="h-16 shrink-0 bg-white/80 backdrop-blur border-b border-ink-200 flex items-center px-8">
        <h2 class="font-serif text-xl text-ink-800">{{ currentTitle }}</h2>
        <div class="ml-auto flex items-center gap-2 text-sm text-ink-500">
          <Cat class="w-4 h-4 text-primary-500" />
          <span>守护城市流浪猫</span>
        </div>
      </header>

      <main class="flex-1 overflow-y-auto p-8">
        <RouterView v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </RouterView>
      </main>
    </div>
  </div>
</template>
