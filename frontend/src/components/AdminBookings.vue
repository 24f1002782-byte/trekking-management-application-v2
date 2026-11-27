<script setup>
import { ref, onMounted } from 'vue'
import { api, fmtDate } from '../api.js'
import StatusBadge from './StatusBadge.vue'

const bookings = ref([])
const q = ref('')
const status = ref('')
const error = ref('')

async function load() {
  try {
    const data = await api('/admin/bookings?q=' + encodeURIComponent(q.value) + '&status=' + status.value)
    bookings.value = data.bookings
  } catch (e) {
    error.value = e.message
  }
}

onMounted(load)
</script>

<template>
  <div>
    <h4 class="mb-3">All Bookings</h4>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div class="panel">
      <div class="row g-2 mb-3">
        <div class="col-md-8"><input v-model="q" class="form-control" placeholder="🔍 Search by user name, trek name or booking ID..." @input="load" /></div>
        <div class="col-md-4">
          <select v-model="status" class="form-select" @change="load">
            <option value="">Status: All</option><option>Booked</option><option>Cancelled</option><option>Completed</option>
          </select>
        </div>
      </div>
      <div class="table-responsive">
        <table class="table align-middle mb-0">
          <thead><tr><th>Booking ID</th><th>User (Trekker)</th><th>Trek</th><th>Trek Dates</th><th>Booking Date</th><th>Booking Status</th><th>Trek Status</th></tr></thead>
          <tbody>
            <tr v-for="b in bookings" :key="b.id">
              <td>{{ 8000 + b.id }}</td><td>{{ b.user_name }}<br /><span class="small text-muted">{{ b.user_email }}</span></td>
              <td>{{ b.trek_name }}</td>
              <td class="small">{{ fmtDate(b.start_date) }} - {{ fmtDate(b.end_date) }}</td>
              <td>{{ fmtDate(b.booking_date) }}</td>
              <td><StatusBadge :text="b.status" /></td><td><StatusBadge :text="b.trek_status" /></td>
            </tr>
            <tr v-if="!bookings.length"><td colspan="7" class="text-center text-muted">No bookings found</td></tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>
