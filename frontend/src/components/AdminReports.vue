<script setup>
import { ref, onMounted } from 'vue'
import { api } from '../api.js'

const data = ref(null)
const error = ref('')

onMounted(async () => {
  try {
    data.value = await api('/admin/reports')
  } catch (e) {
    error.value = e.message
  }
})

function percent(value, total) {
  return total ? Math.round((value * 100) / total) : 0
}
</script>

<template>
  <div>
    <h4 class="mb-3">Trekking Statistics & Reports</h4>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="data">
      <div class="row g-3 mb-4">
        <div class="col-6 col-lg-3"><div class="stat-card"><div><div class="text-muted small">Total Treks</div><div class="num">{{ data.total_treks }}</div></div><div class="icon">⛰️</div></div></div>
        <div class="col-6 col-lg-3"><div class="stat-card"><div><div class="text-muted small">Completed Treks</div><div class="num">{{ data.completed_treks }}</div></div><div class="icon">✅</div></div></div>
        <div class="col-6 col-lg-3"><div class="stat-card"><div><div class="text-muted small">Total Bookings</div><div class="num">{{ data.total_bookings }}</div></div><div class="icon">🎫</div></div></div>
        <div class="col-6 col-lg-3"><div class="stat-card"><div><div class="text-muted small">Participants</div><div class="num">{{ data.total_participants }}</div></div><div class="icon">👥</div></div></div>
      </div>

      <div class="row g-3">
        <div class="col-md-6">
          <div class="panel h-100">
            <h6 class="mb-3">Treks by Status</h6>
            <div v-for="(count, name) in data.treks_by_status" :key="name" class="mb-2">
              <div class="d-flex justify-content-between small"><span>{{ name }}</span><span>{{ count }}</span></div>
              <div class="progress" style="height: 8px"><div class="progress-bar" :style="{ width: percent(count, data.total_treks) + '%' }"></div></div>
            </div>
          </div>
        </div>
        <div class="col-md-6">
          <div class="panel h-100">
            <h6 class="mb-3">Bookings by Status</h6>
            <div v-for="(count, name) in data.bookings_by_status" :key="name" class="mb-2">
              <div class="d-flex justify-content-between small"><span>{{ name }}</span><span>{{ count }}</span></div>
              <div class="progress" style="height: 8px"><div class="progress-bar bg-success" :style="{ width: percent(count, data.total_bookings) + '%' }"></div></div>
            </div>
          </div>
        </div>
        <div class="col-12">
          <div class="panel">
            <h6 class="mb-3">Popular Treks</h6>
            <table class="table mb-0">
              <thead><tr><th>#</th><th>Trek</th><th>Location</th><th>Bookings</th></tr></thead>
              <tbody>
                <tr v-for="(t, i) in data.popular_treks" :key="t.id"><td>{{ i + 1 }}</td><td>{{ t.name }}</td><td>{{ t.location }}</td><td>{{ t.bookings }}</td></tr>
                <tr v-if="!data.popular_treks.length"><td colspan="4" class="text-muted text-center">No bookings yet</td></tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
