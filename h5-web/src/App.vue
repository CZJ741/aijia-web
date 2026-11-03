<template>
  <div class="app-container">
    <main class="page-content" :class="{ 'no-tabbar': !showTabbar }">
      <router-view />
    </main>

    <!-- 底部导航栏 -->
    <TabBar v-if="showTabbar" />

    <!-- 全局登录 / 注册弹窗 -->
    <AuthModal />

    <!-- 全局实名认证弹窗 -->
    <VerifyModal />
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import TabBar from '@/components/Layout/TabBar.vue'
import AuthModal from '@/components/Auth/AuthModal.vue'
import VerifyModal from '@/components/Verify/VerifyModal.vue'

const route = useRoute()

const showTabbar = computed(() => {
  return !!route.meta.showTab
})
</script>

<style scoped>
/* App 内部容器样式继承自 global.css */
</style>
