import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import { bus, Events } from '@/utils/bus'

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    name: 'home',
    component: () => import('@/views/HomeView.vue'),
    meta: { title: '发现 · 爱家婚恋' },
  },
  {
    path: '/notice/:id',
    name: 'notice-detail',
    component: () => import('@/views/NoticeDetailView.vue'),
    meta: { title: '启事详情' },
  },
  {
    path: '/publish',
    name: 'publish',
    component: () => import('@/views/PublishView.vue'),
    meta: { title: '发布启事', requiresAuth: true },
  },
  {
    path: '/publish/:id',
    name: 'publish-edit',
    component: () => import('@/views/PublishView.vue'),
    meta: { title: '编辑启事', requiresAuth: true },
  },
  {
    path: '/me',
    name: 'profile',
    component: () => import('@/views/ProfileView.vue'),
    meta: { title: '个人中心', requiresAuth: true },
  },
  {
    path: '/wishes',
    name: 'wishes',
    component: () => import('@/views/WishesView.vue'),
    meta: { title: '我的心动', requiresAuth: true },
  },
  {
    path: '/verify',
    name: 'verify',
    component: () => import('@/views/VerifyView.vue'),
    meta: { title: '实名认证', requiresAuth: true },
  },
  {
    path: '/membership',
    name: 'membership',
    component: () => import('@/views/MembershipView.vue'),
    meta: { title: '会员 · 权益' },
  },
  {
    path: '/privacy',
    name: 'privacy',
    component: () => import('@/views/PrivacyView.vue'),
    meta: { title: '隐私与安全' },
  },
  { path: '/:pathMatch(.*)*', redirect: '/' },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) return savedPosition
    if (to.path !== from.path) return { top: 0 }
    return undefined
  },
})

router.beforeEach((to) => {
  if (to.meta.title) document.title = `${String(to.meta.title)} · 爱家婚恋`
  if (to.meta.requiresAuth) {
    const token = localStorage.getItem('hg_user_token')
    if (!token) {
      bus.emit(Events.AuthRequired, { intent: 'login' })
      return false
    }
  }
  return true
})

export default router
