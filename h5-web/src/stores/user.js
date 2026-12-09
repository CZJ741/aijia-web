import { defineStore } from 'pinia'
import { getUserProfile } from '@/api/user'

export const useUserStore = defineStore('user', {
  state: () => ({
    token: localStorage.getItem('hg_user_token') || '',
    userId: localStorage.getItem('hg_user_id') || '',
    userInfo: JSON.parse(localStorage.getItem('hg_user_info') || 'null'),
    quota: {
      remaining: 0,
      monthlyAssigned: 0,
      monthlyLimit: 10,
      membershipType: 'free',
      expireAt: null,
      todayRemaining: 0,
      isVip: false
    },
    showAuthModal: false,
    showVerifyModal: false
  }),
  getters: {
    isLoggedIn: (state) => !!state.token,
    isMember: (state) => state.quota.membershipType === 'member' || state.quota.membershipType === 'vip',
    isVerified: (state) => !!state.userInfo?.isVerified,
    membershipLabel: (state) => {
      if (state.quota.membershipType === 'vip') return '大会员'
      if (state.quota.membershipType === 'member') return '年度会员'
      return '普通用户'
    }

  },
  actions: {
    setAuth(user, token) {
      if (!user || !token) return
      this.token = token
      this.userId = String(user.id || user.user_id)
      this.userInfo = user
      localStorage.setItem('hg_user_token', token)
      localStorage.setItem('hg_user_id', this.userId)
      localStorage.setItem('hg_user_info', JSON.stringify(user))
      this.fetchProfile()
    },
    logout() {
      this.token = ''
      this.userId = ''
      this.userInfo = null
      this.quota = {
        remaining: 0,
        monthlyAssigned: 0,
        monthlyLimit: 10,
        membershipType: 'free',
        expireAt: null,
        todayRemaining: 0,
        isVip: false
      }
      localStorage.removeItem('hg_user_token')
      localStorage.removeItem('hg_user_id')
      localStorage.removeItem('hg_user_info')
    },
    async fetchProfile() {
      if (!this.userId) return
      try {
        const res = await getUserProfile()
        if (res) {
          if (res.user) {
            this.userInfo = { ...this.userInfo, ...res.user }
            localStorage.setItem('hg_user_info', JSON.stringify(this.userInfo))
          }
          if (res.quota) {
            this.quota = {
              remaining: res.quota.remaining ?? res.quota.remaining_quota ?? 0,
              monthlyAssigned: res.quota.monthlyAssigned ?? res.quota.monthly_assigned ?? 0,
              monthlyLimit: res.quota.monthlyLimit ?? res.quota.monthly_limit ?? 10,
              membershipType: res.quota.membershipType ?? res.quota.membership_type ?? 'free',
              expireAt: res.user?.membershipExpire || res.quota.expire_at || null,
              todayRemaining: res.quota.todayRemaining ?? res.quota.today_remaining ?? 0,
              isVip: (res.quota.membershipType || res.quota.membership_type) === 'vip'
            }
          }
        }
      } catch (err) {
        console.error('Failed to fetch user profile:', err)
      }
    },
    decrementQuota() {
      if (this.quota.remaining > 0) {
        this.quota.remaining -= 1
      }
    },
    openAuthModal() {
      this.showAuthModal = true
    },
    closeAuthModal() {
      this.showAuthModal = false
    },
    openVerifyModal() {
      // 已认证用户不再进入任何认证界面
      if (this.isVerified) return false
      this.showVerifyModal = true
      return true
    },
    closeVerifyModal() {
      this.showVerifyModal = false
    }
  }
})
