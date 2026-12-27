<template>
  <van-tabbar v-model="active" route>
    <van-tabbar-item to="/home" icon="wap-home-o">{{ $t('nav.home') }}</van-tabbar-item>
    <van-tabbar-item to="/my" icon="user-o">{{ $t('nav.my') }}</van-tabbar-item>
  </van-tabbar>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const active = ref(0)

const syncActive = (path) => {
  active.value = path.startsWith('/my') ? 1 : 0
}

watch(() => route.path, syncActive, { immediate: true })
</script>
