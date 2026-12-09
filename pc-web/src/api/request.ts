import axios, { type AxiosError, type AxiosRequestConfig } from 'axios'
import { bus, Events } from '@/utils/bus'
import type { ToastKind } from '@/types'

const TOKEN_KEY = 'hg_user_token'

export const tokenStore = {
  get: () => localStorage.getItem(TOKEN_KEY),
  set: (token: string) => localStorage.setItem(TOKEN_KEY, token),
  clear: () => localStorage.removeItem(TOKEN_KEY),
}

/** 允许单个请求静默处理错误（例如表单行内校验） */
export interface RequestConfig extends AxiosRequestConfig {
  silent?: boolean
}

const http = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: 15000,
})

// 请求拦截：注入鉴权头。PC 端不发送 X-Client: h5（该标识仅 H5 端强制工作城市校验）
http.interceptors.request.use((config) => {
  const token = tokenStore.get()
  if (token) config.headers.set('Authorization', `Bearer ${token}`)
  return config
})

function notify(message: string, type: ToastKind = 'error'): void {
  bus.emit(Events.Toast, { message, type })
}

// 响应拦截：统一拆包、统一文案、401 自动登出
http.interceptors.response.use(
  (response) => {
    const body = response.data
    if (body && typeof body === 'object' && 'code' in body) {
      if (body.code === 0) return body.data as unknown
      const message = body.msg || '请求失败'
      if (!(response.config as RequestConfig).silent) notify(message)
      return Promise.reject(Object.assign(new Error(message), { code: body.code }))
    }
    return body
  },
  (error: AxiosError<{ msg?: string; message?: string; code?: number }>) => {
    const config = (error.config || {}) as RequestConfig
    const status = error.response?.status
    const url = config.url || ''
    const serverMessage = error.response?.data?.msg || error.response?.data?.message
    const message = serverMessage || (status ? `网络异常 (${status})` : '网络连接失败，请检查网络')

    if (status === 401) {
      tokenStore.clear()
      localStorage.removeItem('hg_user_info')
      // 退出登录本身可能凭证已失效，此时不重复提示
      if (!url.includes('/auth/logout')) {
        if (!config.silent) notify('登录已过期，请重新登录', 'warning')
        bus.emit(Events.Unauthorized)
      }
    } else if (!config.silent) {
      notify(message)
    }

    return Promise.reject(Object.assign(new Error(message), { status, code: error.response?.data?.code }))
  },
)

export function apiGet<T>(
  url: string,
  params?: Record<string, unknown>,
  config?: RequestConfig,
): Promise<T> {
  return http.get(url, { params, ...config }) as Promise<T>
}

export function apiPost<T>(url: string, data?: unknown, config?: RequestConfig): Promise<T> {
  return http.post(url, data, config) as Promise<T>
}

export function apiUpload<T>(url: string, formData: FormData, config?: RequestConfig): Promise<T> {
  return http.post(url, formData, {
    ...config,
    headers: { 'Content-Type': 'multipart/form-data', ...config?.headers },
  }) as Promise<T>
}

export default http
