import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },
    {
      path: '/case/:id',
      name: 'case-detail',
      component: () => import('../views/CaseDetailView.vue'),
      props: true,
    },
    {
      path: '/spatiotemporal',
      name: 'spatiotemporal',
      component: () => import('../views/SpatioTemporalView.vue'),
    },
    {
      path: '/univariate',
      name: 'univariate',
      component: () => import('../views/UnivariateAnalysisView.vue'),
    },
    {
      path: '/multivariate',
      name: 'multivariate',
      component: () => import('../views/MultivariateAnalysisView.vue'),
    },
  ],
})

export default router
