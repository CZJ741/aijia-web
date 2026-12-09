import axios from 'axios'
import { showToast } from 'vant'

const request = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: 15000
})

const isLogoutRequest = (error) => (error.config?.url || '').includes('/auth/logout')

// 请求拦截器
request.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('hg_user_token')
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`
    }
    // 标识 H5 客户端，后端据此对 H5 启用工作城市必填校验（小程序端不受影响）
    config.headers['X-Client'] = 'h5'
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器
request.interceptors.response.use(
  (response) => {
    const res = response.data
    // 如果返回的是二进制或无 code 包装
    if (res && typeof res.code === 'undefined') {
      return res
    }
    if (res.code === 0) {
      return res.data
    }
    // 业务错误
    const msg = res.msg || res.message || '请求失败'
    showToast({
      message: msg,
      type: 'fail'
    })
    return Promise.reject(new Error(msg))
  },
  (error) => {
    if (error.response) {
      if (error.response.status === 401) {
        localStorage.removeItem('hg_user_token')
        localStorage.removeItem('hg_user_id')
        localStorage.removeItem('hg_user_info')
        // 退出登录本身可能因为凭证已失效而返回 401，此时不该提示“登录已过期”
        if (!isLogoutRequest(error)) {
          showToast('登录已过期，请重新登录')
        }
      } else {
        const msg = error.response.data?.msg || error.response.data?.message || `网络异常 (${error.response.status})`
        showToast(msg)
      }
    } else {
      showToast('网络连接失败，请检查网络')
    }
    return Promise.reject(error)
  }
)

export default request
