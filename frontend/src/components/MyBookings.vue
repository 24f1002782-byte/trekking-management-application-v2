<script setup>
import { ref, onMounted } from 'vue'
import { api, fmtDate } from '../api.js'
import StatusBadge from './StatusBadge.vue'

const bookings = ref([])
const error = ref('')
const message = ref('')

async function load() {
  try {
    bookings.value = (await api('/my/bookings')).bookings
  } catch (e) {
    error.value = e.message
  }
}

async function cancel(b) {
  if (!confirm('Cancel your booking for "' + b.trek_name + '"?')) return
  error.value = ''
  message.value = ''
  try {
    const data = await api('/my/bookings/' + b.id + '/cancel', 'POST')
    message.value = data.message
    await load()
  } catch (e) {
    error.value = e.message
  }
}

onMounted(load)
</script>

<template>
  <div>
    <h4 class="mb-3">My Bookings</h4>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="message" class="alert alert-success">{{ message }}</div>
    <div class="panel">
      <div class="table-responsive">
        <table class="table align-middle mb-0">
          <thead><tr><th>Trek Name</th><th>Location</th><th>Booking Date</th><th>Trek Dates</th><th>Booking Status</th><th>Trek Status</th><th>Progress</th><th></th></tr></thead>
          <tbody>
            <tr v-for="b in bookings" :key="b.id">
              <td>{{ b.trek_name }}</td><td>{{ b.location }}</td><td>{{ fmtDate(b.booking_date) }}</td>
              <td class="small">{{ fmtDate(b.start_date) }} - {{ fmtDate(b.end_date) }}</td>
              <td><StatusBadge :text="b.status" /></td><td><StatusBadge :text="b.trek_status" /></td>
              <td><StatusBadge :text="b.trek_progress" /></td>
              <td><button v-if="b.trek_progress === 'Not Started'" class="btn btn-sm btn-outline-danger" @click="cancel(b)">Cancel</button></td>
            </tr>
            <tr v-if="!bookings.length"><td colspan="8" class="text-center text-muted">You have no active bookings</td></tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>
