<script setup>
import { ref, computed, onMounted } from 'vue'
import { api, fmtDate } from '../api.js'
import StatusBadge from './StatusBadge.vue'

const participants = ref([])
const treks = ref([])
const trekId = ref('')
const status = ref('')
const error = ref('')

const shown = computed(() => participants.value.filter((p) =>
  (!trekId.value || p.trek_id === Number(trekId.value)) && (!status.value || p.status === status.value)))

onMounted(async () => {
  try {
    const data = await api('/staff/participants')
    participants.value = data.participants
    treks.value = data.treks
  } catch (e) {
    error.value = e.message
  }
})
</script>

<template>
  <div>
    <h4 class="mb-3">Participants</h4>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div class="panel">
      <div class="row g-2 mb-3">
        <div class="col-md-6"><select v-model="trekId" class="form-select"><option value="">Trek: All</option><option v-for="t in treks" :key="t.id" :value="t.id">{{ t.name }}</option></select></div>
        <div class="col-md-6"><select v-model="status" class="form-select"><option value="">Status: All</option><option>Booked</option><option>Completed</option><option>Cancelled</option></select></div>
      </div>
      <div class="table-responsive">
        <table class="table align-middle mb-0">
          <thead><tr><th>Name</th><th>Email</th><th>Trek</th><th>Booking Date</th><th>Booking Status</th></tr></thead>
          <tbody>
            <tr v-for="p in shown" :key="p.id">
              <td>{{ p.user_name }}</td><td>{{ p.user_email }}</td><td>{{ p.trek_name }}</td>
              <td>{{ fmtDate(p.booking_date) }}</td><td><StatusBadge :text="p.status" /></td>
            </tr>
            <tr v-if="!shown.length"><td colspan="5" class="text-center text-muted">No participant records</td></tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>
