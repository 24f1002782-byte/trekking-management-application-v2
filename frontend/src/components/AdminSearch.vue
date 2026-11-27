<script setup>
import { ref } from 'vue'
import { api } from '../api.js'
import StatusBadge from './StatusBadge.vue'

const q = ref('')
const result = ref(null)
const error = ref('')

async function search() {
  error.value = ''
  try {
    result.value = await api('/admin/search?q=' + encodeURIComponent(q.value))
  } catch (e) {
    error.value = e.message
  }
}
</script>

<template>
  <div>
    <h4 class="mb-3">Search</h4>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div class="panel mb-4">
      <div class="input-group">
        <input v-model="q" class="form-control" placeholder="Search treks, staff or users by name or ID..." @keyup.enter="search" />
        <button class="btn btn-primary" @click="search">Search</button>
      </div>
    </div>

    <div v-if="result">
      <div class="panel mb-3">
        <h6>Treks ({{ result.treks.length }})</h6>
        <table class="table mb-0"><tbody>
          <tr v-for="t in result.treks" :key="t.id"><td>{{ t.id }}</td><td>{{ t.name }}</td><td>{{ t.location }}</td><td><StatusBadge :text="t.status" /></td></tr>
          <tr v-if="!result.treks.length"><td class="text-muted">No treks found</td></tr>
        </tbody></table>
      </div>
      <div class="panel mb-3">
        <h6>Trekking Staff ({{ result.staff.length }})</h6>
        <table class="table mb-0"><tbody>
          <tr v-for="s in result.staff" :key="s.id"><td>{{ s.code }}</td><td>{{ s.name }}</td><td>{{ s.email }}</td><td><StatusBadge :text="s.status" /></td></tr>
          <tr v-if="!result.staff.length"><td class="text-muted">No staff found</td></tr>
        </tbody></table>
      </div>
      <div class="panel">
        <h6>Users ({{ result.users.length }})</h6>
        <table class="table mb-0"><tbody>
          <tr v-for="u in result.users" :key="u.id"><td>{{ u.code }}</td><td>{{ u.name }}</td><td>{{ u.email }}</td><td><StatusBadge :text="u.status" /></td></tr>
          <tr v-if="!result.users.length"><td class="text-muted">No users found</td></tr>
        </tbody></table>
      </div>
    </div>
  </div>
</template>
