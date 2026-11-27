<script setup>
import { ref, onMounted } from 'vue'
import { api } from '../api.js'
import StatusBadge from './StatusBadge.vue'

const users = ref([])
const q = ref('')
const error = ref('')
const message = ref('')

async function load() {
  try {
    const data = await api('/admin/users?q=' + encodeURIComponent(q.value))
    users.value = data.users
  } catch (e) {
    error.value = e.message
  }
}

async function toggle(u) {
  error.value = ''
  message.value = ''
  try {
    const action = u.status === 'Active' ? 'blacklist' : 'whitelist'
    const data = await api('/admin/users/' + u.id + '/' + action, 'POST')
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
    <h4 class="mb-3">Users (Trekkers)</h4>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="message" class="alert alert-success">{{ message }}</div>
    <div class="panel">
      <input v-model="q" class="form-control mb-3" placeholder="🔍 Search users by name or ID (example: U001)..." @input="load" />
      <div class="table-responsive">
        <table class="table align-middle mb-0">
          <thead><tr><th>ID</th><th>Name</th><th>Email</th><th>Contact</th><th>Status</th><th>Action</th></tr></thead>
          <tbody>
            <tr v-for="u in users" :key="u.id">
              <td>{{ u.code }}</td><td>{{ u.name }}</td><td>{{ u.email }}</td><td>{{ u.contact }}</td>
              <td><StatusBadge :text="u.status" /></td>
              <td>
                <button v-if="u.status === 'Active'" class="btn btn-sm btn-outline-danger" @click="toggle(u)">Blacklist</button>
                <button v-else class="btn btn-sm btn-outline-success" @click="toggle(u)">Whitelist</button>
              </td>
            </tr>
            <tr v-if="!users.length"><td colspan="6" class="text-center text-muted">No users found</td></tr>
          </tbody>
        </table>
      </div>
      <div class="alert alert-primary small mt-3 mb-0">ℹ️ Blacklisted users cannot login or book treks.</div>
    </div>
  </div>
</template>
