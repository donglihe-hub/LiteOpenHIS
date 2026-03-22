<script setup>
import { onMounted, ref } from 'vue'
import client from '../api/client'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const patients = ref([])
const error = ref('')
const success = ref('')
const form = ref({ mrn: '', full_name: '', gender: 'M', birth_date: '', phone: '' })

async function load() {
  const resp = await client.get('/api/v1/patients')
  patients.value = resp.data
}

async function createPatient() {
  error.value = ''
  success.value = ''
  try {
    await client.post('/api/v1/patients', form.value)
    form.value = { mrn: '', full_name: '', gender: 'M', birth_date: '', phone: '' }
    success.value = '患者建档成功'
    await load()
  } catch (err) {
    error.value = err?.response?.data?.detail || '保存失败'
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
    <button class="btn" style="margin-top: 10px;" @click="createPatient">保存</button>
    <div class="error" v-if="error">{{ error }}</div>
    <div class="success" v-if="success">{{ success }}</div>
  </section>

  <section class="card">
    <h3>患者列表</h3>
    <table class="table">
      <thead><tr><th>ID</th><th>MRN</th><th>姓名</th><th>性别</th><th>出生日期</th><th>电话</th></tr></thead>
      <tbody>
        <tr v-for="p in patients" :key="p.id">
          <td>{{ p.id }}</td>
          <td>{{ p.mrn }}</td>
          <td>{{ p.full_name }}</td>
          <td>{{ p.gender }}</td>
          <td>{{ p.birth_date }}</td>
          <td>{{ p.phone }}</td>
        </tr>
      </tbody>
    </table>
  </section>
</template>
