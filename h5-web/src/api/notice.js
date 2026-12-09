import request from './request'

// 获取启事列表（为你推荐 assigned、我的启事 mine）
export function getNoticeList(params) {
  return request({
    url: '/notice/list',
    method: 'get',
    params
  })
}

// 上报一次公开浏览（无需登录；同一访客短时间内重复打开只计一次）
export function recordNoticeView(noticeId) {
  return request({
    url: '/notice/view',
    method: 'post',
    data: { noticeId }
  })
}

// 查看联系方式（消耗配额）
// 后端路由为 /notice/viewPhone（驼峰），请求体字段为 noticeId
export function viewPhone(noticeId) {
  return request({
    url: '/notice/viewPhone',
    method: 'post',
    data: { noticeId }
  })
}

// 发布新启事 (数据完全对齐后端 notice.py)
export function publishNotice(data) {
  return request({
    url: '/notice/publish',
    method: 'post',
    data
  })
}

// 修改启事（后端为 POST /notice/update/<id>，不支持 PUT /notice/<id>）
export function updateNotice(id, data) {
  return request({
    url: `/notice/update/${id}`,
    method: 'post',
    data
  })
}

// 删除启事（后端为 POST /notice/delete/<id>，不支持 DELETE /notice/<id>）
export function deleteNotice(id) {
  return request({
    url: `/notice/delete/${id}`,
    method: 'post'
  })
}

// 上传图片 (multipart/form-data)
export function uploadNoticeImage(file) {
  const formData = new FormData()
  formData.append('file', file)
  return request({
    url: '/notice/upload',
    method: 'post',
    data: formData,
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

// 举报启事（后端读取驼峰字段 noticeId，此处兼容调用方的下划线写法）
export function reportNotice(data) {
  return request({
    url: '/notice/report',
    method: 'post',
    data: {
      noticeId: data.notice_id ?? data.noticeId,
      reason: data.reason,
      description: data.description
    }
  })
}
