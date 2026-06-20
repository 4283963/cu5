<script setup lang="ts">
import { ref } from 'vue'
import { Plus, MapPin } from 'lucide-vue-next'
import { useRoutesStore } from '@/stores/routes'

const store = useRoutesStore()

const form = ref({
  name: '',
  location: '',
  latitude: 31.2304,
  longitude: 121.4737,
  capacity: 10,
  priority: 1.0,
  is_hospital: false,
})

async function submit() {
  if (!form.value.name.trim()) return
  await store.createPoint({
    name: form.value.name,
    location: form.value.location || null,
    latitude: form.value.latitude,
    longitude: form.value.longitude,
    point_type: null,
    capacity: form.value.capacity,
    priority: form.value.priority,
    is_hospital: form.value.is_hospital,
  })
  form.value.name = ''
  form.value.location = ''
}
</script>

<template>
  <div class="card p-5">
    <div class="flex items-center gap-2 mb-4">
      <Plus class="w-5 h-5 text-primary-600" />
      <h3 class="font-serif text-base text-ink-800">新增救助点</h3>
    </div>

    <div class="space-y-3">
      <div>
        <label class="text-xs text-ink-500 mb-1 block">名称</label>
        <input v-model="form.name" class="input-field" placeholder="如：浦东救助点A" />
      </div>
      <div>
        <label class="text-xs text-ink-500 mb-1 block">位置描述</label>
        <input v-model="form.location" class="input-field" placeholder="如：浦东新区张江路" />
      </div>
      <div class="grid grid-cols-2 gap-3">
        <div>
          <label class="text-xs text-ink-500 mb-1 block">纬度</label>
          <input v-model.number="form.latitude" type="number" step="0.0001" class="input-field" />
        </div>
        <div>
          <label class="text-xs text-ink-500 mb-1 block">经度</label>
          <input v-model.number="form.longitude" type="number" step="0.0001" class="input-field" />
        </div>
      </div>
      <div class="grid grid-cols-2 gap-3">
        <div>
          <label class="text-xs text-ink-500 mb-1 block">容量</label>
          <input v-model.number="form.capacity" type="number" min="0" class="input-field" />
        </div>
        <div>
          <label class="text-xs text-ink-500 mb-1 block">优先级</label>
          <input v-model.number="form.priority" type="number" step="0.1" min="0" class="input-field" />
        </div>
      </div>
      <label class="flex items-center gap-2 text-sm text-ink-600 cursor-pointer">
        <input v-model="form.is_hospital" type="checkbox" class="w-4 h-4 accent-primary-600" />
        <MapPin class="w-4 h-4 text-red-400" /> 是否为救助医院
      </label>
      <button class="btn-primary w-full" @click="submit">
        <Plus class="w-4 h-4" /> 添加救助点
      </button>
    </div>
  </div>
</template>
