<template>
  <div class="my-page">
    <!-- 1. 用户信息卡片 -->
    <div class="user-card app-card" :class="'tier-bg-' + currentTierType">
      <div class="user-profile-row" @click="handleProfileClick">
        <div class="avatar-wrap">
          <div class="avatar-circle">{{ avatarInitial }}</div>
          <div v-if="currentTierType === 'vip'" class="avatar-crown">👑</div>
        </div>

        <div class="user-info-text">
          <div class="user-name-row">
            <span class="user-display-name">{{ displayName }}</span>
            <span v-if="userStore.isLoggedIn" class="name-edit-icon">✎</span>
          </div>
          <div class="phone-sub-line">{{ displayPhone }}</div>
        </div>

        <div v-if="userStore.isLoggedIn" class="role-capsule-badge" :class="currentTierType">
          <span v-if="currentTierType === 'vip'" class="badge-icon">★</span>
          <span v-else-if="currentTierType === 'member'" class="badge-icon">✦</span>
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
        <span class="verify-icon">🛡️</span>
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
          <span class="arrow-right">›</span>
        </template>
        <span v-else class="verify-done-text">已认证</span>
      </div>
    </div>

    <!-- 2. 会员中心：三档并列（仅登录后展示） -->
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

      <div class="member-tiers-grid">
        <!-- 普通用户（免费） -->
        <div class="tier-box tier-free" :class="{ 'is-current': currentTierType === 'free' }">
          <div v-if="currentTierType === 'free'" class="ribbon-tag">当前</div>
          <div class="tier-header">
            <div class="tier-title">普通用户</div>
            <div class="tier-badge-pill">基础体验</div>
          </div>
          <div class="tier-privilege">每月 10 条</div>
          <div class="tier-price-row">
            <span class="price-val free-val">免费</span>
          </div>
          <button v-if="currentTierType === 'free'" class="tier-buy-btn current-btn" disabled>使用中</button>
          <div v-else class="tier-btn-placeholder"></div>
        </div>

        <!-- 会员（进阶） -->
        <div class="tier-box tier-member" :class="{ 'is-current': currentTierType === 'member' }">
          <div v-if="currentTierType === 'member'" class="ribbon-tag">当前</div>
          <div v-else class="ribbon-tag hot-tag">推荐</div>
          <div class="tier-header">
            <div class="tier-title">会员</div>
            <div class="tier-badge-pill member-pill">畅享精选</div>
          </div>
          <div class="tier-privilege">每月 30 条</div>
          <div class="tier-price-row">
            <span class="price-currency">¥</span>
            <span class="price-val">{{ memberPrice }}</span>
            <span class="price-unit">/年</span>
          </div>
          <button
            class="tier-buy-btn member-btn"
            :class="{ 'current-btn': currentTierType === 'member' }"
            :disabled="currentTierType === 'member'"
            @click="buyMembership('member')"
          >
            {{ currentTierType === 'member' ? '使用中' : '立即开通' }}
          </button>
        </div>

        <!-- 大会员（旗舰） -->
        <div class="tier-box tier-vip" :class="{ 'is-current': currentTierType === 'vip' }">
          <div v-if="currentTierType === 'vip'" class="ribbon-tag gold-ribbon">当前</div>
          <div v-else class="ribbon-tag vip-ribbon">尊贵特权</div>
          <div class="tier-header">
            <div class="tier-title vip-title">大会员</div>
            <div class="tier-badge-pill vip-pill">每日更新</div>
          </div>
          <div class="tier-privilege vip-privilege">每天 30 条</div>
          <div class="tier-price-row">
            <span class="price-currency vip-currency">¥</span>
            <span class="price-val vip-val">{{ vipPrice }}</span>
            <span class="price-unit vip-unit">/年</span>
          </div>
          <button
            class="tier-buy-btn vip-btn"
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
          <span class="arrow-right">›</span>
        </div>
      </div>

      <div v-if="userStore.isLoggedIn" class="menu-row" @click="handleLogout">
        <span class="row-title">退出登录</span>
        <div class="row-right">
          <span class="arrow-right">›</span>
        </div>
      </div>

      <div v-if="userStore.isLoggedIn" class="menu-row" @click="handleStartDeleteAccount">
        <span class="row-title text-danger">注销账号</span>
        <div class="row-right">
          <span class="arrow-right">›</span>
        </div>
      </div>
    </div>

    <!-- 网站 ICP 备案信息 -->
    <footer class="site-icp-footer">
      <a href="https://beian.miit.gov.cn/" target="_blank" rel="noopener noreferrer">
        鄂ICP备17003072号-17
      </a>
    </footer>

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
import { sendSms } from '@/api/auth'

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
  padding: 10px 12px 30px;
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
  top: -8px;
  right: -5px;
  font-size: 15px;
  line-height: 1;
  filter: drop-shadow(0 1px 2px rgba(0, 0, 0, 0.3));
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
  color: #222222;
  line-height: 1.3;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.name-edit-icon {
  font-size: 12px;
  color: #94a3b8;
  opacity: 0.8;
}

.phone-sub-line {
  font-size: 12px;
  color: #888888;
  margin-top: 4px;
  line-height: 1.3;
  font-variant-numeric: tabular-nums;
}

.role-capsule-badge {
  flex-shrink: 0;
  font-size: 11px;
  padding: 3px 9px;
  border-radius: 12px;
  font-weight: 500;
  background-color: #f1f5f9;
  color: #64748b;
  display: flex;
  align-items: center;
  gap: 3px;
}

.badge-icon {
  font-size: 11px;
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
  font-size: 11px;
  color: #888888;
  margin-top: 4px;
}

/* 实名认证卡片 */
.verify-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 16px;
  background: linear-gradient(135deg, #ffffff 0%, #f6fbf8 100%);
  border: 1px solid #d1fae5;
  cursor: pointer;
}

.verify-left {
  display: flex;
  align-items: center;
  gap: 12px;
  flex: 1;
}

.verify-icon {
  font-size: 26px;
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
  color: #1f2937;
}

.verify-status-badge {
  font-size: 11px;
  font-weight: 600;
  padding: 2px 7px;
  border-radius: 10px;
}

.verify-status-badge.verified {
  background: #dcfce7;
  color: #15803d;
  border: 1px solid #86efac;
}

.verify-status-badge.unverified {
  background: #fef3c7;
  color: #b45309;
  border: 1px solid #fde68a;
}

.verify-desc {
  font-size: 11px;
  color: #64748b;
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
  color: #94a3b8;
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

.title-bold {
  font-size: 15px;
  font-weight: 700;
  color: #222222;
  letter-spacing: 0.3px;
}

.header-sub-tag {
  font-size: 10px;
  padding: 1px 6px;
  border-radius: 8px;
  background: linear-gradient(135deg, #fff1f0 0%, #fee2e2 100%);
  color: #dc2626;
  font-weight: 500;
}

.expire-tip {
  font-size: 11px;
  color: #94a3b8;
  font-variant-numeric: tabular-nums;
}

.member-tiers-grid {
  display: grid;
  grid-template-columns: 1fr 1fr 1fr;
  gap: 8px;
}

.tier-box {
  border: 1px solid #edf2f7;
  border-radius: 9px;
  padding: 10px 6px 10px;
  text-align: center;
  position: relative;
  background-color: #ffffff;
  display: flex;
  flex-direction: column;
  min-height: 126px;
  transition: all 0.25s ease;
  box-sizing: border-box;
}

/* 普通卡片 */
.tier-box.tier-free {
  background: linear-gradient(180deg, #ffffff 0%, #f9fafb 100%);
  border-color: #e5e7eb;
}

/* 会员卡片：琥珀金精致轻奢 */
.tier-box.tier-member {
  background: linear-gradient(180deg, #fffbf4 0%, #fff7eb 100%);
  border-color: #fed7aa;
}

.tier-box.tier-member.is-current {
  border-color: #f59e0b;
  box-shadow: 0 0 0 1.5px #f59e0b, 0 3px 10px rgba(245, 158, 11, 0.15);
}

/* 大会员卡片：浅金尊贵质感（清爽不深沉） */
.tier-box.tier-vip {
  background: linear-gradient(180deg, #fffdf8 0%, #fef8eb 100%);
  border-color: #fde68a;
  box-shadow: 0 3px 10px rgba(245, 158, 11, 0.08);
}

.tier-box.tier-vip.is-current {
  border-color: #f59e0b;
  box-shadow: 0 0 0 1.5px #f59e0b, 0 4px 12px rgba(245, 158, 11, 0.18);
}

.ribbon-tag {
  position: absolute;
  top: 0;
  right: 0;
  background-color: #64748b;
  color: #ffffff;
  font-size: 9px;
  line-height: 1.4;
  padding: 1px 6px;
  border-radius: 0 8px 0 7px;
  font-weight: 500;
}

.ribbon-tag.hot-tag {
  background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
  box-shadow: 0 1px 3px rgba(217, 119, 6, 0.3);
}

.ribbon-tag.vip-ribbon {
  background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
  color: #ffffff;
}

.ribbon-tag.gold-ribbon {
  background: linear-gradient(135deg, #f59e0b 0%, #b45309 100%);
  color: #ffffff;
  font-weight: 700;
}

.tier-header {
  margin-bottom: 5px;
}

.tier-title {
  font-size: 13.5px;
  font-weight: 700;
  color: #334155;
  line-height: 1.3;
}

.tier-title.vip-title {
  color: #92400e;
}

.tier-badge-pill {
  display: inline-block;
  font-size: 9.5px;
  padding: 1px 5px;
  border-radius: 6px;
  background-color: #f1f5f9;
  color: #64748b;
  margin-top: 3px;
}

.tier-badge-pill.member-pill {
  background-color: #fef3c7;
  color: #b45309;
}

.tier-badge-pill.vip-pill {
  background-color: #fef3c7;
  color: #92400e;
}

.tier-privilege {
  font-size: 11px;
  color: #64748b;
  line-height: 1.3;
  margin-bottom: 7px;
  font-weight: 500;
}

.tier-privilege.vip-privilege {
  color: #b45309;
}

.tier-price-row {
  margin-bottom: 8px;
  display: flex;
  align-items: baseline;
  justify-content: center;
}

.price-currency {
  font-size: 11px;
  font-weight: 600;
  color: #b45309;
  margin-right: 1px;
}

.price-val {
  font-size: 15px;
  font-weight: 700;
  color: #b45309;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}

.price-val.free-val {
  color: #64748b;
  font-size: 13px;
  font-weight: 600;
}

.price-unit {
  font-size: 9.5px;
  font-weight: 400;
  color: #94a3b8;
}

.price-currency.vip-currency,
.price-val.vip-val {
  color: #b45309;
}

.price-unit.vip-unit {
  color: #94a3b8;
}

.tier-buy-btn {
  width: 100%;
  height: 26px;
  line-height: 25px;
  margin-top: auto;
  border-radius: 13px;
  font-size: 11px;
  font-weight: 600;
  cursor: pointer;
  padding: 0;
  border: none;
  transition: all 0.2s;
  box-sizing: border-box;
}

.tier-buy-btn.member-btn {
  background: linear-gradient(135deg, #fbb838 0%, #f59e0b 100%);
  color: #ffffff;
  box-shadow: 0 2px 6px rgba(245, 158, 11, 0.25);
}

.tier-buy-btn.member-btn:active {
  transform: scale(0.97);
}

.tier-buy-btn.vip-btn {
  background: linear-gradient(135deg, #fcd34d 0%, #f59e0b 100%);
  color: #78350f;
  box-shadow: 0 2px 6px rgba(245, 158, 11, 0.2);
}

.tier-buy-btn.vip-btn:active {
  transform: scale(0.97);
}

.tier-buy-btn.current-btn {
  background-color: #f1f5f9;
  color: #94a3b8;
  border: 1px solid #e2e8f0;
  box-shadow: none;
  cursor: default;
}

.tier-box.tier-vip .tier-buy-btn.current-btn {
  background-color: #fef3c7;
  color: #b45309;
  border: 1px solid #fde68a;
}

.tier-btn-placeholder {
  height: 26px;
  margin-top: auto;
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
  color: #333333;
}

.row-title.text-danger {
  color: #e74c3c;
}

.row-right {
  display: flex;
  align-items: center;
}

.sub-text {
  font-size: 13px;
  color: #999999;
}

.phone-highlight {
  color: #4a9fe0;
}

.arrow-right {
  font-size: 16px;
  color: #cccccc;
  line-height: 1;
}

/* ---------- 网站 ICP 备案信息 ---------- */
.site-icp-footer {
  text-align: center;
  padding: 18px 0 24px 0;
}

.site-icp-footer a {
  font-size: 12px;
  color: #999999;
  text-decoration: none;
  transition: color 0.2s ease;
}

.site-icp-footer a:hover,
.site-icp-footer a:active {
  color: #666666;
  text-decoration: underline;
}

/* ---------- 弹窗内部样式 ---------- */
.mock-dialog-box {
  padding: 16px;
  font-size: 13px;
  line-height: 1.6;
  color: #666666;
}

.delete-verify-box {
  padding: 14px 16px;
}

.delete-tip {
  font-size: 12px;
  color: #666666;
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
  color: #666666;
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
