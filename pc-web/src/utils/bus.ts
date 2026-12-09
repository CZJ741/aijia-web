/** 轻量事件总线：解耦网络层与 UI 层，避免 store 循环依赖 */
type BusHandler<T = unknown> = (payload: T) => void

const listeners = new Map<string, Set<BusHandler>>()

export const bus = {
  on<T = unknown>(event: string, handler: BusHandler<T>): () => void {
    if (!listeners.has(event)) listeners.set(event, new Set())
    listeners.get(event)!.add(handler as BusHandler)
    return () => bus.off(event, handler)
  },

  off<T = unknown>(event: string, handler: BusHandler<T>): void {
    listeners.get(event)?.delete(handler as BusHandler)
  },

  emit<T = unknown>(event: string, payload?: T): void {
    listeners.get(event)?.forEach((handler) => handler(payload))
  },
}

export const Events = {
  Toast: 'hg:toast',
  Unauthorized: 'hg:unauthorized',
  AuthRequired: 'hg:auth-required',
  CommandPalette: 'hg:command-palette',
} as const
