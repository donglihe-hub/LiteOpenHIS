<script setup>
import { onMounted, ref } from 'vue'
import client from '../api/client'
import { useToast } from '../composables/useToast'

const visits = ref([])
const prescriptions = ref([])
const toast = useToast()
const diagnosisForm = ref({ visit_id: '', diagnosis_text: '', notes: '' })
const prescriptionForm = ref({ id: '', visit_id: '', item_name: '', quantity: 1, unit_price: 1 })
const message = ref('')
const error = ref('')
const isSavingDiagnosis = ref(false)
const isDeletingDiagnosis = ref(false)
const isSavingPrescription = ref(false)

async function load() {
  const [visitRes, pRes] = await Promise.all([client.get('/api/v1/visits'), client.get('/api/v1/prescriptions')])
  visits.value = visitRes.data
  prescriptions.value = pRes.data
}

async function saveDiagnosis() {
  error.value = ''
  message.value = ''
  isSavingDiagnosis.value = true
  try {
    await client.post(`/api/v1/visits/${diagnosisForm.value.visit_id}/diagnosis`, {
      diagnosis_text: diagnosisForm.value.diagnosis_text,
      notes: diagnosisForm.value.notes
    })
    message.value = '诊断已保存'
    toast.success('诊断已保存')
    await load()
  } catch (err) {
    error.value = err?.response?.data?.detail || '保存诊断失败'
    toast.error(error.value)
  } finally {
    isSavingDiagnosis.value = false
  }
}

async function deleteDiagnosis() {
  error.value = ''
  message.value = ''
  isDeletingDiagnosis.value = true
  try {
    await client.delete(`/api/v1/visits/${diagnosisForm.value.visit_id}/diagnosis`)
    message.value = '诊断已删除'
    toast.success('诊断已删除')
    await load()
  } catch (err) {
    error.value = err?.response?.data?.detail || '删除诊断失败'
    toast.error(error.value)
  } finally {
    isDeletingDiagnosis.value = false
  }
}

async function savePrescription() {
  error.value = ''
  message.value = ''
  isSavingPrescription.value = true
  try {
    const payload = {
      visit_id: Number(prescriptionForm.value.visit_id),
      items: [
        {
          medication_name: prescriptionForm.value.item_name,
          quantity: Number(prescriptionForm.value.quantity),
          unit_price: Number(prescriptionForm.value.unit_price)
        }
      ]
    }
    if (prescriptionForm.value.id) {
      await client.put('/api/v1/prescriptions/' + prescriptionForm.value.id, payload)
    } else {
      await client.post('/api/v1/prescriptions', payload)
    }
    message.value = '处方已保存'
    toast.success('处方已保存')
    prescriptionForm.value = { id: '', visit_id: '', item_name: '', quantity: 1, unit_price: 1 }
    await load()
  } catch (err) {
    error.value = err?.response?.data?.detail || '保存处方失败'
    toast.error(error.value)
  } finally {
    isSavingPrescription.value = false
  }
}

function startEditPrescription(p) {
  const first = p.items?.[0]
  prescriptionForm.value = {
    id: p.id,
    visit_id: p.visit_id,
    item_name: first?.medication_name || '',
    quantity: first?.quantity || 1,
    unit_price: first?.unit_price || 1
  }
}

async function deletePrescription(id) {
  error.value = ''
  message.value = ''
  if (!window.confirm('确认删除该处方？')) {
    return
  }
  try {
    await client.delete('/api/v1/prescriptions/' + id)
    if (String(prescriptionForm.value.id) === String(id)) {
      prescriptionForm.value = { id: '', visit_id: '', item_name: '', quantity: 1, unit_price: 1 }
    }
    message.value = '处方已删除'
    toast.success('处方已删除')
    await load()
  } catch (err) {
    error.value = err?.response?.data?.detail || '删除处方失败'
    toast.error(error.value)
  }
}

onMounted(load)
</script>

<template>
  <section class="card">
    <h3>医生工作台</h3>
    <div class="grid">
      <select v-model="diagnosisForm.visit_id">
        <option value="">选择就诊记录</option>
        <option v-for="v in visits" :key="v.id" :value="v.id">#{{ v.id }} - {{ v.status }} - 患者{{ v.patient_id }}</option>
      </select>
      <input v-model="diagnosisForm.diagnosis_text" placeholder="诊断结果" />
      <input v-model="diagnosisForm.notes" placeholder="诊疗备注" />
      <button class="btn" :disabled="isSavingDiagnosis || isDeletingDiagnosis" @click="saveDiagnosis">{{ isSavingDiagnosis ? '保存中...' : '保存诊断' }}</button>
      <button class="btn danger" :disabled="isSavingDiagnosis || isDeletingDiagnosis" @click="deleteDiagnosis">{{ isDeletingDiagnosis ? '删除中...' : '删除诊断' }}</button>
    </div>
    <div class="error" v-if="error">{{ error }}</div>
    <div class="success" v-if="message">{{ message }}</div>
  </section>

  <section class="card">
    <h3>开立处方（单药示例）</h3>
    <div class="grid">
      <select v-model="prescriptionForm.visit_id">
        <option value="">选择就诊记录</option>
        <option v-for="v in visits" :key="v.id" :value="v.id">#{{ v.id }} - {{ v.status }} - 患者{{ v.patient_id }}</option>
      </select>
      <input v-model="prescriptionForm.item_name" placeholder="药品名称" />
      <input type="number" v-model="prescriptionForm.quantity" placeholder="数量" />
      <input type="number" step="0.01" v-model="prescriptionForm.unit_price" placeholder="单价" />
    </div>
    <button class="btn" style="margin-top: 10px" :disabled="isSavingPrescription" @click="savePrescription">{{ isSavingPrescription ? '提交中...' : (prescriptionForm.id ? '更新处方' : '保存处方') }}</button>
  </section>

  <section class="card">
    <h3>处方列表</h3>
    <table class="table">
      <thead><tr><th>ID</th><th>就诊ID</th><th>药品</th><th>数量</th><th>单价</th><th>操作</th></tr></thead>
      <tbody>
        <tr v-for="p in prescriptions" :key="p.id">
          <td>{{ p.id }}</td>
          <td>{{ p.visit_id }}</td>
          <td>{{ p.items?.[0]?.medication_name || '-' }}</td>
          <td>{{ p.items?.[0]?.quantity || '-' }}</td>
          <td>{{ p.items?.[0]?.unit_price || '-' }}</td>
          <td>
            <div style="display: flex; gap: 6px;">
              <button class="btn secondary" @click="startEditPrescription(p)">编辑</button>
              <button class="btn danger" @click="deletePrescription(p.id)">删除</button>
            </div>
          </td>
        </tr>
      </tbody>
    </table>
  </section>

  <section class="card">
    <h3>就诊状态</h3>
    <table class="table">
      <thead><tr><th>ID</th><th>患者</th><th>科室</th><th>医生</th><th>状态</th></tr></thead>
      <tbody>
        <tr v-for="v in visits" :key="v.id">
          <td>{{ v.id }}</td><td>{{ v.patient_id }}</td><td>{{ v.department }}</td><td>{{ v.doctor_name }}</td><td>{{ v.status }}</td>
        </tr>
      </tbody>
    </table>
  </section>
</template>
