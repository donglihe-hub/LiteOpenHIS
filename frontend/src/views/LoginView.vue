<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const router = useRouter()

const username = ref('admin')
const password = ref('admin123')
const error = ref('')

async function submit() {
  error.value = ''
  try {
    await auth.login(username.value, password.value)
    router.push('/patients')
  } catch (err) {
    error.value = err?.response?.data?.detail || '登录失败'
  }
}
</script>

<template>
  <section class="card" style="max-width: 420px; margin: 40px auto;">
    <h2>登录 LiteHIS</h2>
    <p>默认账号：admin/admin123，doctor1/doctor123，cashier1/cashier123</p>
    <div>
      <label>用户名</label>
      <input v-model="username" />
    </div>
    <div style="margin-top: 10px;">
      <label>密码</label>
      <input type="password" v-model="password" @keyup.enter="submit" />
    </div>
    <button class="btn" style="margin-top: 14px;" @click="submit">登录</button>
    <div v-if="error" class="error">{{ error }}</div>
  </section>
</template>
