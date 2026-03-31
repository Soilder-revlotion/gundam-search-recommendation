import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'Login',
      component: () => import('@/views/LoginView.vue'),
      meta: { requiresAuth: false },
    },
    {
      path: '/',
      name: 'Layout',
      component: () => import('@/views/LayoutView.vue'),
      meta: { requiresAuth: true },
      redirect: '/search',
      children: [
        {
          path: 'search',
          name: 'Search',
          component: () => import('@/views/SearchView.vue'),
        },
        {
          path: 'recommend',
          name: 'Recommend',
          component: () => import('@/views/RecommendView.vue'),
        },
        {
          path: 'logs',
          name: 'Logs',
          component: () => import('@/views/LogsView.vue'),
        },
        {
          path: 'notification',
          name: 'Notification',
          component: () => import('@/views/NotificationView.vue'),
        },
        {
          path: 'results',
          name: 'Results',
          component: () => import('@/views/ResultsView.vue'),
        },
      ],
    },
  ],
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()
  
  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    next('/login')
  } else if (to.path === '/login' && authStore.isAuthenticated) {
    next('/')
  } else {
    next()
  }
})

export default router
