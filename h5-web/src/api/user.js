import request from './request'

// 获取个人资料与配额
export function getUserProfile() {
  return request({
    url: '/user/profile',
    method: 'get'
  })
}

// 修改个人资料（如姓名）
export function updateUserProfile(data) {
  return request({
    url: '/user/profile',
    method: 'post',
    data
  })
}

// 获取当前用户发布的启事列表
export function getUserNotices() {
  return request({
    url: '/user/notices',
    method: 'get'
  })
}

// 获取当前用户的意愿/心动启事列表
export function getUserWishes() {
  return request({
    url: '/user/wishes',
    method: 'get'
  })
}

// 加入或移出意愿列表
export function toggleWish(noticeId) {
  return request({
    url: '/user/wish/toggle',
    method: 'post',
    data: { noticeId }
  })
}

// 快速获取已加入意愿的启事 ID 列表
export function getMyWishIds() {
  return request({
    url: '/user/wish/ids',
    method: 'get'
  })
}

// 屏蔽用户
// 后端 routes/user.py 读取的字段名是驼峰 targetUserId / noticeId，
// 此前这里发的是下划线 target_user_id，导致后端恒取不到值而返回 400。
// noticeId 作为兜底传入：当启事未带 userId 时，后端可自行从启事反查目标用户。
export function blockUser(targetUserId, noticeId) {
  const data = { targetUserId }
  if (noticeId !== undefined && noticeId !== null && noticeId !== '') {
    data.noticeId = noticeId
  }
  return request({
    url: '/user/block',
    method: 'post',
    data
  })
}

// 注销账号（需发送短信验证码，后端路由为 POST /user/deleteAccount）
export function deleteAccount(code) {
  return request({
    url: '/user/deleteAccount',
    method: 'post',
    data: { code }
  })
}

// 提交实名认证（二要素核验）
export function submitVerification(data) {
  return request({
    url: '/user/verify',
    method: 'post',
    data
  })
}

// 获取实名认证状态
export function getVerificationStatus() {
  return request({
    url: '/user/verify/status',
    method: 'get'
  })
}

