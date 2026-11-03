import request from './request'

// 获取会员定价配置
export function getMembershipConfig() {
  return request({
    url: '/membership/config',
    method: 'get'
  })
}

// H5 创建微信支付订单（后端 h5-purchase 支持 type 或 membership_type）
export function createH5Order(data) {
  return request({
    url: '/membership/h5-purchase',
    method: 'post',
    data: {
      type: data.type || data.membership_type,
      membership_type: data.type || data.membership_type,
      redirect_url: data.redirect_url
    }
  })
}

// 检查订单支付状态（对齐后端 /membership/order/status）
export function checkOrderStatus(orderNo) {
  return request({
    url: '/membership/order/status',
    method: 'get',
    params: { orderNo }
  })
}

// 开发/测试环境下模拟支付成功
export function mockPaySuccess(orderNo) {
  return request({
    url: '/membership/mock-pay-success',
    method: 'post',
    data: { order_no: orderNo }
  })
}
