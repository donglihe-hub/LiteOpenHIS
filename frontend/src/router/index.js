import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

import LoginView from '../views/LoginView.vue'
import PatientsView from '../views/PatientsView.vue'
import VisitsView from '../views/VisitsView.vue'
import DoctorView from '../views/DoctorView.vue'
import BillingView from '../views/BillingView.vue'
import AdminView from '../views/AdminView.vue'

const routes = [
  { path: '/login', component: LoginView },
  { path: '/', redirect: '/patients' },
  { path: '/patients', component: PatientsView, meta: { roles: ['doctor', 'cashier', 'admin'] } },
  { path: '/visits', component: VisitsView, meta: { roles: ['doctor', 'admin'] } },
  { path: '/doctor', component: DoctorView, meta: { roles: ['doctor', 'admin'] } },
  { path: '/billing', component: BillingView, meta: { roles: ['cashier', 'admin'] } },
  { path: '/admin', component: AdminView, meta: { roles: ['admin'] } }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to) => {
  const auth = useAuthStore()
  if (to.path !== '/login' && !auth.isLoggedIn) {
    return '/login'
  }
  if (to.path === '/login' && auth.isLoggedIn) {
    return '/patients'
  }
  const allowedRoles = to.meta.roles || []
  if (allowedRoles.length > 0 && !allowedRoles.some((role) => auth.roles.includes(role))) {
    return '/patients'
  }
  return true
})

export default router
