import { stableHash, avatarPalettes } from '@/styles/tokens'

/** 手机号脱敏：13812341234 -> 138****1234 */
export function maskPhone(phone: string): string {
  if (!phone || phone.length < 7) return phone || ''
  return `${phone.slice(0, 3)}****${phone.slice(-4)}`
}

/** 收入格式化：后端可能返回 20 或 20万 */
export function formatIncome(income: number | string | null | undefined): string {
  if (income === null || income === undefined || income === '') return ''
  const value = Number(income)
  if (Number.isNaN(value)) return String(income)
  if (value >= 10000) return `${(value / 10000).toFixed(value % 10000 === 0 ? 0 : 1)}万`
  return `${value}万`
}

export function relativeTime(value?: string | null): string {
  if (!value) return ''
  const time = new Date(value).getTime()
  if (Number.isNaN(time)) return ''
  const diff = Date.now() - time
  const minute = 60_000
  const hour = 60 * minute
  const day = 24 * hour
  if (diff < minute) return '刚刚'
  if (diff < hour) return `${Math.floor(diff / minute)} 分钟前`
  if (diff < day) return `${Math.floor(diff / hour)} 小时前`
  if (diff < 30 * day) return `${Math.floor(diff / day)} 天前`
  return new Date(time).toLocaleDateString('zh-CN')
}

/** 同一用户始终得到同一组低饱和渐变，保证头像确定性 */
export function avatarGradient(seed: string): { from: string; to: string } {
  const palette = avatarPalettes[stableHash(seed) % avatarPalettes.length]
  return { from: palette[0], to: palette[1] }
}

/** 由标识取首字，中文取第一个字，英文取首字母 */
export function initialsOf(name: string): string {
  const trimmed = name.trim()
  if (!trimmed) return '叙'
  return trimmed.charAt(0).toUpperCase()
}
