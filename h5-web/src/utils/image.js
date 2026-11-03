/**
 * 格式化图片 URL 工具函数
 * 处理图片路径，确保在开发环境 (Vite 代理) 和生产环境下均能正常加载
 */
export const formatImageUrl = (value) => {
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

  // 匹配 /uploads/... 或 /api/uploads/... 统一走代理 /uploads/ 或完整可用路径
  if (/^\/?(?:api\/)?uploads\//.test(pathname)) {
    const filename = pathname.replace(/^\/?(?:api\/)?uploads\//, '')
    return '/uploads/' + filename + suffix
  }

  return url
}

export const formatImageList = (images) => {
  if (!Array.isArray(images)) return []
  return images.map(formatImageUrl).filter(Boolean)
}
