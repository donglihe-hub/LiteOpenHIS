<script setup>
import { onMounted, ref } from 'vue'
import client from '../api/client'
import { useToast } from '../composables/useToast'

const visits = ref([])
const receipts = ref([])
const toast = useToast()
const visitId = ref('')
const payMethod = ref('cash')
const invoiceId = ref('')
const error = ref('')
const receipt = ref(null)
const updateMethod = ref('cash')
const isCheckingOut = ref(false)
const isUpdatingReceipt = ref(false)

async function load() {
  const [vRes, rRes] = await Promise.all([client.get('/api/v1/visits'), client.get('/api/v1/billing/receipts')])
  visits.value = vRes.data
  receipts.value = rRes.data
}

async function checkout() {
  error.value = ''
  receipt.value = null
  isCheckingOut.value = true
  try {
    const resp = await client.post('/api/v1/billing/checkout', {
      visit_id: Number(visitId.value),
      payment_method: payMethod.value
    })
    receipt.value = resp.data
    toast.success('收费成功')
    await load()
  } catch (err) {
    error.value = err?.response?.data?.detail || '收费失败'
    toast.error(error.value)
  } finally {
    isCheckingOut.value = false
  }
}

async function fetchReceipt() {
  if (!invoiceId.value) {
    return
  }
  const res = await client.get('/api/v1/billing/receipts/' + invoiceId.value)
  receipt.value = res.data
}

async function updateReceiptMethod(id) {
  error.value = ''
  if (!id) {
    return
  }
  isUpdatingReceipt.value = true
  try {
    const res = await client.put('/api/v1/billing/receipts/' + id, { payment_method: updateMethod.value })
    receipt.value = res.data
    toast.success('支付方式已更新')
    await load()
  } catch (err) {
    error.value = err?.response?.data?.detail || '更新回执失败'
    toast.error(error.value)
  } finally {
    isUpdatingReceipt.value = false
  }
}

async function deleteReceipt(id) {
  error.value = ''
  if (!window.confirm('确认删除该回执？')) {
    return
  }
  try {
    await client.delete('/api/v1/billing/receipts/' + id)
    if (receipt.value?.invoice_id === id) {
      receipt.value = null
    }
    toast.success('回执已删除')
    await load()
  } catch (err) {
    error.value = err?.response?.data?.detail || '删除回执失败'
    toast.error(error.value)
  }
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
    <button class="btn" style="margin-top: 10px" :disabled="isCheckingOut" @click="checkout">{{ isCheckingOut ? '提交中...' : '确认收费' }}</button>
    <div class="error" v-if="error">{{ error }}</div>
  </section>

  <section class="card">
    <h3>回执与就诊状态</h3>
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

  <section class="card">
    <h3>回执列表</h3>
    <div style="display: flex; gap: 8px; margin-bottom: 10px;">
      <select v-model="updateMethod">
        <option value="cash">现金</option>
        <option value="card">银行卡</option>
        <option value="wechat">微信</option>
      </select>
      <span>用于“更新支付方式”</span>
    </div>
    <table class="table">
      <thead><tr><th>发票ID</th><th>就诊ID</th><th>总金额</th><th>操作</th></tr></thead>
      <tbody>
        <tr v-for="r in receipts" :key="r.invoice_id">
          <td>{{ r.invoice_id }}</td>
          <td>{{ r.visit_id }}</td>
          <td>{{ r.total_amount }}</td>
          <td>
            <div style="display: flex; gap: 6px;">
              <button class="btn secondary" :disabled="isUpdatingReceipt" @click="updateReceiptMethod(r.invoice_id)">{{ isUpdatingReceipt ? '提交中...' : '更新支付方式' }}</button>
              <button class="btn danger" @click="deleteReceipt(r.invoice_id)">删除回执</button>
            </div>
          </td>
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
