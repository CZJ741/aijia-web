<template>
  <div class="my-page">
    <!-- 1. 用户信息卡片 -->
    <div class="user-card app-card" :class="'tier-bg-' + currentTierType">
      <div class="user-profile-row" @click="handleProfileClick">
        <div class="avatar-wrap">
          <div class="avatar-circle">{{ avatarInitial }}</div>
          <div v-if="currentTierType === 'vip'" class="avatar-crown">
            <van-icon name="gem" size="12" />
          </div>
        </div>

        <div class="user-info-text">
          <div class="user-name-row">
            <span class="user-display-name">{{ displayName }}</span>
            <van-icon v-if="userStore.isLoggedIn" class="name-edit-icon" name="edit" />
          </div>
          <div class="phone-sub-line">{{ displayPhone }}</div>
        </div>

        <div v-if="userStore.isLoggedIn" class="role-capsule-badge" :class="currentTierType">
          <van-icon v-if="currentTierType === 'vip'" class="badge-icon" name="gem" />
          <van-icon v-else-if="currentTierType === 'member'" class="badge-icon" name="medal" />
          {{ membershipBadgeText }}
        </div>
        <div v-else class="login-action-btn">点击登录</div>
      </div>

      <!-- 三列数据：已发布 / 已查看 / 本月配额（仅登录后展示） -->
      <div v-if="userStore.isLoggedIn" class="quota-three-cols">
        <div class="quota-col">
          <div class="col-num">{{ publishedCount }}</div>
          <div class="col-label">已发布</div>
        </div>
        <div class="quota-col-divider"></div>
        <div class="quota-col">
          <div class="col-num">{{ viewedCount }}</div>
          <div class="col-label">已查看</div>
        </div>
        <div class="quota-col-divider"></div>
        <div class="quota-col">
          <div class="col-num">{{ periodLimit }}</div>
          <div class="col-label">{{ periodLabel }}</div>
        </div>
      </div>
    </div>

    <!-- 1.5 实名认证卡片（登录后展示） -->
    <div v-if="userStore.isLoggedIn" class="verify-section app-card" @click="handleOpenVerify">
      <div class="verify-left">
        <span class="verify-icon"><van-icon name="shield-o" size="20" /></span>
        <div class="verify-texts">
          <div class="verify-title-row">
            <span class="verify-title">实名认证</span>
            <span v-if="userStore.userInfo?.isVerified" class="verify-status-badge verified">已实名</span>
            <span v-else class="verify-status-badge unverified">未认证</span>
          </div>
          <span class="verify-desc" v-if="userStore.userInfo?.isVerified">
            已通过真实身份核验（{{ userStore.userInfo?.idCardNameMasked || '已认证' }}）
          </span>
          <span class="verify-desc" v-else>
            认证后发布的启事点亮专属【已实名】权威标识
          </span>
        </div>
      </div>
      <div class="verify-right">
        <template v-if="!userStore.userInfo?.isVerified">
          <span class="verify-action-text">去认证</span>
          <van-icon name="arrow" class="arrow-icon" />
        </template>
        <span v-else class="verify-done-text">已认证</span>
      </div>
    </div>

    <!-- 2. 会员中心：三档并排（仅登录后展示） -->
    <div v-if="userStore.isLoggedIn" class="membership-section app-card">

      <div class="section-top-header">
        <div class="header-title-box">
          <span class="title-bold">会员中心</span>
          <span class="header-sub-tag">权益尊享</span>
        </div>
        <span v-if="userStore.quota.expireAt && userStore.isMember" class="expire-tip">
          有效期至 {{ (userStore.quota.expireAt || '').slice(0, 10) }}
        </span>
      </div>

      <div class="tier-grid">
        <!-- 普通用户（免费） -->
        <div class="tier-col" :class="{ 'is-current': currentTierType === 'free' }">
          <span v-if="currentTierType === 'free'" class="tier-ribbon">当前</span>
          <span class="tier-name">普通用户</span>
          <span class="tier-sub">基础体验</span>
          <span class="tier-privilege">每月 10 条</span>
          <span class="tier-price free-price">免费</span>
          <button v-if="currentTierType === 'free'" class="tier-btn current-btn" disabled>使用中</button>
          <span v-else class="tier-btn-ghost"></span>
        </div>

        <!-- 会员（进阶） -->
        <div class="tier-col tier-col-member" :class="{ 'is-current': currentTierType === 'member' }">
          <span v-if="currentTierType === 'member'" class="tier-ribbon">当前</span>
          <span v-else class="tier-ribbon ribbon-hot">推荐</span>
          <span class="tier-name">会员</span>
          <span class="tier-sub tier-sub-accent">畅享精选</span>
          <span class="tier-privilege">每月 30 条</span>
          <span class="tier-price"><span class="price-currency">¥</span>{{ memberPrice }}<span class="price-unit">/年</span></span>
          <button
            class="tier-btn"
            :class="{ 'current-btn': currentTierType === 'member' }"
            :disabled="currentTierType === 'member'"
            @click="buyMembership('member')"
          >
            {{ currentTierType === 'member' ? '使用中' : '立即开通' }}
          </button>
        </div>

        <!-- 大会员（旗舰） -->
        <div class="tier-col tier-col-vip" :class="{ 'is-current': currentTierType === 'vip' }">
          <span v-if="currentTierType === 'vip'" class="tier-ribbon">当前</span>
          <span v-else class="tier-ribbon ribbon-hot">尊贵特权</span>
          <span class="tier-name">大会员</span>
          <span class="tier-sub tier-sub-accent">每日更新</span>
          <span class="tier-privilege">每天 30 条</span>
          <span class="tier-price"><span class="price-currency">¥</span>{{ vipPrice }}<span class="price-unit">/年</span></span>
          <button
            class="tier-btn"
            :class="{ 'current-btn': currentTierType === 'vip' }"
            :disabled="currentTierType === 'vip'"
            @click="buyMembership('vip')"
          >
            {{ currentTierType === 'vip' ? '使用中' : '开通特权' }}
          </button>
        </div>
      </div>
    </div>

    <!-- 3. 功能菜单 -->
    <div class="menu-card app-card">
      <a href="tel:13581267798" class="menu-row">
        <span class="row-title">联系客服</span>
        <div class="row-right">
          <span class="sub-text phone-highlight">13581267798</span>
        </div>
      </a>

      <div class="menu-row" @click="$router.push('/privacy')">
        <span class="row-title">隐私政策</span>
        <div class="row-right">
          <van-icon name="arrow" class="arrow-icon" />
        </div>
      </div>
    </div>

    <!-- 3.1 账号操作：与常规菜单分开，避免误触 -->
    <div v-if="userStore.isLoggedIn" class="menu-card app-card">
      <div class="menu-row" @click="handleLogout">
        <span class="row-title">退出登录</span>
        <div class="row-right">
          <van-icon name="arrow" class="arrow-icon" />
        </div>
      </div>

      <div class="menu-row" @click="handleStartDeleteAccount">
        <span class="row-title text-danger">注销账号</span>
        <div class="row-right">
          <van-icon name="arrow" class="arrow-icon" />
        </div>
      </div>
    </div>

    <!-- 开发测试 Mock 支付弹窗 -->
    <van-dialog
      v-model:show="showMockPayDialog"
      title="模拟支付确认 (测试环境)"
      show-cancel-button
      cancel-button-text="取消"
      confirm-button-text="确认支付"
      @confirm="confirmMockPay"
    >
      <div class="mock-dialog-box">
        <p>当前处于开发/测试模式，无需真实微信扣款。</p>
        <p>订单号: <code>{{ pendingOrderNo }}</code></p>
        <p>支付金额: <strong style="color: #e74c3c">¥0.01</strong></p>
      </div>
    </van-dialog>

    <!-- 短信验证码注销账号弹窗 -->
    <van-dialog
      v-model:show="showDeleteVerifyDialog"
      title="安全验证 - 注销账号"
      show-cancel-button
      cancel-button-text="取消"
      confirm-button-text="确认永久注销"
      :confirm-button-color="'#e74c3c'"
      :before-close="handleDeleteBeforeClose"
    >
      <div class="delete-verify-box">
        <p class="delete-tip">为保障账号安全，验证码已发送至您的手机号：</p>
        <div class="verify-input-row">
          <input
            v-model="deleteSmsCode"
            type="tel"
            inputmode="numeric"
            maxlength="6"
            class="verify-code-input"
            placeholder="请输入6位验证码"
          />
          <button class="send-code-btn" type="button" :disabled="deleteCountingDown" @click.prevent="handleSendDeleteSms">
            {{ deleteCountingDown ? `${deleteCount}s` : '获取验证码' }}
          </button>
        </div>
      </div>
    </van-dialog>

    <!-- 修改姓名弹窗 -->
    <van-dialog
      v-model:show="showEditNameDialog"
      title="修改嘉宾称呼"
      show-cancel-button
      @confirm="confirmUpdateName"
    >
      <div class="edit-name-box">
        <input
          v-model="newUserName"
          maxlength="10"
          class="app-input"
          placeholder="请输入新的姓名或称呼"
        />
      </div>
    </van-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { showToast, showSuccessToast, showConfirmDialog, showLoadingToast, closeToast } from 'vant'
import { useUserStore } from '@/stores/user'
import { getMembershipConfig, createH5Order, checkOrderStatus, mockPaySuccess } from '@/api/membership'
import { deleteAccount, updateUserProfile } from '@/api/user'
import { sendSms, logout as logoutApi } from '@/api/auth'

const router = useRouter()
const userStore = useUserStore()

const memberPrice = ref('0.01')
const vipPrice = ref('0.02')

const showMockPayDialog = ref(false)
const pendingOrderNo = ref('')

const showEditNameDialog = ref(false)
const newUserName = ref('')

const showDeleteVerifyDialog = ref(false)
const deleteSmsCode = ref('')
const deleteCountingDown = ref(false)
const deleteCount = ref(60)
let deleteTimer = null

const avatarInitial = computed(() => {
  if (!userStore.isLoggedIn) return '?'
  const name = userStore.userInfo?.name
  if (name) return name.slice(0, 1).toUpperCase()
  const phone = userStore.userInfo?.phone || ''
  if (phone.length >= 4) return phone.slice(-4, -3)
  return '缘'
})

const displayName = computed(() => {
  if (!userStore.isLoggedIn) return '未登录'
  return userStore.userInfo?.name || `用户${displayPhone.value}`
})

const displayPhone = computed(() => {
  const p = userStore.userInfo?.phone
  if (p && p.length === 11) {
    return `${p.slice(0, 3)}****${p.slice(7)}`
  }
  return p || '未绑定手机号'
})

const currentTierType = computed(() => {
  return userStore.quota.membershipType || 'free'
})

const membershipBadgeText = computed(() => {
  if (currentTierType.value === 'vip') return '大会员'
  if (currentTierType.value === 'member') return '会员'
  return '普通用户'
})

const isDailyPeriod = computed(() => currentTierType.value === 'vip')

const periodLabel = computed(() => (isDailyPeriod.value ? '今日配额' : '本月配额'))

const periodLimit = computed(() => {
  const limits = { free: 10, member: 30, vip: 30 }
  return userStore.quota.monthlyLimit || limits[currentTierType.value] || 10
})

const publishedCount = computed(() => userStore.userInfo?.noticeCount ?? 0)

const viewedCount = computed(() => userStore.quota.monthlyAssigned ?? 0)

const handleProfileClick = () => {
  if (!userStore.isLoggedIn) {
    userStore.openAuthModal()
  } else {
    newUserName.value = userStore.userInfo?.name || ''
    showEditNameDialog.value = true
  }
}

// 实名认证入口：先拉取最新 profile，已认证用户仅提示，不进入认证弹窗
const handleOpenVerify = async () => {
  await userStore.fetchProfile()
  if (userStore.isVerified) {
    showToast('您已完成实名认证')
    return
  }
  userStore.openVerifyModal()
}

const confirmUpdateName = async () => {
  if (!newUserName.value.trim()) return
  try {
    await updateUserProfile({ name: newUserName.value.trim() })
    showSuccessToast('称呼已更新')
    userStore.fetchProfile()
  } catch (err) {}
}

const fetchConfig = async () => {
  try {
    const res = await getMembershipConfig()
    if (res && res.tiers) {
      const member = res.tiers.find?.((t) => t.type === 'member')
      const vip = res.tiers.find?.((t) => t.type === 'vip')
      if (member?.price !== undefined) memberPrice.value = member.price
      if (vip?.price !== undefined) vipPrice.value = vip.price
    }
  } catch (err) {}
}

const buyMembership = async (tier) => {
  if (!userStore.isLoggedIn) {
    userStore.openAuthModal()
    return
  }

  if (currentTierType.value === tier) {
    showToast('您当前已享有该级别会员权益')
    return
  }

  try {
    showLoadingToast({ message: '创建订单中...', forbidClick: true })
    const redirectUrl = `${window.location.origin}/#/my?check_order=1`
    const res = await createH5Order({
      type: tier,
      membership_type: tier,
      redirect_url: redirectUrl
    })
    closeToast()

    if (res) {
      if (res.isMock || res.is_mock) {
        pendingOrderNo.value = res.orderNo || res.order_no
        showMockPayDialog.value = true
      } else if (res.h5Url || res.h5_url) {
        window.location.href = res.h5Url || res.h5_url
      } else if (res.orderNo || res.order_no) {
        pendingOrderNo.value = res.orderNo || res.order_no
        showMockPayDialog.value = true
      }
    }
  } catch (err) {
    closeToast()
  }
}

const confirmMockPay = async () => {
  try {
    showLoadingToast({ message: '正在完成模拟支付...', forbidClick: true })
    await mockPaySuccess(pendingOrderNo.value)
    closeToast()
    showSuccessToast('会员已开通成功')
    await userStore.fetchProfile()
    pollOrderStatus(pendingOrderNo.value)
  } catch (err) {
    closeToast()
  }
}

const pollOrderStatus = (orderNo, maxRetries = 6) => {
  let count = 0
  const interval = setInterval(async () => {
    count++
    try {
      const res = await checkOrderStatus(orderNo)
      if (res && (res.status === 'paid' || res.is_paid)) {
        clearInterval(interval)
        userStore.fetchProfile()
      }
    } catch (e) {}
    if (count >= maxRetries) {
      clearInterval(interval)
    }
  }, 2000)
}

const handleLogout = () => {
  showConfirmDialog({
    title: '退出登录',
    message: '确定要退出登录吗？'
  })
    .then(() => {
      // 通知服务端吊销该账号全部 Token，避免旧凭证在其它设备继续有效
      logoutApi().catch(() => {})
      userStore.logout()
      showSuccessToast('已退出登录')
    })
    .catch(() => {})
}

const handleStartDeleteAccount = () => {
  showConfirmDialog({
    title: '注销账号确认',
    message:
      '注销账号是不可逆操作！\n\n注销后：\n1. 您发布的相亲启事将被永久删除\n2. 您的浏览记录将被清空\n3. 剩余的会员权益将失效且不予退款\n\n为确保安全，需要验证您的手机号。确定要继续吗？',
    confirmButtonText: '继续注销',
    confirmButtonColor: '#e74c3c'
  })
    .then(() => {
      deleteSmsCode.value = ''
      showDeleteVerifyDialog.value = true
      handleSendDeleteSms()
    })
    .catch(() => {})
}

const handleSendDeleteSms = async () => {
  const phone = userStore.userInfo?.phone
  if (!phone) {
    showToast('未能获取当前手机号')
    return
  }
  try {
    await sendSms(phone, 'delete_account')
    showToast('验证码已发送至绑定手机')
    deleteCountingDown.value = true
    deleteCount.value = 60
    deleteTimer = setInterval(() => {
      deleteCount.value--
      if (deleteCount.value <= 0) {
        clearInterval(deleteTimer)
        deleteCountingDown.value = false
      }
    }, 1000)
  } catch (err) {}
}

const handleDeleteBeforeClose = async (action) => {
  if (action === 'cancel') {
    return true
  }
  const code = String(deleteSmsCode.value || '').trim()
  if (!code || code.length !== 6) {
    showToast('请输入完整的6位验证码')
    return false
  }

  showLoadingToast({ message: '正在注销账号...', forbidClick: true, duration: 0 })
  try {
    await deleteAccount(code)
    closeToast()
    showSuccessToast('账号已注销')
    userStore.logout()
    router.replace('/')
    return true
  } catch (err) {
    closeToast()
    return false
  }
}

onMounted(() => {
  if (userStore.isLoggedIn) {
    userStore.fetchProfile()
  }
  fetchConfig()

  // 如果从微信 H5 支付完成回跳回本页（带有 ?check_order=1）
  const urlParams = new URLSearchParams(window.location.search)
  const hash = window.location.hash
  if (urlParams.get('check_order') === '1' || hash.includes('check_order=1')) {
    userStore.fetchProfile()
  }
})
</script>

<style scoped>
.my-page {
  min-height: 100vh;
  background-color: var(--bg-color);
  padding: 10px 12px 16px;
}

/* ---------- 1. 用户信息卡片 ---------- */
.user-card {
  padding: 16px 14px 14px;
  position: relative;
  overflow: hidden;
  transition: all 0.3s ease;
}

/* 依据不同级别会员动态赋予质感背景 */
.user-card.tier-bg-vip {
  background: linear-gradient(135deg, #fffcf5 0%, #fef5e1 100%);
  border: 1px solid #fed7aa;
  box-shadow: 0 4px 16px rgba(245, 158, 11, 0.08);
}

.user-card.tier-bg-vip .user-display-name {
  color: #78350f;
}

.user-card.tier-bg-vip .phone-sub-line {
  color: #92400e;
}

.user-card.tier-bg-vip .name-edit-icon {
  color: #d97706;
}

.user-card.tier-bg-vip .col-num {
  color: #d97706;
}

.user-card.tier-bg-vip .col-label {
  color: #92400e;
}

.user-card.tier-bg-vip .quota-col-divider {
  background-color: rgba(217, 119, 6, 0.18);
}

.user-card.tier-bg-member {
  background: linear-gradient(135deg, #fffcf7 0%, #fff7eb 100%);
  border: 1px solid #fed7aa;
}

.user-card.tier-bg-free {
  background: #ffffff;
}

.user-profile-row {
  display: flex;
  align-items: center;
  gap: 12px;
  padding-bottom: 14px;
  cursor: pointer;
}

.avatar-wrap {
  position: relative;
  flex-shrink: 0;
}

.avatar-circle {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  background: linear-gradient(135deg, #ff7a66 0%, #e74c3c 100%);
  color: #ffffff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  font-weight: 600;
  box-shadow: 0 2px 8px rgba(231, 76, 60, 0.2);
}

.tier-bg-vip .avatar-circle {
  background: linear-gradient(135deg, #ffd875 0%, #d4af37 100%);
  color: #1e1f26;
  box-shadow: 0 2px 10px rgba(212, 175, 55, 0.35);
}

.avatar-crown {
  position: absolute;
  top: -6px;
  right: -4px;
  width: 18px;
  height: 18px;
  border-radius: 50%;
  background: #d4af37;
  color: #ffffff;
  display: flex;
  align-items: center;
  justify-content: center;
}

.user-info-text {
  flex: 1;
  min-width: 0;
  overflow: hidden;
}

.user-name-row {
  display: flex;
  align-items: center;
  gap: 6px;
}

.user-display-name {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-main);
  line-height: 1.3;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.name-edit-icon {
  font-size: 13px;
  color: var(--text-secondary);
}

.phone-sub-line {
  font-size: 13px;
  color: var(--text-secondary);
  margin-top: 4px;
  line-height: 1.3;
  font-variant-numeric: tabular-nums;
}

.role-capsule-badge {
  flex-shrink: 0;
  font-size: 12px;
  padding: 3px 9px;
  border-radius: 12px;
  font-weight: 500;
  background-color: #f1f5f9;
  color: var(--text-secondary);
  display: flex;
  align-items: center;
  gap: 3px;
}

.badge-icon {
  font-size: 12px;
  line-height: 1;
}

.role-capsule-badge.member {
  background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
  color: #b45309;
  border: 1px solid #fcd34d;
}

.role-capsule-badge.vip {
  background: linear-gradient(135deg, #ffd875 0%, #d4af37 100%);
  color: #1e1f26;
  font-weight: 600;
  box-shadow: 0 2px 6px rgba(212, 175, 55, 0.25);
}

.login-action-btn {
  flex-shrink: 0;
  font-size: 12px;
  color: #e74c3c;
  background-color: #fff1f0;
  border: 1px solid #fecaca;
  padding: 4px 12px;
  border-radius: 14px;
  font-weight: 500;
}

.quota-three-cols {
  display: flex;
  align-items: center;
  justify-content: space-around;
  padding: 10px 0 2px;
  border-top: 1px dashed rgba(200, 200, 200, 0.35);
}

.quota-col {
  text-align: center;
  flex: 1;
}

.quota-col-divider {
  width: 1px;
  height: 24px;
  background-color: #f0f0f0;
}

.col-num {
  font-size: 20px;
  font-weight: 700;
  color: #e74c3c;
  line-height: 1.2;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}

.col-num .unit {
  font-size: 12px;
  font-weight: 400;
  margin-left: 1px;
}

.col-label {
  font-size: 12px;
  color: #888888;
  margin-top: 4px;
}

/* 实名认证卡片 */
.verify-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 16px;
  background: #ffffff;
  border: 1px solid var(--card-border);
  cursor: pointer;
}

.verify-left {
  display: flex;
  align-items: center;
  gap: 12px;
  flex: 1;
}

.verify-icon {
  color: var(--success-color);
  display: flex;
  align-items: center;
  flex-shrink: 0;
}

.verify-texts {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.verify-title-row {
  display: flex;
  align-items: center;
  gap: 8px;
}

.verify-title {
  font-size: 15px;
  font-weight: 700;
  color: var(--text-main);
}

.verify-status-badge {
  font-size: 12px;
  font-weight: 600;
  padding: 2px 7px;
  border-radius: 10px;
}

.verify-status-badge.verified {
  background: #e8f3ec;
  color: var(--success-color);
  border: 1px solid #cfe5d8;
}

.verify-status-badge.unverified {
  background: #faf0e2;
  color: var(--warning-color);
  border: 1px solid #f0dfc0;
}

.verify-desc {
  font-size: 12px;
  color: var(--text-secondary);
  line-height: 1.3;
}

.verify-right {
  display: flex;
  align-items: center;
  gap: 4px;
  margin-left: 10px;
}

.verify-action-text {
  font-size: 13px;
  color: #059669;
  font-weight: 600;
}

.verify-done-text {
  font-size: 12px;
  color: var(--text-secondary);
}

/* ---------- 2. 会员中心 ---------- */
.membership-section {

  padding: 14px 14px 16px;
}

.section-top-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}

.header-title-box {
  display: flex;
  align-items: center;
  gap: 7px;
}

.header-sub-tag {
  font-size: 11px;
  line-height: 1.5;
  padding: 1px 7px;
  border-radius: 4px;
  font-weight: 600;
  color: var(--primary-text);
  background: var(--primary-soft);
}

.title-bold {
  font-size: 15px;
  font-weight: 700;
  color: var(--text-main);
  letter-spacing: 0.3px;
}

.expire-tip {
  font-size: 12px;
  color: var(--text-secondary);
  font-variant-numeric: tabular-nums;
}

.tier-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
  align-items: stretch;
}

.tier-col {
  position: relative;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
  /* 顶部预留角标高度，三列内容始终对齐 */
  padding: 24px 7px 10px;
  border: 1px solid #eae4dc;
  border-radius: 10px;
  background-color: #ffffff;
  box-sizing: border-box;
}

/* 会员档用极浅暖底区分，不靠金色渐变 */
.tier-col-member {
  background: #fffcf6;
  border-color: #f0dcc0;
}

.tier-col-vip {
  background: #fffdf8;
  border-color: #eed9b0;
}

.tier-col.is-current {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 1px var(--primary-color);
}

/* 右上角状态角标 */
.tier-ribbon {
  position: absolute;
  top: 0;
  right: 0;
  padding: 2px 7px;
  border-radius: 0 9px 0 8px;
  font-size: 11px;
  font-weight: 600;
  line-height: 1.4;
  color: #ffffff;
  background: var(--primary-color);
}

.tier-ribbon.ribbon-hot {
  background: var(--warning-color);
}

.tier-name {
  font-size: 14px;
  font-weight: 700;
  color: var(--text-main);
  line-height: 1.3;
  white-space: nowrap;
}

.tier-sub {
  font-size: 11px;
  line-height: 1.5;
  padding: 0 6px;
  border-radius: 4px;
  font-weight: 600;
  color: var(--text-secondary);
  background: #f5f2ee;
  white-space: nowrap;
}

.tier-sub-accent {
  color: var(--warning-color);
  background: #faf0e2;
}

.tier-privilege {
  font-size: 12px;
  color: var(--text-secondary);
  line-height: 1.4;
  white-space: nowrap;
}

/* 价格靠底，保证三列的价格与按钮纵向对齐 */
.tier-price {
  margin-top: auto;
  padding-top: 4px;
  font-size: 17px;
  font-weight: 700;
  color: var(--text-main);
  line-height: 1.15;
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}

.tier-price.free-price {
  font-size: 15px;
  font-weight: 600;
  color: var(--text-secondary);
}

.price-currency {
  font-size: 12px;
  font-weight: 600;
  margin-right: 1px;
}

.price-unit {
  font-size: 11px;
  font-weight: 400;
  color: var(--text-secondary);
  margin-left: 1px;
}

.tier-btn {
  width: 100%;
  height: 32px;
  line-height: 31px;
  border-radius: 16px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  padding: 0 2px;
  overflow: hidden;
  text-overflow: ellipsis;
  border: none;
  background: var(--primary-gradient);
  color: #ffffff;
  white-space: nowrap;
  transition: opacity 0.2s ease, transform 0.2s ease;
  box-sizing: border-box;
}

.tier-btn:active {
  opacity: 0.88;
  transform: scale(0.98);
}

.tier-btn.current-btn {
  background-color: #f0eee9;
  background-image: none;
  color: var(--text-secondary);
  border: 1px solid #e6e0d8;
  font-weight: 500;
  cursor: default;
}

/* 免费档非当前态：占住按钮位，保持三列高度一致 */
.tier-btn-ghost {
  display: block;
  width: 100%;
  height: 32px;
}

/* ---------- 3. 菜单 ---------- */
.menu-card {
  padding: 0 14px;
}

.menu-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 13px 0;
  border-bottom: 1px solid #f5f5f5;
  cursor: pointer;
  text-decoration: none;
  color: inherit;
}

.menu-row:last-child {
  border-bottom: none;
}

.row-title {
  font-size: 14px;
  color: var(--text-main);
}

.row-title.text-danger {
  color: var(--primary-text);
}

.row-right {
  display: flex;
  align-items: center;
}

.sub-text {
  font-size: 13px;
  color: var(--text-secondary);
}

.phone-highlight {
  color: var(--male-color);
}

.arrow-icon {
  font-size: 16px;
  color: var(--text-light);
  line-height: 1;
}

/* ---------- 弹窗内部样式 ---------- */
.mock-dialog-box {
  padding: 16px;
  font-size: 13px;
  line-height: 1.6;
  color: var(--text-regular);
}

.delete-verify-box {
  padding: 14px 16px;
}

.delete-tip {
  font-size: 12px;
  color: var(--text-regular);
  margin-bottom: 12px;
}

.verify-input-row {
  display: flex;
  gap: 8px;
}

.verify-code-input {
  flex: 1;
  height: 36px;
  border: 1px solid #dddddd;
  border-radius: 4px;
  padding: 0 10px;
  font-size: 14px;
  outline: none;
}

.send-code-btn {
  width: 90px;
  height: 36px;
  background-color: #f5f5f5;
  border: 1px solid #dddddd;
  border-radius: 4px;
  font-size: 12px;
  color: var(--text-regular);
  cursor: pointer;
}

.edit-name-box {
  padding: 16px;
}

.app-input {
  width: 100%;
  height: 36px;
  border: 1px solid #dddddd;
  border-radius: 4px;
  padding: 0 10px;
  font-size: 14px;
  outline: none;
}
</style>
