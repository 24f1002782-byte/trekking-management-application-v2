<script setup>
import { ref, onMounted, inject } from 'vue'
import { api, fmtDate } from '../api.js'
import StatusBadge from './StatusBadge.vue'

const nav = inject('nav')
const treks = ref([])
const error = ref('')

onMounted(async () => {
  try {
    const data = await api('/staff/treks')
    treks.value = data.treks
  } catch (e) {
    error.value = e.message
  }
})
</script>

<template>
  <div>
    <h4 class="mb-3">My Treks</h4>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div class="panel">
      <div class="table-responsive">
        <table class="table align-middle mb-0">
          <thead><tr><th>Trek</th><th>Location</th><th>Difficulty</th><th>Dates</th><th>Registered</th><th>Slots Left</th><th>Status</th><th>Progress</th><th></th></tr></thead>
          <tbody>
            <tr v-for="t in treks" :key="t.id">
              <td>{{ t.name }}</td><td>{{ t.location }}</td><td>{{ t.difficulty }}</td>
              <td class="small">{{ fmtDate(t.start_date) }} - {{ fmtDate(t.end_date) }}</td>
              <td>{{ t.registered }}</td><td>{{ t.available_slots }}</td>
              <td><StatusBadge :text="t.status" /></td><td><StatusBadge :text="t.progress" /></td>
              <td><button class="btn btn-sm btn-primary" @click="nav.go('treks-manage', { id: t.id })">Manage</button></td>
            </tr>
            <tr v-if="!treks.length"><td colspan="9" class="text-center text-muted">No treks assigned to you yet</td></tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>
