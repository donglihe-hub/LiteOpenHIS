<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from './stores/auth'
import ToastStack from './components/ToastStack.vue'

const auth = useAuthStore()
const router = useRouter()

const navLinks = computed(() => {
  const links = [{ path: '/patients', label: '患者管理' }]
  if (auth.roles.includes('doctor') || auth.roles.includes('admin')) {
    links.push({ path: '/visits', label: '挂号管理' })
    links.push({ path: '/doctor', label: '医生工作台' })
  }
  if (auth.roles.includes('cashier') || auth.roles.includes('admin')) {
    links.push({ path: '/billing', label: '收费台' })
  }
  if (auth.roles.includes('admin')) {
    links.push({ path: '/admin', label: '系统管理' })
  }
  return links
})

function logout() {
  auth.logout()
  router.push('/login')
}
</script>

<template>
  <div class="layout">
    <header class="topbar">
      <div class="brand">LiteHIS 门诊闭环系统</div>
      <div v-if="auth.isLoggedIn" class="userbox">
        <span>{{ auth.username }}（{{ auth.roles.join('/') }}）</span>
        <button class="btn secondary" @click="logout">退出</button>
      </div>
    </header>

    <div class="container" v-if="auth.isLoggedIn">
      <aside class="sidebar">
        <RouterLink v-for="link in navLinks" :key="link.path" :to="link.path" class="nav-link">
          {{ link.label }}
        </RouterLink>
      </aside>
      <main class="content">
        <RouterView />
      </main>
    </div>

    <main class="content login-content" v-else>
      <RouterView />
    </main>
  </div>
  <ToastStack />
</template>
