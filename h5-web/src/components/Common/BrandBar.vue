<template>
  <!-- 顶部品牌栏：品牌 logo 居中显示，未登录时右侧提供登录入口 -->
  <header class="brand-bar">
    <div class="brand-center">
      <img class="brand-logo" :src="logoUrl" alt="爱家婚恋" />
    </div>

    <button v-if="!userStore.isLoggedIn" class="login-entry" @click="userStore.openAuthModal">
      登录
    </button>
  </header>
</template>

<script setup>
import { useUserStore } from '@/stores/user'
import logoUrl from '@/assets/images/logo-aijia.png'

const userStore = useUserStore()
</script>

<style scoped>
.brand-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: var(--brand-bar-height);
  padding: 0 14px;
  background-color: #ffffff;
  border-bottom: 1px solid var(--border-color);
  flex-shrink: 0;
  position: sticky;
  top: 0;
  z-index: 60;
}

/* 品牌 logo 靠左显示 */
.brand-center {
  display: flex;
  align-items: center;
  min-width: 0;
}

.brand-logo {
  height: 32px;
  width: auto;
  display: block;
}

.login-entry {
  flex-shrink: 0;
  padding: 6px 15px;
  border: none;
  border-radius: 999px;
  background: var(--primary-gradient);
  color: #ffffff;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: opacity 0.2s ease;
}

.login-entry:active {
  opacity: 0.85;
}
</style>
