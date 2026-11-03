<template>
  <div class="floating-tabbar-wrapper">
    <van-tabbar
      v-model="active"
      :border="false"
      route
      active-color="#e74c3c"
      inactive-color="#64748b"
      class="floating-tabbar"
    >
      <van-tabbar-item to="/notice" icon="like-o">
        <template #icon="props">
          <div class="tab-icon-wrap" :class="{ 'is-active': props.active }">
            <span class="tab-icon-emoji">{{ props.active ? '❤️' : '🤍' }}</span>
          </div>
        </template>
        <span class="tab-text">婚恋信息</span>
      </van-tabbar-item>

      <van-tabbar-item to="/publish" icon="records-o">
        <template #icon="props">
          <div class="tab-icon-wrap" :class="{ 'is-active': props.active }">
            <span class="tab-icon-emoji">{{ props.active ? '📝' : '📄' }}</span>
          </div>
        </template>
        <span class="tab-text">我的发布</span>
      </van-tabbar-item>

      <van-tabbar-item to="/my" icon="user-o">
        <template #icon="props">
          <div class="tab-icon-wrap" :class="{ 'is-active': props.active }">
            <span class="tab-icon-emoji">{{ props.active ? '👑' : '👤' }}</span>
          </div>
        </template>
        <span class="tab-text">会员中心</span>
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
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.38) 0%, rgba(255, 255, 255, 0.18) 100%) !important;
  backdrop-filter: blur(34px) saturate(220%) contrast(102%) brightness(104%);
  -webkit-backdrop-filter: blur(34px) saturate(220%) contrast(102%) brightness(104%);
  box-shadow:
    0 12px 32px -4px rgba(0, 0, 0, 0.08),
    0 4px 12px rgba(0, 0, 0, 0.03),
    inset 0 1px 0.5px 0 rgba(255, 255, 255, 0.72),
    inset 0 -1px 1px 0 rgba(255, 255, 255, 0.22);
  border: 1px solid rgba(255, 255, 255, 0.55);
  display: flex;
  align-items: center;
  justify-content: space-around;
  padding: 0 8px;
  box-sizing: border-box;
}

:deep(.van-tabbar) {
  position: relative !important;
}

/* 不支持毛玻璃的浏览器回落为较实的白底，避免文字与背景互相干扰 */
@supports not ((backdrop-filter: blur(1px)) or (-webkit-backdrop-filter: blur(1px))) {
  .floating-tabbar {
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.94) 0%, rgba(255, 255, 255, 0.88) 100%) !important;
  }
}

:deep(.van-tabbar-item) {
  background: transparent !important;
  border-radius: 20px;
  padding: 5px 0;
  transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

:deep(.van-tabbar-item--active) {
  font-weight: 600;
}

.tab-icon-wrap {
  width: 32px;
  height: 26px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 13px;
  transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
}

.tab-icon-wrap.is-active {
  background: rgba(231, 76, 60, 0.12);
  box-shadow: inset 0 1px 2px rgba(231, 76, 60, 0.12);
  transform: translateY(-1px);
}

.tab-icon-emoji {
  font-size: 17px;
  line-height: 1;
  display: inline-block;
  transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1);
}

.tab-icon-wrap.is-active .tab-icon-emoji {
  transform: scale(1.15);
}

.tab-text {
  font-size: 11px;
  line-height: 1.2;
  margin-top: 2px;
  letter-spacing: 0.2px;
  /* 高透明度下压图内容的可读性兜底 */
  text-shadow: 0 1px 2px rgba(255, 255, 255, 0.85);
}

:deep(.van-tabbar-item--active .tab-text) {
  color: #e74c3c;
  font-weight: 600;
}
</style>
