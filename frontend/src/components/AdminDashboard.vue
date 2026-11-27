<script setup>
import { ref, onMounted, inject } from 'vue'
import { api, fmtDate } from '../api.js'
import StatusBadge from './StatusBadge.vue'

const nav = inject('nav')
const data = ref(null)
const error = ref('')

onMounted(async () => {
  try {
    data.value = await api('/admin/dashboard')
  } catch (e) {
    error.value = e.message
  }
})
</script>

<template>
  <div>
    <h4 class="mb-3">Dashboard</h4>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="data">
      <div class="row g-3 mb-4">
        <div class="col-6 col-lg-3">
          <div class="stat-card"><div><div class="text-muted small">Total Treks</div><div class="num">{{ data.total_treks }}</div></div><div class="icon">⛰️</div></div>
        </div>
        <div class="col-6 col-lg-3">
          <div class="stat-card"><div><div class="text-muted small">Total Users (Trekkers)</div><div class="num">{{ data.total_users }}</div></div><div class="icon">👥</div></div>
        </div>
        <div class="col-6 col-lg-3">
          <div class="stat-card"><div><div class="text-muted small">Total Trekking Staff</div><div class="num">{{ data.total_staff }}</div></div><div class="icon">🧭</div></div>
        </div>
        <div class="col-6 col-lg-3">
          <div class="stat-card"><div><div class="text-muted small">Total Bookings</div><div class="num">{{ data.total_bookings }}</div></div><div class="icon">🎫</div></div>
        </div>
      </div>

      <div class="panel">
        <h6 class="mb-3">Recent Bookings</h6>
        <div class="table-responsive">
          <table class="table align-middle mb-0">
            <thead><tr><th>Booking ID</th><th>User (Trekker)</th><th>Trek</th><th>Booking Date</th><th>Status</th></tr></thead>
            <tbody>
              <tr v-for="b in data.recent_bookings" :key="b.id">
                <td>{{ 8000 + b.id }}</td><td>{{ b.user_name }}</td><td>{{ b.trek_name }}</td>
                <td>{{ fmtDate(b.booking_date) }}</td><td><StatusBadge :text="b.status" /></td>
              </tr>
              <tr v-if="!data.recent_bookings.length"><td colspan="5" class="text-muted text-center">No bookings yet</td></tr>
            </tbody>
          </table>
        </div>
        <div class="text-end mt-3"><a href="#" @click.prevent="nav.go('bookings')">View All Bookings →</a></div>
      </div>
    </div>
  </div>
</template>
