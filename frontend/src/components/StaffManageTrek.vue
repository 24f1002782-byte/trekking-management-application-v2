<script setup>
import { ref, onMounted, inject } from 'vue'
import { api, fmtDate } from '../api.js'
import StatusBadge from './StatusBadge.vue'

const nav = inject('nav')
const trek = ref(null)
const participants = ref([])
const error = ref('')
const message = ref('')
const slots = ref(0)
const status = ref('Open')

async function load() {
  try {
    const data = await api('/staff/treks/' + nav.params.id)
    trek.value = data.trek
    participants.value = data.participants
    slots.value = data.trek.available_slots
    status.value = data.trek.status === 'Closed' ? 'Closed' : 'Open'
  } catch (e) {
    error.value = e.message
  }
}

async function update() {
  error.value = ''
  message.value = ''
  try {
    await api('/staff/treks/' + trek.value.id, 'PUT', { available_slots: slots.value, status: status.value })
    message.value = 'Trek updated'
    await load()
  } catch (e) {
    error.value = e.message
  }
}

async function mark(progress) {
  error.value = ''
  message.value = ''
  try {
    const data = await api('/staff/treks/' + trek.value.id + '/progress', 'POST', { progress })
    message.value = data.message
    await load()
  } catch (e) {
    error.value = e.message
  }
}

async function removeParticipant(p) {
  if (!confirm('Remove ' + p.user_name + ' from this trek?')) return
  error.value = ''
  message.value = ''
  try {
    await api('/staff/treks/' + trek.value.id + '/participants/' + p.id + '/remove', 'POST')
    message.value = 'Participant removed'
    await load()
  } catch (e) {
    error.value = e.message
  }
}

onMounted(load)
</script>

<template>
  <div>
    <a href="#" class="small" @click.prevent="nav.go('treks')">← Back to My Treks</a>
    <h4 class="my-3">Manage Trek</h4>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="message" class="alert alert-success">{{ message }}</div>

    <div v-if="trek" class="row g-3">
      <div class="col-lg-5">
        <div class="panel">
          <h5>{{ trek.name }}</h5>
          <table class="table table-sm mb-3">
            <tbody>
              <tr><td class="text-muted">Location</td><td>{{ trek.location }}</td></tr>
              <tr><td class="text-muted">Difficulty</td><td>{{ trek.difficulty }}</td></tr>
              <tr><td class="text-muted">Duration</td><td>{{ trek.duration }} Days</td></tr>
              <tr><td class="text-muted">Start Date</td><td>{{ fmtDate(trek.start_date) }}</td></tr>
              <tr><td class="text-muted">End Date</td><td>{{ fmtDate(trek.end_date) }}</td></tr>
              <tr><td class="text-muted">Total Slots</td><td>{{ trek.total_slots }}</td></tr>
              <tr><td class="text-muted">Available Slots</td><td>{{ trek.available_slots }}</td></tr>
              <tr><td class="text-muted">Status</td><td><StatusBadge :text="trek.status" /></td></tr>
              <tr><td class="text-muted">Progress</td><td><StatusBadge :text="trek.progress" /></td></tr>
            </tbody>
          </table>

          <div v-if="trek.status !== 'Completed'">
            <div class="row g-2 mb-3">
              <div class="col-6"><label class="form-label small">Available Slots</label><input v-model="slots" type="number" min="0" class="form-control" /></div>
              <div class="col-6"><label class="form-label small">Status</label>
                <select v-model="status" class="form-select"><option>Open</option><option>Closed</option></select></div>
            </div>
            <button class="btn btn-primary mb-3" @click="update">Update Trek</button>

            <div class="d-flex flex-wrap gap-2">
              <button class="btn btn-outline-warning btn-sm" :disabled="trek.progress === 'Started'" @click="mark('Started')">Mark as Started</button>
              <button class="btn btn-outline-warning btn-sm" :disabled="trek.progress === 'Ongoing'" @click="mark('Ongoing')">Mark as Ongoing</button>
              <button class="btn btn-outline-success btn-sm" @click="mark('Completed')">Mark as Completed</button>
            </div>
          </div>
          <div v-else class="alert alert-primary mb-0">✅ This trek is completed.</div>
        </div>
      </div>

      <div class="col-lg-7">
        <div class="panel">
          <h6 class="mb-3">Participants ({{ participants.length }})</h6>
          <div class="table-responsive">
            <table class="table align-middle mb-0">
              <thead><tr><th>#</th><th>Name</th><th>Email</th><th>Booking Date</th><th>Status</th><th></th></tr></thead>
              <tbody>
                <tr v-for="(p, i) in participants" :key="p.id">
                  <td>{{ i + 1 }}</td><td>{{ p.user_name }}</td><td>{{ p.user_email }}</td>
                  <td>{{ fmtDate(p.booking_date) }}</td><td><StatusBadge :text="p.status" /></td>
                  <td><button v-if="p.status === 'Booked'" class="btn btn-sm btn-outline-danger" @click="removeParticipant(p)">Remove</button></td>
                </tr>
                <tr v-if="!participants.length"><td colspan="6" class="text-center text-muted">No participants yet</td></tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
