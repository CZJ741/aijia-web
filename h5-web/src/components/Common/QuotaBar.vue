<template>
  <div class="quota-bar" @click="handleClick">
    <div class="quota-left">
      <span class="quota-badge" :class="userStore.quota.membershipType">
        {{ userStore.membershipLabel }}
      </span>
      <span class="quota-text">
        今日剩余配额: <strong>{{ userStore.quota.remaining }}</strong> 次
      </span>
    </div>
    <div class="quota-right">
      <span class="upgrade-btn">{{ userStore.isMember ? '会员详情' : '升级会员' }} &gt;</span>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const userStore = useUserStore()

const handleClick = () => {
  if (!userStore.isLoggedIn) {
    userStore.openAuthModal()
    return
  }
  router.push('/my')
}
</script>

<style scoped>
.quota-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 16px;
  background: linear-gradient(135deg, #fff5f5 0%, #ffe8ec 100%);
  border-bottom: 1px solid #ffd1d9;
  font-size: 13px;
  cursor: pointer;
}

.quota-left {
  display: flex;
  align-items: center;
  gap: 8px;
}

.quota-badge {
  font-size: 11px;
  padding: 2px 6px;
  border-radius: 4px;
  font-weight: 600;
}

.quota-badge.free {
  background-color: #f0f2f5;
  color: #606266;
}

.quota-badge.member {
  background-color: #ffe8cc;
  color: #e67700;
}

.quota-badge.vip {
  background: linear-gradient(90deg, #ffd700, #ffaa00);
  color: #7a4b00;
}

.quota-text {
  color: #4a5568;
}

.quota-text strong {
  color: var(--primary-color);
  font-size: 15px;
}

.upgrade-btn {
  color: var(--primary-color);
  font-size: 12px;
  font-weight: 500;
}
</style>
