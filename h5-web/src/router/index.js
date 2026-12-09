import { createRouter, createWebHashHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const routes = [
  {
    path: '/',
    redirect: '/notice'
  },
  {
    path: '/notice',
    name: 'Notice',
    component: () => import('@/views/notice/Index.vue'),
    meta: { title: '婚恋信息', showTab: true }
  },
  {
    path: '/wish',
    name: 'Wish',
    component: () => import('@/views/wish/Index.vue'),
    meta: { title: '我的心动', showTab: true }
  },
  {
    path: '/publish',
    name: 'Publish',
    component: () => import('@/views/publish/Index.vue'),
    meta: { title: '我的发布', showTab: true, requiresAuth: true }
  },
  {
    path: '/publish/edit',
    name: 'PublishEdit',
    component: () => import('@/views/publish/Edit.vue'),
    meta: { title: '编辑启事', showTab: false, requiresAuth: true }
  },
  {
    path: '/my',
    name: 'My',
    component: () => import('@/views/my/Index.vue'),
    meta: { title: '会员中心', showTab: true }
  },
  {
    path: '/privacy',
    name: 'Privacy',
    component: () => import('@/views/privacy/Index.vue'),
    meta: { title: '用户隐私协议', showTab: false }
  }

]

const router = createRouter({
  history: createWebHashHistory(),
  routes,
  // 页面切换回到顶部；浏览器前进/后退时保留原位置
  scrollBehavior(to, from, savedPosition) {
    return savedPosition || { top: 0 }
  }
})

router.beforeEach((to, from, next) => {
  if (to.meta.title) {
    document.title = to.meta.title
  }

  const userStore = useUserStore()
  if (to.meta.requiresAuth && !userStore.isLoggedIn) {
    userStore.openAuthModal()
    next(false)
    return
  }
  next()
})

export default router
