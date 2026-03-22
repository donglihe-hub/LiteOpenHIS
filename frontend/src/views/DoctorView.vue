<script setup>
import { onMounted, ref } from 'vue'
import client from '../api/client'

const visits = ref([])
const diagnosisForm = ref({ visit_id: '', diagnosis_text: '', notes: '' })
const prescriptionForm = ref({ visit_id: '', item_name: '', quantity: 1, unit_price: 1 })
const message = ref('')
const error = ref('')

async function load() {
  const res = await client.get('/api/v1/visits')
  visits.value = res.data
}

async function saveDiagnosis() {
  error.value = ''
  message.value = ''
  try {
    await client.post(`/api/v1/visits/${diagnosisForm.value.visit_id}/diagnosis`, {
      diagnosis_text: diagnosisForm.value.diagnosis_text,
      notes: diagnosisForm.value.notes
    })
    message.value = '诊断已保存'
    await load()
  } catch (err) {
    error.value = err?.response?.data?.detail || '保存诊断失败'
  }
}

async function savePrescription() {
  error.value = ''
  message.value = ''
  try {
    await client.post('/api/v1/prescriptions', {
      visit_id: Number(prescriptionForm.value.visit_id),
      items: [
        {
          medication_name: prescriptionForm.value.item_name,
          quantity: Number(prescriptionForm.value.quantity),
          unit_price: Number(prescriptionForm.value.unit_price)
        }
      ]
    })
    message.value = '处方已保存'
    await load()
  } catch (err) {
    error.value = err?.response?.data?.detail || '保存处方失败'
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
      <button class="btn" @click="saveDiagnosis">保存诊断</button>
    </div>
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
    <button class="btn" style="margin-top: 10px" @click="savePrescription">保存处方</button>
    <div class="error" v-if="error">{{ error }}</div>
    <div class="success" v-if="message">{{ message }}</div>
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
