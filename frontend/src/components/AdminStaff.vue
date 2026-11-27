<script setup>
import { ref, onMounted } from 'vue'
import { api } from '../api.js'
import StatusBadge from './StatusBadge.vue'

const staff = ref([])
const q = ref('')
const error = ref('')
const message = ref('')
const showForm = ref(false)
const editingId = ref(null)

const emptyForm = () => ({ name: '', email: '', contact: '', password: '', confirm: '', experience: '', specialization: '', status: 'Active' })
const form = ref(emptyForm())

async function load() {
  try {
    const data = await api('/admin/staff?q=' + encodeURIComponent(q.value))
    staff.value = data.staff
  } catch (e) {
    error.value = e.message
  }
}

function openAdd() {
  editingId.value = null
  form.value = emptyForm()
  showForm.value = true
  error.value = ''
  message.value = ''
}

function openEdit(s) {
  editingId.value = s.id
  form.value = { name: s.name, email: s.email, contact: s.contact || '', password: '', confirm: '',
                 experience: s.experience || '', specialization: s.specialization || '', status: s.status }
  showForm.value = true
  error.value = ''
  message.value = ''
}

async function save() {
  error.value = ''
  message.value = ''
  if (form.value.password !== form.value.confirm) {
    error.value = 'Password and Confirm Password do not match'
    return
  }
  try {
    if (editingId.value) {
      await api('/admin/staff/' + editingId.value, 'PUT', form.value)
      message.value = 'Staff updated'
    } else {
      await api('/admin/staff', 'POST', form.value)
      message.value = 'Trek staff created. They can now login with the email and password.'
    }
    showForm.value = false
    await load()
  } catch (e) {
    error.value = e.message
  }
}

async function toggle(s) {
  error.value = ''
  message.value = ''
  try {
    const action = s.status === 'Active' ? 'blacklist' : 'whitelist'
    const data = await api('/admin/staff/' + s.id + '/' + action, 'POST')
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
    <div class="d-flex justify-content-between align-items-center mb-3">
      <h4 class="mb-0">{{ showForm ? (editingId ? 'Edit Trekking Staff' : 'Create New Trekking Staff') : 'Trekking Staff List' }}</h4>
      <button v-if="!showForm" class="btn btn-primary" @click="openAdd">+ Create Staff</button>
    </div>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="message" class="alert alert-success">{{ message }}</div>

    <div v-if="showForm" class="panel">
      <div class="row g-3">
        <div class="col-md-6"><input v-model="form.name" class="form-control" placeholder="Full Name" /></div>
        <div class="col-md-6"><input v-model="form.email" type="email" class="form-control" placeholder="Email Address" :disabled="!!editingId" /></div>
        <div class="col-md-6"><input v-model="form.contact" class="form-control" placeholder="Contact Number" /></div>
        <div class="col-md-6"><input v-model="form.password" type="password" class="form-control" :placeholder="editingId ? 'New Password (optional)' : 'Password'" /></div>
        <div class="col-md-6"><input v-model="form.confirm" type="password" class="form-control" placeholder="Confirm Password" /></div>
        <div class="col-md-6"><input v-model="form.experience" class="form-control" placeholder="Experience (e.g., 5 years)" /></div>
        <div class="col-md-6"><input v-model="form.specialization" class="form-control" placeholder="Specialization (e.g., High Altitude, First Aid)" /></div>
        <div v-if="!editingId" class="col-md-6">
          <select v-model="form.status" class="form-select"><option>Active</option><option>Blacklisted</option></select>
        </div>
      </div>
      <div class="mt-3 d-flex gap-2">
        <button class="btn btn-outline-secondary" @click="showForm = false">Cancel</button>
        <button class="btn btn-primary" @click="save">{{ editingId ? 'Update Staff' : 'Create Staff' }}</button>
      </div>
      <div class="alert alert-primary small mt-3 mb-0">ℹ️ Give the staff member the email and password so they can login.</div>
    </div>

    <div v-else class="panel">
      <input v-model="q" class="form-control mb-3" placeholder="🔍 Search trekking staff by name or ID (example: TS001)..." @input="load" />
      <div class="table-responsive">
        <table class="table align-middle mb-0">
          <thead><tr><th>ID</th><th>Name</th><th>Email</th><th>Contact</th><th>Assigned Treks</th><th>Status</th><th>Action</th></tr></thead>
          <tbody>
            <tr v-for="s in staff" :key="s.id">
              <td>{{ s.code }}</td><td>{{ s.name }}</td><td>{{ s.email }}</td><td>{{ s.contact }}</td>
              <td class="small">{{ s.treks.join(', ') || '-' }}</td>
              <td><StatusBadge :text="s.status" /></td>
              <td class="text-nowrap">
                <button class="btn btn-sm btn-outline-primary me-1" @click="openEdit(s)">Edit</button>
                <button v-if="s.status === 'Active'" class="btn btn-sm btn-outline-danger" @click="toggle(s)">Blacklist</button>
                <button v-else class="btn btn-sm btn-outline-success" @click="toggle(s)">Whitelist</button>
              </td>
            </tr>
            <tr v-if="!staff.length"><td colspan="7" class="text-center text-muted">No staff found</td></tr>
          </tbody>
        </table>
      </div>
      <div class="alert alert-primary small mt-3 mb-0">ℹ️ Blacklisted staff cannot login or access the system.</div>
    </div>
  </div>
</template>
