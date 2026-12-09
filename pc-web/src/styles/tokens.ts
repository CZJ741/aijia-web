/**
 * Design Token 的 TypeScript 输出。
 * 组件只允许消费这里的常量或 tokens.css 中的 CSS 变量，禁止散落魔法数值。
 */

export const spacing = {
  1: 4,
  2: 8,
  3: 12,
  4: 16,
  5: 20,
  6: 24,
  8: 32,
  10: 40,
  12: 48,
  16: 64,
  20: 80,
} as const

export const radius = {
  xs: 6,
  sm: 10,
  md: 14,
  lg: 20,
  xl: 28,
  full: 999,
} as const

export const duration = {
  micro: 180,
  base: 300,
  page: 450,
} as const

export const easing = {
  silk: 'cubic-bezier(0.22, 1, 0.36, 1)',
  soft: 'cubic-bezier(0.4, 0, 0.2, 1)',
} as const

export const fontSize = {
  xs: 12,
  sm: 13,
  base: 16,
  md: 18,
  lg: 20,
  xl: 24,
  '2xl': 30,
  '3xl': 38,
} as const

/** 断点：≥1440 宽屏 / 1024~1440 两栏 / 768~1024 单栏 / <768 移动 */
export const breakpoints = {
  sm: 640,
  md: 768,
  lg: 1024,
  xl: 1280,
  '2xl': 1440,
} as const

/** 确定性低饱和几何渐变头像：同一标识永远得到同一组颜色 */
export const avatarPalettes = [
  ['#D9263D', '#F2A0AC'],
  ['#B4802D', '#E4C58B'],
  ['#8E1B2E', '#E86E80'],
  ['#8F6327', '#D19C3E'],
  ['#A85462', '#E8B4BD'],
  ['#6C4B21', '#C9A87C'],
  ['#9C4A5A', '#DDA3AD'],
  ['#7A3F4B', '#C6909C'],
] as const

/** 由字符串生成稳定 hash，用于头像配色与噪点位置 */
export function stableHash(value: string): number {
  let hash = 0
  for (let i = 0; i < value.length; i += 1) {
    hash = (hash << 5) - hash + value.charCodeAt(i)
    hash |= 0
  }
  return Math.abs(hash)
}
