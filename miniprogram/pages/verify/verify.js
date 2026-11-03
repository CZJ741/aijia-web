// pages/verify/verify.js
const api = require('../../utils/api');

Page({
  data: {
    isVerified: false,
    realName: '',
    idCardNo: '',
    idCardNameMasked: '',
    idCardNoMasked: '',
    verifiedAt: '',
    agreePrivacy: false,
    loading: false
  },

  onShow() {
    this.checkVerifyStatus();
  },

  async checkVerifyStatus() {
    try {
      wx.showLoading({ title: '加载中...', mask: true });
      const res = await api.getVerificationStatus();
      wx.hideLoading();

      if (res.code === 0 && res.data) {
        let vAt = res.data.verifiedAt || '';
        if (vAt && vAt.includes('T')) {
          vAt = vAt.split('T')[0];
        }
        this.setData({
          isVerified: !!res.data.isVerified,
          idCardNameMasked: res.data.idCardNameMasked || '',
          idCardNoMasked: res.data.idCardNoMasked || '',
          verifiedAt: vAt
        });
      }
    } catch (e) {
      wx.hideLoading();
    }
  },

  onRealNameInput(e) {
    this.setData({ realName: (e.detail.value || '').trim() });
  },

  onIdCardInput(e) {
    this.setData({ idCardNo: (e.detail.value || '').trim() });
  },

  onToggleAgree() {
    this.setData({ agreePrivacy: !this.data.agreePrivacy });
  },

  onOpenPrivacy() {
    wx.navigateTo({
      url: '/pages/privacy/privacy'
    });
  },

  onGoBack() {
    wx.navigateBack({
      fail: () => {
        wx.switchTab({ url: '/pages/my/my' });
      }
    });
  },

  async onSubmitVerify() {
    if (this.data.isVerified) {
      wx.showToast({ title: '您已完成实名认证，无需重复提交', icon: 'none' });
      return;
    }
    const { realName, idCardNo, agreePrivacy } = this.data;

    if (!realName) {
      wx.showToast({ title: '请输入真实姓名', icon: 'none' });
      return;
    }
    if (!idCardNo || idCardNo.length !== 18) {
      wx.showToast({ title: '请输入18位有效身份证号', icon: 'none' });
      return;
    }
    if (!agreePrivacy) {
      wx.showToast({ title: '请先同意实名授权与信息保护协议', icon: 'none' });
      return;
    }

    try {
      this.setData({ loading: true });
      wx.showLoading({ title: '正在核验身份...', mask: true });

      const res = await api.submitVerification({
        realName,
        idCardNo
      });

      wx.hideLoading();
      this.setData({ loading: false });

      if (res.code === 0) {
        wx.showModal({
          title: '实名认证成功',
          content: '您的真实身份已完成核验！名下发布的启事已点亮专属【已实名】权威标识。',
          showCancel: false,
          success: () => {
            this.checkVerifyStatus();
          }
        });
      } else {
        wx.showModal({
          title: '核验未通过',
          content: res.msg || '身份信息比对不一致，请核对姓名和身份证号码是否正确',
          showCancel: false
        });
      }
    } catch (err) {
      wx.hideLoading();
      this.setData({ loading: false });
      wx.showModal({
        title: '认证提示',
        content: (err && err.message) || '网络请求超时或服务繁忙，请稍后再试',
        showCancel: false
      });
    }
  }
});
