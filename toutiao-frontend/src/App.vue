<template>
  <div class="app">
    <router-view v-slot="{ Component, route }">
      <transition name="page" mode="out-in">
        <keep-alive v-if="route.meta.keepAlive">
          <component :is="Component" :key="route.name" />
        </keep-alive>
        <component :is="Component" v-else :key="route.name" />
      </transition>
    </router-view>
  </div>
</template>

<script setup>
</script>

<style>
.app {
  width: 100%;
  min-height: 100vh;
  background-color: var(--background-color);
}
</style>
