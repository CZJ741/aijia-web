/** 图片 URL 归一化：后端返回 /uploads/xxx.webp，开发与生产均走同域代理 */
export function formatImageUrl(value: unknown): string {
  if (typeof value !== 'string' || !value.trim()) return ''
  const url = value.trim()
  if (/^(?:https?:\/\/tmp\/|wxfile:)/i.test(url)) return ''

  let pathname = url
  let suffix = ''
  if (/^(?:https?:)?\/\//i.test(url)) {
    try {
      const parsed = new URL(url, window.location.origin)
      pathname = parsed.pathname
      suffix = parsed.search + parsed.hash
    } catch {
      return url
    }
  }

  if (/^\/?(?:api\/)?uploads\//.test(pathname)) {
    const filename = pathname.replace(/^\/?(?:api\/)?uploads\//, '')
    return `/uploads/${filename}${suffix}`
  }

  return url
}

export function formatImageList(images: unknown): string[] {
  if (!Array.isArray(images)) return []
  return images.map(formatImageUrl).filter(Boolean)
}
