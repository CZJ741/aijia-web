<template>
  <div
    class="notice-card"
    :class="notice.gender === '男' ? 'gender-male' : 'gender-female'"
    @click="$emit('click-card', notice)"
  >
    <!-- 顶部彩色氛围光晕与高光条 -->
    <div class="card-accent-bar"></div>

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
      <!-- 左侧头像：有图取首图，无图时保留性别色块占位框 -->
      <div class="card-avatar" :class="notice.gender === '男' ? 'avatar-male' : 'avatar-female'">
        <img v-if="coverImage" :src="coverImage" alt="" class="avatar-img" @error="imgFailed = true" />
      </div>

      <!-- 右侧信息区 -->
      <div class="card-main">
        <!-- 标签胶囊流：所有已填字段平铺换行 -->
        <div class="pill-flow">
          <span v-if="notice.housingLocation" class="info-pill pill-housing">
            {{ notice.housingLocation }}房
          </span>
          <span v-if="notice.height" class="info-pill">
            <i class="pill-key">身高</i>{{ notice.height }}cm
          </span>
          <span v-if="notice.weight" class="info-pill">
            <i class="pill-key">体重</i>{{ notice.weight }}kg
          </span>
          <span v-if="notice.education" class="info-pill pill-accent">
            <i class="pill-key">学历</i>{{ notice.education }}
          </span>
          <span v-if="notice.occupation" class="info-pill">
            <i class="pill-key">职业</i>{{ notice.occupation }}
          </span>
          <span v-if="notice.income || notice.income_level" class="info-pill pill-accent">
            <i class="pill-key">年收入</i>{{ notice.income || notice.income_level }}
          </span>
          <span v-if="notice.isPublicSector || notice.is_system_staff" class="info-pill pill-sector">
            ✓ 体制内单位
          </span>
        </div>

        <!-- 个人备注与择偶要求：最多两行 -->
        <p v-if="notice.remark" class="card-remark">{{ notice.remark }}</p>
      </div>
    </div>

    <!-- 底部操作栏：左侧可插入卡片专属操作，右侧固定「更多信息」 -->
    <div class="card-footer-action">
      <div class="footer-extra">
        <slot name="footer-left" />
      </div>
      <button class="btn-action-pill btn-view-detail" @click.stop="$emit('click-detail', notice)">
        <span class="action-icon">📋</span>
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
const coverImage = computed(() => {
  if (imgFailed.value) return ''
  const raw = props.notice.images || props.notice.photos
  if (!Array.isArray(raw) || raw.length === 0) return ''
  return formatImageUrl(raw[0])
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
  box-shadow: var(--card-shadow-hover, 0 6px 20px rgba(120, 90, 60, 0.14));
  transform: translateY(-1px);
}

/* 顶部主题色饰条 */
.card-accent-bar {
  height: 3px;
  width: 100%;
}

.notice-card.gender-male .card-accent-bar {
  background: linear-gradient(90deg, #3498db, #5dade2);
}

.notice-card.gender-female .card-accent-bar {
  background: linear-gradient(90deg, #e74c3c, #f1948a);
}

/* 头部卡片区 */
.card-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 12px 9px;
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
  color: #1f2937;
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
  font-size: 11px;
  font-weight: 600;
  line-height: 1.2;
}

.tag-male {
  background: #ebf5fb;
  color: #2980b9;
}

.tag-female {
  background: #fdf2e9;
  color: #d35400;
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
  font-size: 10px;
  color: #8c9ba5;
  background: #f4f6f8;
  padding: 2px 6px;
  border-radius: 4px;
}

/* 典雅印章风格实名标识 */
.stamp-verified {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border: 1.5px solid #e11d48;
  border-radius: 3px;
  padding: 1px 4px;
  transform: rotate(-6deg);
  background: rgba(254, 242, 242, 0.7);
  box-shadow: 0 1px 3px rgba(225, 29, 72, 0.12);
}

.stamp-inner {
  font-size: 9px;
  font-weight: 800;
  color: #e11d48;
  letter-spacing: 1px;
  line-height: 1.1;
  text-shadow: 0.2px 0.2px 0px rgba(225, 29, 72, 0.25);
}

/* 主体：左图右文 */
.card-body {
  display: flex;
  gap: 12px;
  padding: 12px;
  align-items: flex-start;
}

/* 左侧头像 */
.card-avatar {
  width: 92px;
  height: 92px;
  flex-shrink: 0;
  border-radius: 10px;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
}

.avatar-male {
  background: linear-gradient(135deg, #eaf4fc 0%, #d6eaf8 100%);
  color: #2980b9;
}

.avatar-female {
  background: linear-gradient(135deg, #fdf0f5 0%, #fadbd8 100%);
  color: #d35400;
}

.avatar-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

/* 右侧信息区 */
.card-main {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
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
  background: #f4f6f8;
  color: #334155;
  font-size: 11.5px;
  font-weight: 600;
  line-height: 1.6;
  white-space: nowrap;
}

.pill-key {
  font-style: normal;
  font-weight: 400;
  color: #94a3b8;
  margin-right: 3px;
}

.pill-housing {
  background: #f0fdf4;
  color: #16a34a;
  border: 1px solid #bbf7d0;
}

.pill-accent {
  background: #fff7ed;
  color: #c2410c;
}

.pill-sector {
  background: #fef2f2;
  color: #dc2626;
  border: 1px solid #fecaca;
}

/* 备注：最多两行 */
.card-remark {
  margin: 0;
  font-size: 12px;
  color: #64748b;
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
  padding: 0 12px 10px;
}

.footer-extra {
  display: flex;
  align-items: center;
  gap: 6px;
}

.footer-extra:empty {
  display: none;
}

.btn-action-pill {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  margin-left: auto;
  padding: 5px 12px;
  border-radius: 999px;
  border: 1px solid #fecdd3;
  background: #fff5f6;
  color: #e11d48;
  font-size: 12px;
  font-weight: 600;
  line-height: 1.4;
  cursor: pointer;
  transition: background 0.15s ease, transform 0.15s ease;
}

.btn-action-pill:active {
  background: #ffe4e6;
  transform: scale(0.97);
}

.action-icon {
  font-size: 12px;
}

.action-arrow {
  font-size: 14px;
  line-height: 1;
  margin-left: 1px;
}
</style>
