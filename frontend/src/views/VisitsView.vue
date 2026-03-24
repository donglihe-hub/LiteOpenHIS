<script setup>
import { onMounted, ref } from 'vue'
import client from '../api/client'
import { useToast } from '../composables/useToast'

const visits = ref([])
const patients = ref([])
const toast = useToast()
const form = ref({ patient_id: '', department: '', doctor_name: '', chief_complaint: '' })
const editId = ref(null)
const editForm = ref({ patient_id: '', department: '', doctor_name: '', chief_complaint: '', status: 'registered' })
const error = ref('')
const isCreating = ref(false)
const isUpdating = ref(false)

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
  isCreating.value = true
  try {
    await client.post('/api/v1/visits', { ...form.value, patient_id: Number(form.value.patient_id) })
    form.value = { patient_id: '', department: '', doctor_name: '', chief_complaint: '' }
    toast.success('挂号创建成功')
    await load()
  } catch (err) {
    error.value = err?.response?.data?.detail || '挂号失败'
    toast.error(error.value)
  } finally {
    isCreating.value = false
  }
}

function startEdit(visit) {
  editId.value = visit.id
  editForm.value = {
    patient_id: visit.patient_id,
    department: visit.department,
    doctor_name: visit.doctor_name,
    chief_complaint: visit.chief_complaint,
    status: visit.status
  }
}

function cancelEdit() {
  editId.value = null
  editForm.value = { patient_id: '', department: '', doctor_name: '', chief_complaint: '', status: 'registered' }
}

async function updateVisit() {
  error.value = ''
  isUpdating.value = true
  try {
    await client.put('/api/v1/visits/' + editId.value, {
      ...editForm.value,
      patient_id: Number(editForm.value.patient_id)
    })
    cancelEdit()
    toast.success('挂号更新成功')
    await load()
  } catch (err) {
    error.value = err?.response?.data?.detail || '更新失败'
    toast.error(error.value)
  } finally {
    isUpdating.value = false
  }
}

async function deleteVisit(visitId) {
  error.value = ''
  if (!window.confirm('确认删除该挂号记录？')) {
    return
  }
  try {
    await client.delete('/api/v1/visits/' + visitId)
    if (editId.value === visitId) {
      cancelEdit()
    }
    toast.success('挂号已删除')
    await load()
  } catch (err) {
    error.value = err?.response?.data?.detail || '删除失败'
    toast.error(error.value)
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
    <button class="btn" style="margin-top: 10px" :disabled="isCreating" @click="createVisit">{{ isCreating ? '提交中...' : '创建挂号' }}</button>
    <div class="error" v-if="error">{{ error }}</div>
  </section>

  <section class="card" v-if="editId">
    <h3>编辑挂号 #{{ editId }}</h3>
    <div class="grid">
      <select v-model="editForm.patient_id">
        <option v-for="p in patients" :key="p.id" :value="p.id">{{ p.full_name }} / {{ p.mrn }}</option>
      </select>
      <input v-model="editForm.department" placeholder="科室" />
      <input v-model="editForm.doctor_name" placeholder="医生姓名" />
      <input v-model="editForm.chief_complaint" placeholder="主诉" />
      <select v-model="editForm.status">
        <option value="registered">registered</option>
        <option value="in_consultation">in_consultation</option>
        <option value="prescribed">prescribed</option>
        <option value="paid">paid</option>
        <option value="completed">completed</option>
      </select>
    </div>
    <div style="margin-top: 10px; display: flex; gap: 8px;">
      <button class="btn" :disabled="isUpdating" @click="updateVisit">{{ isUpdating ? '提交中...' : '保存修改' }}</button>
      <button class="btn secondary" :disabled="isUpdating" @click="cancelEdit">取消</button>
    </div>
  </section>

  <section class="card">
    <h3>挂号记录</h3>
    <table class="table">
      <thead><tr><th>ID</th><th>患者ID</th><th>科室</th><th>医生</th><th>状态</th><th>主诉</th><th>操作</th></tr></thead>
      <tbody>
        <tr v-for="v in visits" :key="v.id">
          <td>{{ v.id }}</td>
          <td>{{ v.patient_id }}</td>
          <td>{{ v.department }}</td>
          <td>{{ v.doctor_name }}</td>
          <td>{{ v.status }}</td>
          <td>{{ v.chief_complaint }}</td>
          <td>
            <div style="display: flex; gap: 6px;">
              <button class="btn secondary" @click="startEdit(v)">编辑</button>
              <button class="btn danger" @click="deleteVisit(v.id)">删除</button>
            </div>
          </td>
        </tr>
      </tbody>
    </table>
  </section>
</template>
