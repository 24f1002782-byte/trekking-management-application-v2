<script setup>
import { ref, onMounted } from 'vue'
import { api, fmtDate } from '../api.js'

const history = ref([])
const error = ref('')

onMounted(async () => {
  try {
    const data = await api('/admin/history')
    history.value = data.history
  } catch (e) {
    error.value = e.message
  }
})
</script>

<template>
  <div>
    <h4 class="mb-3">Trekking History</h4>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div class="panel">
      <div class="table-responsive">
        <table class="table align-middle mb-0">
          <thead><tr><th>ID</th><th>Trek</th><th>Location</th><th>Trek Dates</th><th>Completed On</th><th>Staff</th><th>Participants</th></tr></thead>
          <tbody>
            <tr v-for="t in history" :key="t.id">
              <td>{{ t.id }}</td><td>{{ t.name }}</td><td>{{ t.location }}</td>
              <td class="small">{{ fmtDate(t.start_date) }} - {{ fmtDate(t.end_date) }}</td>
              <td>{{ fmtDate(t.completed_at) }}</td><td>{{ t.staff_name || '-' }}</td>
              <td class="small">{{ t.participants.length }}: {{ t.participants.join(', ') || '-' }}</td>
            </tr>
            <tr v-if="!history.length"><td colspan="7" class="text-center text-muted">No completed treks yet</td></tr>
          </tbody>
        </table>
      </div>
      <div class="alert alert-primary small mt-3 mb-0">ℹ️ Shows every completed trek with the trekkers who took part.</div>
    </div>
  </div>
</template>
