<script setup>
import { onMounted, ref } from 'vue'
import client from '../api/client'

const users = ref([])
const roles = ref([])
const form = ref({ username: '', full_name: '', password: '', roles: [] })
const message = ref('')
const error = ref('')

async function load() {
  const [userRes, roleRes] = await Promise.all([
    client.get('/api/v1/admin/users'),
    client.get('/api/v1/admin/roles')
  ])
  users.value = userRes.data
  roles.value = roleRes.data
}

async function createUser() {
  error.value = ''
  message.value = ''
  try {
    await client.post('/api/v1/admin/users', form.value)
    form.value = { username: '', full_name: '', password: '', roles: [] }
    message.value = '用户创建成功'
    await load()
  } catch (err) {
    error.value = err?.response?.data?.detail || '创建失败'
  }
}

function toggleRole(roleName) {
  if (form.value.roles.includes(roleName)) {
    form.value.roles = form.value.roles.filter((r) => r !== roleName)
  } else {
    form.value.roles.push(roleName)
  }
}

onMounted(load)
</script>

<template>
  <section class="card">
    <h3>创建账号</h3>
    <div class="grid">
      <input v-model="form.username" placeholder="账号" />
      <input v-model="form.full_name" placeholder="姓名" />
      <input type="password" v-model="form.password" placeholder="密码" />
      <div>
        <span v-for="r in roles" :key="r.name" style="margin-right: 8px;">
          <label><input type="checkbox" :checked="form.roles.includes(r.name)" @change="toggleRole(r.name)" /> {{ r.name }}</label>
        </span>
      </div>
    </div>
    <button class="btn" style="margin-top: 10px" @click="createUser">创建用户</button>
    <div class="error" v-if="error">{{ error }}</div>
    <div class="success" v-if="message">{{ message }}</div>
  </section>

  <section class="card">
    <h3>用户列表</h3>
    <table class="table">
      <thead><tr><th>ID</th><th>账号</th><th>姓名</th><th>角色</th></tr></thead>
      <tbody>
        <tr v-for="u in users" :key="u.id">
          <td>{{ u.id }}</td>
          <td>{{ u.username }}</td>
          <td>{{ u.full_name }}</td>
          <td>{{ u.roles.join(', ') }}</td>
        </tr>
      </tbody>
    </table>
  </section>
</template>
