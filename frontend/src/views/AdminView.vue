<script setup>
import { onMounted, ref } from 'vue'
import client from '../api/client'
import { useToast } from '../composables/useToast'

const users = ref([])
const roles = ref([])
const toast = useToast()
const form = ref({ username: '', full_name: '', password: '', roles: [] })
const roleForm = ref({ name: '', description: '' })
const editingRoleId = ref(null)
const editRoleForm = ref({ name: '', description: '' })
const editingUserId = ref(null)
const editUserForm = ref({ full_name: '', password: '', roles: [] })
const message = ref('')
const error = ref('')
const isCreatingRole = ref(false)
const isUpdatingRole = ref(false)
const isCreatingUser = ref(false)
const isUpdatingUser = ref(false)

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
  isCreatingUser.value = true
  try {
    await client.post('/api/v1/admin/users', form.value)
    form.value = { username: '', full_name: '', password: '', roles: [] }
    message.value = '用户创建成功'
    toast.success('用户创建成功')
    await load()
  } catch (err) {
    error.value = err?.response?.data?.detail || '创建失败'
    toast.error(error.value)
  } finally {
    isCreatingUser.value = false
  }
}

function startEditUser(user) {
  editingUserId.value = user.id
  editUserForm.value = { full_name: user.full_name, password: '', roles: [...user.roles] }
}

function cancelEditUser() {
  editingUserId.value = null
  editUserForm.value = { full_name: '', password: '', roles: [] }
}

async function updateUser() {
  error.value = ''
  message.value = ''
  isUpdatingUser.value = true
  try {
    await client.put('/api/v1/admin/users/' + editingUserId.value, editUserForm.value)
    message.value = '用户更新成功'
    toast.success('用户更新成功')
    cancelEditUser()
    await load()
  } catch (err) {
    error.value = err?.response?.data?.detail || '更新用户失败'
    toast.error(error.value)
  } finally {
    isUpdatingUser.value = false
  }
}

async function deleteUser(id) {
  error.value = ''
  message.value = ''
  if (!window.confirm('确认删除该用户？')) {
    return
  }
  try {
    await client.delete('/api/v1/admin/users/' + id)
    message.value = '用户已删除'
    toast.success('用户已删除')
    if (editingUserId.value === id) {
      cancelEditUser()
    }
    await load()
  } catch (err) {
    error.value = err?.response?.data?.detail || '删除用户失败'
    toast.error(error.value)
  }
}

async function createRole() {
  error.value = ''
  message.value = ''
  isCreatingRole.value = true
  try {
    await client.post('/api/v1/admin/roles', roleForm.value)
    roleForm.value = { name: '', description: '' }
    message.value = '角色创建成功'
    toast.success('角色创建成功')
    await load()
  } catch (err) {
    error.value = err?.response?.data?.detail || '创建角色失败'
    toast.error(error.value)
  } finally {
    isCreatingRole.value = false
  }
}

async function deleteRole(id) {
  error.value = ''
  message.value = ''
  if (!window.confirm('确认删除该角色？')) {
    return
  }
  try {
    await client.delete('/api/v1/admin/roles/' + id)
    message.value = '角色已删除'
    toast.success('角色已删除')
    await load()
  } catch (err) {
    error.value = err?.response?.data?.detail || '删除角色失败'
    toast.error(error.value)
  }
}

function startEditRole(role) {
  editingRoleId.value = role.id
  editRoleForm.value = { name: role.name, description: role.description || '' }
}

function cancelEditRole() {
  editingRoleId.value = null
  editRoleForm.value = { name: '', description: '' }
}

async function updateRole() {
  error.value = ''
  message.value = ''
  isUpdatingRole.value = true
  try {
    await client.put('/api/v1/admin/roles/' + editingRoleId.value, editRoleForm.value)
    message.value = '角色更新成功'
    toast.success('角色更新成功')
    cancelEditRole()
    await load()
  } catch (err) {
    error.value = err?.response?.data?.detail || '更新角色失败'
    toast.error(error.value)
  } finally {
    isUpdatingRole.value = false
  }
}

function toggleCreateRole(roleName) {
  if (form.value.roles.includes(roleName)) {
    form.value.roles = form.value.roles.filter((r) => r !== roleName)
  } else {
    form.value.roles.push(roleName)
  }
}

function toggleEditRole(roleName) {
  if (editUserForm.value.roles.includes(roleName)) {
    editUserForm.value.roles = editUserForm.value.roles.filter((r) => r !== roleName)
  } else {
    editUserForm.value.roles.push(roleName)
  }
}

onMounted(load)
</script>

<template>
  <section class="card">
    <h3>创建角色</h3>
    <div class="grid">
      <input v-model="roleForm.name" placeholder="角色名" />
      <input v-model="roleForm.description" placeholder="描述" />
    </div>
    <button class="btn" style="margin-top: 10px" :disabled="isCreatingRole" @click="createRole">{{ isCreatingRole ? '提交中...' : '创建角色' }}</button>
  </section>

  <section class="card" v-if="editingRoleId">
    <h3>编辑角色 #{{ editingRoleId }}</h3>
    <div class="grid">
      <input v-model="editRoleForm.name" placeholder="角色名" />
      <input v-model="editRoleForm.description" placeholder="描述" />
    </div>
    <div style="margin-top: 10px; display: flex; gap: 8px;">
      <button class="btn" :disabled="isUpdatingRole" @click="updateRole">{{ isUpdatingRole ? '提交中...' : '保存修改' }}</button>
      <button class="btn secondary" :disabled="isUpdatingRole" @click="cancelEditRole">取消</button>
    </div>
  </section>

  <section class="card">
    <h3>角色列表</h3>
    <table class="table">
      <thead><tr><th>ID</th><th>角色</th><th>描述</th><th>操作</th></tr></thead>
      <tbody>
        <tr v-for="r in roles" :key="r.id">
          <td>{{ r.id }}</td>
          <td>{{ r.name }}</td>
          <td>{{ r.description }}</td>
          <td>
            <div style="display: flex; gap: 6px;">
              <button class="btn secondary" @click="startEditRole(r)">编辑</button>
              <button class="btn danger" @click="deleteRole(r.id)">删除</button>
            </div>
          </td>
        </tr>
      </tbody>
    </table>
  </section>

  <section class="card">
    <h3>创建账号</h3>
    <div class="grid">
      <input v-model="form.username" placeholder="账号" />
      <input v-model="form.full_name" placeholder="姓名" />
      <input type="password" v-model="form.password" placeholder="密码" />
      <div>
        <span v-for="r in roles" :key="r.name" style="margin-right: 8px;">
          <label><input type="checkbox" :checked="form.roles.includes(r.name)" @change="toggleCreateRole(r.name)" /> {{ r.name }}</label>
        </span>
      </div>
    </div>
    <button class="btn" style="margin-top: 10px" :disabled="isCreatingUser" @click="createUser">{{ isCreatingUser ? '提交中...' : '创建用户' }}</button>
    <div class="error" v-if="error">{{ error }}</div>
    <div class="success" v-if="message">{{ message }}</div>
  </section>

  <section class="card" v-if="editingUserId">
    <h3>编辑用户 #{{ editingUserId }}</h3>
    <div class="grid">
      <input v-model="editUserForm.full_name" placeholder="姓名" />
      <input type="password" v-model="editUserForm.password" placeholder="新密码(可空)" />
      <div>
        <span v-for="r in roles" :key="r.name" style="margin-right: 8px;">
          <label><input type="checkbox" :checked="editUserForm.roles.includes(r.name)" @change="toggleEditRole(r.name)" /> {{ r.name }}</label>
        </span>
      </div>
    </div>
    <div style="margin-top: 10px; display: flex; gap: 8px;">
      <button class="btn" :disabled="isUpdatingUser" @click="updateUser">{{ isUpdatingUser ? '提交中...' : '保存修改' }}</button>
      <button class="btn secondary" :disabled="isUpdatingUser" @click="cancelEditUser">取消</button>
    </div>
  </section>

  <section class="card">
    <h3>用户列表</h3>
    <table class="table">
      <thead><tr><th>ID</th><th>账号</th><th>姓名</th><th>角色</th><th>操作</th></tr></thead>
      <tbody>
        <tr v-for="u in users" :key="u.id">
          <td>{{ u.id }}</td>
          <td>{{ u.username }}</td>
          <td>{{ u.full_name }}</td>
          <td>{{ u.roles.join(', ') }}</td>
          <td>
            <div style="display: flex; gap: 6px;">
              <button class="btn secondary" @click="startEditUser(u)">编辑</button>
              <button class="btn danger" @click="deleteUser(u.id)">删除</button>
            </div>
          </td>
        </tr>
      </tbody>
    </table>
  </section>
</template>
