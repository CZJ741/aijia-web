import axios from 'axios'
import { showToast } from 'vant'

const request = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: 15000
})

// 请求拦截器
request.interceptors.request.use(
  (config) => {
    const userId = localStorage.getItem('hg_user_id')
    if (userId) {
      config.headers['X-User-Id'] = userId
    }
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
        localStorage.removeItem('hg_user_id')
        localStorage.removeItem('hg_user_info')
        showToast('登录已过期，请重新登录')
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
