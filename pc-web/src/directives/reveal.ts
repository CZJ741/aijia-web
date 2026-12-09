/**
 * v-reveal：IntersectionObserver 驱动的视口入场指令。
 * 一次性触发，离开视口后不重复；动态列表新增节点会自动注册。
 */
let observer: IntersectionObserver | null = null

function getObserver(): IntersectionObserver | null {
  if (typeof IntersectionObserver === 'undefined') return null
  if (!observer) {
    observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return
          const el = entry.target as HTMLElement
          const delay = Number(el.dataset.revealDelay || 0)
          if (delay > 0) el.style.transitionDelay = `${delay}ms`
          el.classList.add('is-visible')
          observer?.unobserve(el)
        })
      },
      { threshold: 0.08, rootMargin: '0px 0px -40px 0px' },
    )
  }
  return observer
}

export const reveal = {
  mounted(el: HTMLElement): void {
    const io = getObserver()
    if (!io) {
      el.classList.add('is-visible')
      return
    }
    io.observe(el)
  },
  unmounted(el: HTMLElement): void {
    observer?.unobserve(el)
    el.classList.remove('is-visible')
  },
}
