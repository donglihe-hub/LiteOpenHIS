<script setup>
import { onMounted, ref } from 'vue'
import client from '../api/client'
import { useAuthStore } from '../stores/auth'
import { useToast } from '../composables/useToast'

const auth = useAuthStore()
const toast = useToast()
const patients = ref([])
const error = ref('')
const success = ref('')
const form = ref({ mrn: '', full_name: '', gender: 'M', birth_date: '', phone: '' })
const editingId = ref(null)
const editForm = ref({ mrn: '', full_name: '', gender: 'M', birth_date: '', phone: '' })
const isCreating = ref(false)
const isUpdating = ref(false)

async function load() {
  try {
    const resp = await client.get('/api/v1/patients')
    patients.value = resp.data
  } catch (err) {
    error.value = err?.response?.data?.detail || '加载患者失败'
  }
}

async function createPatient() {
  error.value = ''
  success.value = ''
  isCreating.value = true
  try {
    await client.post('/api/v1/patients', form.value)
    form.value = { mrn: '', full_name: '', gender: 'M', birth_date: '', phone: '' }
    success.value = '患者建档成功'
    toast.success('患者建档成功')
    await load()
  } catch (err) {
    error.value = err?.response?.data?.detail || '保存失败'
    toast.error(error.value)
  } finally {
    isCreating.value = false
  }
}

function startEdit(patient) {
  editingId.value = patient.id
  editForm.value = {
    mrn: patient.mrn,
    full_name: patient.full_name,
    gender: patient.gender,
    birth_date: patient.birth_date,
    phone: patient.phone
  }
}

function cancelEdit() {
  editingId.value = null
  editForm.value = { mrn: '', full_name: '', gender: 'M', birth_date: '', phone: '' }
}

async function updatePatient() {
  error.value = ''
  success.value = ''
  isUpdating.value = true
  try {
    await client.put('/api/v1/patients/' + editingId.value, editForm.value)
    success.value = '患者信息已更新'
    toast.success('患者信息已更新')
    cancelEdit()
    await load()
  } catch (err) {
    error.value = err?.response?.data?.detail || '更新失败'
    toast.error(error.value)
  } finally {
    isUpdating.value = false
  }
}

async function deletePatient(patientId) {
  error.value = ''
  success.value = ''
  if (!window.confirm('确认删除该患者？')) {
    return
  }
  try {
    await client.delete('/api/v1/patients/' + patientId)
    success.value = '患者已删除'
    toast.success('患者已删除')
    if (editingId.value === patientId) {
      cancelEdit()
    }
    await load()
  } catch (err) {
    error.value = err?.response?.data?.detail || '删除失败'
    toast.error(error.value)
  }
}

onMounted(load)
</script>

<template>
  <section class="card" v-if="auth.roles.includes('doctor') || auth.roles.includes('admin')">
    <h3>新建患者</h3>
    <div class="grid">
      <input v-model="form.mrn" placeholder="病历号 MRN" />
      <input v-model="form.full_name" placeholder="姓名" />
      <select v-model="form.gender">
        <option value="M">男</option>
        <option value="F">女</option>
      </select>
      <input type="date" v-model="form.birth_date" />
      <input v-model="form.phone" placeholder="手机号" />
    </div>
    <button class="btn" style="margin-top: 10px;" :disabled="isCreating" @click="createPatient">{{ isCreating ? '保存中...' : '保存' }}</button>
    <div class="error" v-if="error">{{ error }}</div>
    <div class="success" v-if="success">{{ success }}</div>
  </section>

  <section class="card" v-if="editingId && (auth.roles.includes('doctor') || auth.roles.includes('admin'))">
    <h3>编辑患者 #{{ editingId }}</h3>
    <div class="grid">
      <input v-model="editForm.mrn" placeholder="病历号 MRN" />
      <input v-model="editForm.full_name" placeholder="姓名" />
      <select v-model="editForm.gender">
        <option value="M">男</option>
        <option value="F">女</option>
      </select>
      <input type="date" v-model="editForm.birth_date" />
      <input v-model="editForm.phone" placeholder="手机号" />
    </div>
    <div style="margin-top: 10px; display: flex; gap: 8px;">
      <button class="btn" :disabled="isUpdating" @click="updatePatient">{{ isUpdating ? '保存中...' : '保存修改' }}</button>
      <button class="btn secondary" :disabled="isUpdating" @click="cancelEdit">取消</button>
    </div>
  </section>

  <section class="card">
    <h3>患者列表</h3>
    <table class="table">
      <thead><tr><th>ID</th><th>MRN</th><th>姓名</th><th>性别</th><th>出生日期</th><th>电话</th><th>操作</th></tr></thead>
      <tbody>
        <tr v-for="p in patients" :key="p.id">
          <td>{{ p.id }}</td>
          <td>{{ p.mrn }}</td>
          <td>{{ p.full_name }}</td>
          <td>{{ p.gender }}</td>
          <td>{{ p.birth_date }}</td>
          <td>{{ p.phone }}</td>
          <td v-if="auth.roles.includes('doctor') || auth.roles.includes('admin')">
            <div style="display: flex; gap: 6px;">
              <button class="btn secondary" @click="startEdit(p)">编辑</button>
              <button class="btn danger" @click="deletePatient(p.id)">删除</button>
            </div>
          </td>
          <td v-else>-</td>
        </tr>
      </tbody>
    </table>
  </section>
</template>
