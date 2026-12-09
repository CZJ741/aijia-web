// app.js
const api = require('./utils/api');

App({
  onLaunch() {
    // 检查并静默恢复登录状态
    this.checkLoginStatus();
  },

  async checkLoginStatus() {
    const userInfo = wx.getStorageSync('userInfo');
    const userId = wx.getStorageSync('userId');
    const token = wx.getStorageSync('token');
    if (userInfo && userId && token) {
      this.globalData.userInfo = userInfo;
      this.globalData.isLoggedIn = true;
      this.globalData.userId = userId;
      return;
    }

    // 通过微信 wx.login 换取 openid：已绑定过则静默恢复登录并拿到 Token
    try {
      const loginRes = await new Promise((resolve) => wx.login({ success: resolve, fail: () => resolve({}) }));
      if (loginRes.code) {
        const res = await api.wxLogin(loginRes.code);
        if (res.code === 0 && res.data && res.data.user && res.data.token) {
          const u = res.data.user;
          wx.setStorageSync('userInfo', u);
          wx.setStorageSync('userId', String(u.id));
          wx.setStorageSync('token', res.data.token);
          this.globalData.userInfo = u;
          this.globalData.isLoggedIn = true;
          this.globalData.userId = String(u.id);
          return;
        }
      }
    } catch (e) {
      console.warn('静默自动登录检查跳过:', e);
    }

    // 兼容期：旧版本缓存了用户信息但还没有 Token，先沿用本地缓存（服务端兼容开关打开时可用）
    if (userInfo && userId) {
      this.globalData.userInfo = userInfo;
      this.globalData.isLoggedIn = true;
      this.globalData.userId = userId;
    }
  },

  globalData: {
    userInfo: null,
    userId: null,
    isLoggedIn: false,
    membershipTypes: {
      free: { name: '普通用户', monthlyLimit: 10 },
      member: { name: '会员', monthlyLimit: 30 },
      vip: { name: '大会员', monthlyLimit: 999 }
    },
    membershipPrices: {
      member: 99,
      vip: 999
    }
  }
});
