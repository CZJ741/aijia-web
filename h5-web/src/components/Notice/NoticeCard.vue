<template>
  <div
    class="notice-card style-ticket"
    :class="notice.gender === '男' ? 'gender-male' : 'gender-female'"
    @click="$emit('click-card', notice)"
  >
    <!-- 头部区域：姓名 + 性别年龄标 + 身份徽章 -->
    <div class="card-head">
      <div class="head-user">
        <!-- 姓名：访客模式下隐藏姓氏直接显示（如*子杰） -->
        <div class="name-box">
          <span class="user-name">{{ displayName || notice.name }}</span>
        </div>
        <!-- 性别与年龄精致组合标 -->
        <div class="gender-age-tag" :class="notice.gender === '男' ? 'tag-male' : 'tag-female'">
          <span class="gender-icon">{{ notice.gender === '男' ? '♂' : '♀' }}</span>
          <span v-if="displayAge" class="age-text">{{ displayAge }}岁</span>
          <span v-else class="gender-text">{{ notice.gender }}</span>
        </div>
      </div>

      <!-- 右侧：发布身份角标 + 实名印章 -->
      <div class="head-badges">
        <span class="role-badge">{{ notice.publisherRole || '本人' }}发布</span>
        <div v-if="notice.isPublisherVerified" class="stamp-verified">
          <span class="stamp-inner">已实名</span>
        </div>
      </div>
    </div>

    <!-- 主体：左侧头像 + 右侧标签信息流 -->
    <div class="card-body">
      <!-- 左侧头像：多图时以缩略图叠放并标注数量，无图时保留性别色块占位框 -->
      <div class="card-avatar" :class="notice.gender === '男' ? 'avatar-male' : 'avatar-female'">
        <div v-if="images.length > 1" class="avatar-stack">
          <div class="stack-sheet sheet-back"></div>
          <div class="stack-sheet sheet-mid"></div>
          <img class="avatar-img stack-cover" :src="coverImage" alt="" @error="imgFailed = true" />
          <span class="img-count-badge">{{ images.length }}张</span>
        </div>
        <img v-else-if="coverImage" :src="coverImage" alt="" class="avatar-img" @error="imgFailed = true" />
      </div>

      <!-- 右侧信息区 -->
      <div class="card-main">
        <!-- 标签胶囊流：所有已填字段平铺换行 -->
        <div class="pill-flow">
          <span v-if="bodyText" class="info-pill">
            <i class="pill-key">身高体重</i>{{ bodyText }}
          </span>
          <span v-if="notice.education" class="info-pill pill-accent">
            <i class="pill-key">学历</i>{{ notice.education }}
          </span>
          <span v-if="notice.occupation" class="info-pill">
            <i class="pill-key">职业</i>{{ notice.occupation }}
          </span>
        </div>

        <!-- 个人备注与择偶要求：最多两行 -->
        <p v-if="notice.remark" class="card-remark">{{ notice.remark }}</p>
      </div>
    </div>

    <!-- 底部操作栏：左侧可插入卡片专属操作，右侧固定「更多信息」 -->
    <div class="card-footer-action">
      <div class="footer-extra">
        <span v-if="notice.viewCount > 0" class="card-view-count">
          <van-icon name="eye-o" />
          {{ notice.viewCount }}
        </span>
        <slot name="footer-left" />
      </div>
      <button class="btn-view-detail" @click.stop="$emit('click-detail', notice)">
        <span>更多信息</span>
        <span class="action-arrow">›</span>
      </button>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useUserStore } from '@/stores/user'
import { formatImageUrl } from '@/utils/image'

const props = defineProps({
  notice: {
    type: Object,
    required: true
  },
  isLoggedIn: {
    type: Boolean,
    default: true
  }
})

defineEmits(['click-detail', 'click-card'])
const userStore = useUserStore()

// 身高体重合并展示，如 157cm/57kg；缺一项时只展示已有项
const bodyText = computed(() => {
  const h = props.notice.height ? `${props.notice.height}cm` : ''
  const w = props.notice.weight ? `${props.notice.weight}kg` : ''
  return h && w ? `${h}/${w}` : h || w
})

// 访客模式未登录姓氏掩码（如 *子杰）
const displayName = computed(() => {
  const name = props.notice.name || props.notice.alias || ''
  if (!name) return ''
  if (!userStore.isLoggedIn) {
    if (name.length > 1) {
      return '*' + name.slice(1)
    }
    return '*'
  }
  return name
})

const displayAge = computed(() => {
  if (props.notice.age && Number(props.notice.age) > 0) {
    return Number(props.notice.age)
  }
  if (props.notice.birth_year) {
    return new Date().getFullYear() - Number(props.notice.birth_year)
  }
  return 0
})

// 头像首图（加载失败时回退到姓氏占位）
const imgFailed = ref(false)
const images = computed(() => {
  const raw = props.notice.images || props.notice.photos
  return Array.isArray(raw) ? raw : []
})
const coverImage = computed(() => {
  if (imgFailed.value) return ''
  return images.value.length > 0 ? formatImageUrl(images.value[0]) : ''
})

</script>

<style scoped>
.notice-card {
  position: relative;
  background: var(--card-bg, #ffffff);
  border-radius: 12px;
  margin-bottom: 12px;
  overflow: hidden;
  box-shadow: var(--card-shadow, 0 4px 16px rgba(120, 90, 60, 0.08));
  border: 1px solid var(--card-border, rgba(120, 90, 60, 0.08));
  transition: box-shadow 0.2s ease, transform 0.2s ease;
  box-sizing: border-box;
}

.notice-card:active {
  box-shadow: 0 2px 8px rgba(120, 90, 60, 0.06);
  transform: scale(0.996);
}

/* 头部卡片区 */
.card-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 12px 8px;
  border-bottom: 1px solid #f8f9fa;
}

.head-user {
  display: flex;
  align-items: center;
  gap: 6px;
  min-width: 0;
  flex: 1;
}

.name-box {
  min-width: 0;
}

.user-name {
  display: block;
  font-size: 17px;
  font-weight: 700;
  color: var(--text-main);
  letter-spacing: 0.25px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* 性别年龄组合徽章：整块不换行、不被压缩 */
.gender-age-tag {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  flex-shrink: 0;
  flex-wrap: nowrap;
  white-space: nowrap;
  padding: 2px 7px;
  border-radius: 10px;
  font-size: 12px;
  font-weight: 600;
  line-height: 1.2;
}

.tag-male {
  background: #e6f0f6;
  color: var(--male-color);
}

.tag-female {
  background: #f8ede8;
  color: var(--female-color);
}

.gender-icon {
  font-size: 12px;
  font-weight: bold;
  line-height: 1;
}

.age-text {
  line-height: 1;
  white-space: nowrap;
}

.gender-text {
  line-height: 1;
  white-space: nowrap;
}

/* 头部右侧区域：发布人角标 + 下方实名印章 */
.head-badges {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 4px;
  flex-shrink: 0;
  margin-left: 8px;
}

.role-badge {
  font-size: 12px;
  color: var(--text-secondary);
  background: #f5f2ee;
  padding: 2px 6px;
  border-radius: 4px;
}

/* 典雅印章风格实名标识 */
.stamp-verified {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border: 1.5px solid var(--primary-color);
  border-radius: 3px;
  padding: 1px 4px;
  transform: rotate(-6deg);
  background: var(--primary-soft);
}

.stamp-inner {
  font-size: 12px;
  font-weight: 700;
  color: var(--primary-text);
  letter-spacing: 0.5px;
  line-height: 1.1;
}

/* 主体：左图右文 */
.card-body {
  display: flex;
  gap: 12px;
  padding: 10px 12px;
  align-items: flex-start;
}

/* 左侧头像 */
.card-avatar {
  width: 84px;
  height: 84px;
  flex-shrink: 0;
  border-radius: 10px;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
}

.avatar-male {
  background: linear-gradient(135deg, #eef4f8 0%, #dbe8f0 100%);
  color: var(--male-color);
}

.avatar-female {
  background: linear-gradient(135deg, #faf1ed 0%, #f0ddd7 100%);
  color: var(--female-color);
}

.avatar-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

/* 多图缩略图叠放 */
.avatar-stack {
  position: relative;
  width: 100%;
  height: 100%;
}

.stack-sheet {
  position: absolute;
  top: 0;
  left: 0;
  width: calc(100% - 10px);
  height: calc(100% - 10px);
  border-radius: 10px;
  border: 2px solid #ffffff;
  box-sizing: border-box;
}

.sheet-mid {
  background: #eef2f6;
  transform: translate(5px, 5px);
}

.sheet-back {
  background: #e2e8f0;
  transform: translate(10px, 10px);
}

.stack-cover {
  position: absolute;
  top: 0;
  left: 0;
  width: calc(100% - 10px);
  height: calc(100% - 10px);
  border-radius: 10px;
  border: 2px solid #ffffff;
  box-sizing: border-box;
}

.img-count-badge {
  position: absolute;
  right: 13px;
  bottom: 13px;
  min-width: 16px;
  padding: 1px 5px;
  border-radius: 999px;
  background: rgba(15, 23, 42, 0.66);
  color: #ffffff;
  font-size: 12px;
  font-weight: 600;
  line-height: 1.5;
  text-align: center;
}

/* 右侧信息区 */
.card-main {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

/* 标签胶囊流 */
.pill-flow {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.info-pill {
  display: inline-flex;
  align-items: center;
  padding: 2px 8px;
  border-radius: 999px;
  background: #f6f2ed;
  color: var(--text-regular);
  font-size: 12px;
  font-weight: 600;
  line-height: 1.6;
  white-space: nowrap;
}

.pill-key {
  font-style: normal;
  font-weight: 400;
  color: var(--text-secondary);
  margin-right: 3px;
}

.pill-accent {
  background: #fbf1e6;
  color: var(--warning-color);
}

/* 备注：最多两行 */
.card-remark {
  margin: 0;
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.6;
  word-break: break-all;
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  overflow: hidden;
}

/* 底部操作栏：左侧插槽 + 右侧「更多信息」 */
.card-footer-action {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 6px 12px;
}

.footer-extra {
  display: flex;
  align-items: center;
  gap: 6px;
}

.footer-extra:empty {
  display: none;
}

.card-view-count {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  font-size: 12px;
  color: var(--text-secondary);
  white-space: nowrap;
}

.btn-view-detail {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  margin-left: auto;
  min-height: 40px;
  padding: 0 4px;
  border: none;
  background: transparent;
  color: var(--primary-text);
  font-size: 13px;
  font-weight: 600;
  line-height: 1.4;
  cursor: pointer;
}

.btn-view-detail:active {
  opacity: 0.6;
}

.action-arrow {
  font-size: 14px;
  line-height: 1;
}

/* ============================================================
   卡片外观：缘分票券——左右半圆缺口 + 虚线票根
   ============================================================ */

.notice-card.style-ticket {
  border-radius: 14px;
  background-color: #ffffff;
  border: 1px solid rgba(120, 90, 60, 0.14);
  box-shadow: 0 6px 18px rgba(120, 90, 60, 0.13);
  --tear-r: 12px;
  --tear-y: calc(100% - 54px);
  -webkit-mask:
    radial-gradient(circle at 0 var(--tear-y), transparent calc(var(--tear-r) - 0.5px), #fff var(--tear-r)),
    radial-gradient(circle at 100% var(--tear-y), transparent calc(var(--tear-r) - 0.5px), #fff var(--tear-r));
  -webkit-mask-composite: source-in;
  mask:
    radial-gradient(circle at 0 var(--tear-y), transparent calc(var(--tear-r) - 0.5px), #fff var(--tear-r)),
    radial-gradient(circle at 100% var(--tear-y), transparent calc(var(--tear-r) - 0.5px), #fff var(--tear-r));
  mask-composite: intersect;
}

/* 票根虚线：footer 顶部作为「撕票线」 */
.notice-card.style-ticket .card-footer-action {
  border-top: 2px dashed rgba(120, 90, 60, 0.18);
  margin-top: 2px;
}

</style>
