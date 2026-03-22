<script setup>
import { onMounted, ref } from 'vue'
import client from '../api/client'

const visits = ref([])
const patients = ref([])
const form = ref({ patient_id: '', department: '', doctor_name: '', chief_complaint: '' })
const error = ref('')

async function load() {
  const [visitRes, patientRes] = await Promise.all([
    client.get('/api/v1/visits'),
    client.get('/api/v1/patients')
  ])
  visits.value = visitRes.data
  patients.value = patientRes.data
}

async function createVisit() {
  error.value = ''
  try {
    await client.post('/api/v1/visits', { ...form.value, patient_id: Number(form.value.patient_id) })
    form.value = { patient_id: '', department: '', doctor_name: '', chief_complaint: '' }
    await load()
  } catch (err) {
    error.value = err?.response?.data?.detail || '挂号失败'
  }
}

onMounted(load)
</script>

<template>
  <section class="card">
    <h3>门诊挂号</h3>
    <div class="grid">
      <select v-model="form.patient_id">
        <option value="">选择患者</option>
        <option v-for="p in patients" :key="p.id" :value="p.id">{{ p.full_name }} / {{ p.mrn }}</option>
      </select>
      <input v-model="form.department" placeholder="科室" />
      <input v-model="form.doctor_name" placeholder="医生姓名" />
      <input v-model="form.chief_complaint" placeholder="主诉" />
    </div>
    <button class="btn" style="margin-top: 10px" @click="createVisit">创建挂号</button>
    <div class="error" v-if="error">{{ error }}</div>
  </section>

  <section class="card">
    <h3>挂号记录</h3>
    <table class="table">
      <thead><tr><th>ID</th><th>患者ID</th><th>科室</th><th>医生</th><th>状态</th><th>主诉</th></tr></thead>
      <tbody>
        <tr v-for="v in visits" :key="v.id">
          <td>{{ v.id }}</td>
          <td>{{ v.patient_id }}</td>
          <td>{{ v.department }}</td>
          <td>{{ v.doctor_name }}</td>
          <td>{{ v.status }}</td>
          <td>{{ v.chief_complaint }}</td>
        </tr>
      </tbody>
    </table>
  </section>
</template>
