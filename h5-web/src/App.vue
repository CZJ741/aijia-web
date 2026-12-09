<template>
  <div class="app-container">
    <!-- 顶部品牌栏：左侧 logo，未登录时右侧提供登录入口（仅底部 Tab 主页面展示） -->
    <BrandBar v-if="showTabbar" />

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
import BrandBar from '@/components/Common/BrandBar.vue'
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
