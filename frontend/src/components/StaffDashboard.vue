<script setup>
import { ref, onMounted, inject } from 'vue'
import { api, fmtDate } from '../api.js'
import StatusBadge from './StatusBadge.vue'

const nav = inject('nav')
const data = ref(null)
const error = ref('')

onMounted(async () => {
  try {
    data.value = await api('/staff/dashboard')
  } catch (e) {
    error.value = e.message
  }
})
</script>

<template>
  <div>
    <h4 class="mb-3">My Dashboard</h4>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="data">
      <div class="row g-3 mb-4">
        <div class="col-md-4"><div class="stat-card"><div><div class="text-muted small">Assigned Treks</div><div class="num">{{ data.assigned_treks }}</div></div><div class="icon">⛰️</div></div></div>
        <div class="col-md-4"><div class="stat-card"><div><div class="text-muted small">Total Participants</div><div class="num">{{ data.total_participants }}</div></div><div class="icon">👥</div></div></div>
        <div class="col-md-4"><div class="stat-card"><div><div class="text-muted small">Ongoing Treks</div><div class="num">{{ data.ongoing_treks }}</div></div><div class="icon">🥾</div></div></div>
      </div>

      <div class="panel">
        <h6 class="mb-3">My Assigned Treks</h6>
        <div class="table-responsive">
          <table class="table align-middle mb-0">
            <thead><tr><th>Trek Name</th><th>Dates</th><th>Participants</th><th>Slots</th><th>Status</th><th>Action</th></tr></thead>
            <tbody>
              <tr v-for="t in data.treks" :key="t.id">
                <td>{{ t.name }}</td>
                <td class="small">{{ fmtDate(t.start_date) }} - {{ fmtDate(t.end_date) }}</td>
                <td>{{ t.registered }}</td><td>{{ t.available_slots }}</td>
                <td><StatusBadge :text="t.status" /></td>
                <td><button class="btn btn-sm btn-primary" @click="nav.go('treks-manage', { id: t.id })">{{ t.status === 'Completed' ? 'View' : 'Manage' }}</button></td>
              </tr>
              <tr v-if="!data.treks.length"><td colspan="6" class="text-center text-muted">No treks assigned to you yet</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>
