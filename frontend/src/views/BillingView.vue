<script setup>
import { onMounted, ref } from 'vue'
import client from '../api/client'

const visits = ref([])
const visitId = ref('')
const payMethod = ref('cash')
const invoiceId = ref('')
const error = ref('')
const receipt = ref(null)

async function load() {
  const res = await client.get('/api/v1/visits')
  visits.value = res.data
}

async function checkout() {
  error.value = ''
  receipt.value = null
  try {
    const resp = await client.post('/api/v1/billing/checkout', {
      visit_id: Number(visitId.value),
      payment_method: payMethod.value
    })
    receipt.value = resp.data
    await load()
  } catch (err) {
    error.value = err?.response?.data?.detail || '收费失败'
  }
}

async function fetchReceipt() {
  if (!invoiceId.value) {
    return
  }
  const res = await client.get('/api/v1/billing/receipts/' + invoiceId.value)
  receipt.value = res.data
}

onMounted(load)
</script>

<template>
  <section class="card">
    <h3>门诊收费</h3>
    <div class="grid">
      <select v-model="visitId">
        <option value="">选择待收费就诊</option>
        <option v-for="v in visits" :key="v.id" :value="v.id">#{{ v.id }} / 患者{{ v.patient_id }} / {{ v.status }}</option>
      </select>
      <select v-model="payMethod">
        <option value="cash">现金</option>
        <option value="card">银行卡</option>
        <option value="wechat">微信</option>
      </select>
    </div>
    <button class="btn" style="margin-top: 10px" @click="checkout">确认收费</button>
    <div class="error" v-if="error">{{ error }}</div>
  </section>

  <section class="card">
    <h3>就诊状态总览</h3>
    <div style="display: flex; gap: 8px; margin-bottom: 10px;">
      <input v-model="invoiceId" placeholder="输入发票ID查询回执" />
      <button class="btn secondary" @click="fetchReceipt">查询回执</button>
    </div>
    <table class="table">
      <thead><tr><th>ID</th><th>患者</th><th>状态</th></tr></thead>
      <tbody>
        <tr v-for="v in visits" :key="v.id">
          <td>{{ v.id }}</td>
          <td>{{ v.patient_id }}</td>
          <td>{{ v.status }}</td>
        </tr>
      </tbody>
    </table>
  </section>

  <section class="card" v-if="receipt">
    <h3>收费回执 #{{ receipt.invoice_id }}</h3>
    <p>就诊ID：{{ receipt.visit_id }}，总金额：{{ receipt.total_amount }}</p>
    <ul>
      <li v-for="(item, idx) in receipt.items" :key="idx">{{ item.description }} - {{ item.amount }}</li>
    </ul>
  </section>
</template>
