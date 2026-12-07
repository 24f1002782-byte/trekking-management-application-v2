<script setup>
import { ref, onMounted } from 'vue'
import { api, fmtDate } from '../api.js'
import StatusBadge from './StatusBadge.vue'
import Alerts from './Alerts.vue'

const history = ref([])
const status = ref('')
const error = ref('')
const message = ref('')

async function load() {
  try {
    history.value = (await api('/my/history?status=' + status.value)).history
  } catch (e) {
    error.value = e.message
  }
}

async function exportCsv() {
  error.value = ''
  message.value = ''
  try {
    const data = await api('/export', 'POST')
    message.value = data.message
  } catch (e) {
    error.value = e.message
  }
}

onMounted(load)
</script>

<template>
  <div>
    <div class="d-flex justify-content-between align-items-center mb-3">
      <h4 class="mb-0">Trekking History</h4>
      <button class="btn btn-outline-primary" @click="exportCsv">⬇ Export CSV</button>
    </div>
    <Alerts />
    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="message" class="alert alert-success">{{ message }}</div>

    <div class="panel">
      <select v-model="status" class="form-select mb-3" style="max-width: 220px" @change="load">
        <option value="">Status: All</option><option>Completed</option><option>Cancelled</option>
      </select>
      <div class="table-responsive">
        <table class="table align-middle mb-0">
          <thead><tr><th>Trek Name</th><th>Location</th><th>Trek Dates</th><th>Completed On</th><th>Status</th></tr></thead>
          <tbody>
            <tr v-for="h in history" :key="h.id">
              <td>{{ h.trek_name }}</td><td>{{ h.location }}</td>
              <td class="small">{{ fmtDate(h.start_date) }} - {{ fmtDate(h.end_date) }}</td>
              <td>{{ h.status === 'Completed' ? fmtDate(h.completed_on) : '-' }}</td>
              <td><StatusBadge :text="h.status" /></td>
            </tr>
            <tr v-if="!history.length"><td colspan="5" class="text-center text-muted">No trekking history yet</td></tr>
          </tbody>
        </table>
      </div>
      <div class="alert alert-primary small mt-3 mb-0">ℹ️ History shows all your completed and cancelled treks.</div>
    </div>
  </div>
</template>
