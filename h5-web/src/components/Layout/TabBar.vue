<template>
  <div class="floating-tabbar-wrapper">
    <van-tabbar
      v-model="active"
      :border="false"
      route
      active-color="#e74c3c"
      inactive-color="#6f6760"
      class="floating-tabbar"
    >
      <van-tabbar-item to="/notice">
        <template #icon="props">
          <span class="tab-icon-wrap" :class="{ 'is-active': props.active }">
            <van-icon :name="props.active ? 'star' : 'star-o'" size="20" />
          </span>
        </template>
        <span class="tab-text">推荐</span>
      </van-tabbar-item>

      <van-tabbar-item to="/wish">
        <template #icon="props">
          <span class="tab-icon-wrap" :class="{ 'is-active': props.active }">
            <van-icon :name="props.active ? 'like' : 'like-o'" size="20" />
          </span>
        </template>
        <span class="tab-text">心动</span>
      </van-tabbar-item>

      <van-tabbar-item to="/publish">
        <template #icon="props">
          <span class="tab-icon-wrap" :class="{ 'is-active': props.active }">
            <van-icon :name="props.active ? 'records' : 'records-o'" size="20" />
          </span>
        </template>
        <span class="tab-text">发布</span>
      </van-tabbar-item>

      <van-tabbar-item to="/my">
        <template #icon="props">
          <span class="tab-icon-wrap" :class="{ 'is-active': props.active }">
            <van-icon :name="props.active ? 'contact' : 'contact-o'" size="20" />
          </span>
        </template>
        <span class="tab-text">我的</span>
      </van-tabbar-item>
    </van-tabbar>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const active = ref(0)
</script>

<style scoped>
.floating-tabbar-wrapper {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 1000;
  pointer-events: none;
  display: flex;
  justify-content: center;
  padding: 0 14px calc(10px + env(safe-area-inset-bottom));
}

.floating-tabbar {
  pointer-events: auto;
  position: relative !important;
  width: 100%;
  max-width: 440px;
  height: 58px !important;
  border-radius: 29px;
  background: rgba(255, 255, 255, 0.9) !important;
  backdrop-filter: blur(18px) saturate(150%);
  -webkit-backdrop-filter: blur(18px) saturate(150%);
  box-shadow:
    0 8px 24px -6px rgba(90, 70, 50, 0.14),
    0 2px 6px rgba(90, 70, 50, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.7);
  display: flex;
  align-items: center;
  justify-content: space-around;
  padding: 0 8px;
  box-sizing: border-box;
}

:deep(.van-tabbar) {
  position: relative !important;
}

/* 不支持毛玻璃的浏览器回落为实底，避免文字与背景互相干扰 */
@supports not ((backdrop-filter: blur(1px)) or (-webkit-backdrop-filter: blur(1px))) {
  .floating-tabbar {
    background: #ffffff !important;
  }
}

:deep(.van-tabbar-item) {
  background: transparent !important;
  border-radius: 20px;
  padding: 4px 0;
  transition: color 0.2s ease;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

:deep(.van-tabbar-item__icon) {
  margin-bottom: 0;
}

:deep(.van-tabbar-item--active) {
  font-weight: 600;
}

.tab-icon-wrap {
  width: 32px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 12px;
  transition: background-color 0.2s ease;
}

.tab-icon-wrap.is-active {
  background: var(--primary-soft);
}

.tab-text {
  font-size: 12px;
  line-height: 1.2;
  margin-top: 2px;
  letter-spacing: 0.2px;
}

:deep(.van-tabbar-item--active .tab-text) {
  color: var(--primary-color);
  font-weight: 600;
}
</style>
