import { ref } from 'vue'

/**
 * 列表拖拽排序（鼠标 + 触摸双模式）
 *
 * 设计：只负责「索引状态 + 数组重排」，不感知具体业务与样式，
 * 由使用方通过 data-drag-index 标记可拖拽元素即可。
 *
 * @param {import('vue').Ref<Array>} items 需要排序的数组（原地重排）
 * @param {Object} [options]
 * @param {number} [options.longPressDelay=220] 触摸长按触发拖拽的时长（ms）
 * @returns 拖拽状态与事件处理器
 */
export function useDragSort(items, { longPressDelay = 220 } = {}) {
  const draggingIndex = ref(-1)
  const overIndex = ref(-1)
  const isDragging = ref(false)

  // 触摸按下时的起点与长按计时器
  let pressTimer = null
  let startX = 0
  let startY = 0
  let touchStartIndex = -1

  const reset = () => {
    clearTimeout(pressTimer)
    pressTimer = null
    draggingIndex.value = -1
    overIndex.value = -1
    isDragging.value = false
    touchStartIndex = -1
  }

  const reorder = (from, to) => {
    const list = items.value
    if (from === to) return
    if (from < 0 || to < 0 || from >= list.length || to >= list.length) return
    const [moved] = list.splice(from, 1)
    list.splice(to, 0, moved)
  }

  // 根据屏幕坐标定位当前悬停的图片索引
  const indexFromPoint = (x, y) => {
    const el = document.elementFromPoint(x, y)
    if (!el) return -1
    const node = el.closest('[data-drag-index]')
    if (!node) return -1
    const idx = Number(node.dataset.dragIndex)
    return Number.isNaN(idx) ? -1 : idx
  }

  /* ---------- 鼠标（桌面端） ---------- */

  const onDragStart = (index, event) => {
    draggingIndex.value = index
    isDragging.value = true
    if (event?.dataTransfer) {
      event.dataTransfer.effectAllowed = 'move'
      // Firefox 需要写入数据才会触发 dragstart 后续事件
      event.dataTransfer.setData('text/plain', String(index))
    }
  }

  const onDragOver = (index, event) => {
    if (!isDragging.value) return
    event?.preventDefault()
    if (event?.dataTransfer) event.dataTransfer.dropEffect = 'move'
    if (overIndex.value !== index) overIndex.value = index
  }

  const onDrop = (index, event) => {
    event?.preventDefault()
    if (!isDragging.value) return
    reorder(draggingIndex.value, index)
    reset()
  }

  const onDragEnd = () => reset()

  /* ---------- 触摸（移动端） ---------- */

  const onTouchStart = (index, event) => {
    const touch = event.touches?.[0]
    if (!touch) return
    touchStartIndex = index
    startX = touch.clientX
    startY = touch.clientY
    clearTimeout(pressTimer)
    pressTimer = setTimeout(() => {
      draggingIndex.value = index
      overIndex.value = index
      isDragging.value = true
      if (navigator.vibrate) navigator.vibrate(10)
    }, longPressDelay)
  }

  const onTouchMove = (index, event) => {
    const touch = event.touches?.[0]
    if (!touch) return

    // 长按未触发前发生位移，视为列表滚动，取消拖拽
    if (!isDragging.value) {
      const dx = Math.abs(touch.clientX - startX)
      const dy = Math.abs(touch.clientY - startY)
      if (dx > 10 || dy > 10) {
        clearTimeout(pressTimer)
        pressTimer = null
        touchStartIndex = -1
      }
      return
    }

    // 拖拽中阻止页面滚动
    event.preventDefault()
    const target = indexFromPoint(touch.clientX, touch.clientY)
    if (target >= 0 && target !== overIndex.value) {
      overIndex.value = target
    }
  }

  const onTouchEnd = () => {
    if (isDragging.value) {
      const from = draggingIndex.value
      const to = overIndex.value
      if (from >= 0 && to >= 0) reorder(from, to)
    }
    reset()
  }

  return {
    draggingIndex,
    overIndex,
    isDragging,
    onDragStart,
    onDragOver,
    onDrop,
    onDragEnd,
    onTouchStart,
    onTouchMove,
    onTouchEnd
  }
}
