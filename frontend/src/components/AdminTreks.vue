<script setup>
import { ref, computed, onMounted } from 'vue'
import { api, fmtDate } from '../api.js'
import StatusBadge from './StatusBadge.vue'

const treks = ref([])
const staffList = ref([])
const q = ref('')
const error = ref('')
const message = ref('')
const showForm = ref(false)
const editingId = ref(null)
const editingStatus = ref('')
const page = ref(1)
const pageSize = 6

const emptyForm = () => ({
  name: '', location: '', difficulty: 'Easy', total_slots: 10, status: 'Open',
  start_date: '', end_date: '', staff_id: '', description: ''
})
const form = ref(emptyForm())

const totalPages = computed(() => Math.max(1, Math.ceil(treks.value.length / pageSize)))
const pagedTreks = computed(() => treks.value.slice((page.value - 1) * pageSize, page.value * pageSize))
const statusOptions = computed(() =>
  editingStatus.value === 'Completed' ? ['Completed'] : ['Pending', 'Approved', 'Open', 'Closed'])

async function load() {
  try {
    const data = await api('/admin/treks?q=' + encodeURIComponent(q.value))
    treks.value = data.treks
    page.value = 1
  } catch (e) {
    error.value = e.message
  }
}

async function loadStaff() {
  const data = await api('/admin/staff')
  staffList.value = data.staff.filter((s) => s.status === 'Active')
}

function openAdd() {
  editingId.value = null
  editingStatus.value = ''
  form.value = emptyForm()
  showForm.value = true
  error.value = ''
  message.value = ''
}

function openEdit(t) {
  editingId.value = t.id
  editingStatus.value = t.status
  form.value = {
    name: t.name, location: t.location, difficulty: t.difficulty, total_slots: t.total_slots,
    status: t.status, start_date: t.start_date, end_date: t.end_date,
    staff_id: t.staff_id || '', description: t.description
  }
  showForm.value = true
  error.value = ''
  message.value = ''
}

async function save() {
  error.value = ''
  message.value = ''
  try {
    const body = { ...form.value, staff_id: form.value.staff_id || null }
    if (editingId.value) {
      await api('/admin/treks/' + editingId.value, 'PUT', body)
      message.value = 'Trek updated'
    } else {
      await api('/admin/treks', 'POST', body)
      message.value = 'Trek created'
    }
    showForm.value = false
    await load()
  } catch (e) {
    error.value = e.message
  }
}

async function remove(t) {
  if (!confirm('Remove "' + t.name + '"? Its bookings will also be deleted.')) return
  error.value = ''
  try {
    await api('/admin/treks/' + t.id, 'DELETE')
    message.value = 'Trek removed'
    await load()
  } catch (e) {
    error.value = e.message
  }
}

onMounted(() => {
  load()
  loadStaff()
})
</script>

<template>
  <div>
    <div class="d-flex justify-content-between align-items-center mb-3">
      <h4 class="mb-0">Treks</h4>
      <button class="btn btn-primary" @click="openAdd">+ Add New Trek</button>
    </div>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="message" class="alert alert-success">{{ message }}</div>

    <div v-if="showForm" class="panel mb-4">
      <h6 class="mb-3">{{ editingId ? 'Edit Trek' : 'Add New Trek' }}</h6>
      <div class="row g-3">
        <div class="col-md-6"><label class="form-label small">Trek Name</label><input v-model="form.name" class="form-control" /></div>
        <div class="col-md-6"><label class="form-label small">Location</label><input v-model="form.location" class="form-control" /></div>
        <div class="col-md-3"><label class="form-label small">Difficulty</label>
          <select v-model="form.difficulty" class="form-select"><option>Easy</option><option>Moderate</option><option>Hard</option></select></div>
        <div class="col-md-3"><label class="form-label small">Total Slots</label><input v-model="form.total_slots" type="number" min="1" class="form-control" /></div>
        <div class="col-md-3"><label class="form-label small">Start Date</label><input v-model="form.start_date" type="date" class="form-control" /></div>
        <div class="col-md-3"><label class="form-label small">End Date</label><input v-model="form.end_date" type="date" class="form-control" /></div>
        <div class="col-md-6"><label class="form-label small">Status</label>
          <select v-model="form.status" class="form-select"><option v-for="s in statusOptions" :key="s">{{ s }}</option></select></div>
        <div class="col-md-6"><label class="form-label small">Assigned Trek Staff</label>
          <select v-model="form.staff_id" class="form-select">
            <option value="">-- Not assigned --</option>
            <option v-for="s in staffList" :key="s.id" :value="s.id">{{ s.name }} ({{ s.code }})</option>
          </select></div>
        <div class="col-12"><label class="form-label small">Description</label><textarea v-model="form.description" rows="2" class="form-control"></textarea></div>
      </div>
      <div class="small text-muted mt-2">Duration is calculated automatically from the start and end dates.</div>
      <div class="mt-3 d-flex gap-2">
        <button class="btn btn-primary" @click="save">Save Trek</button>
        <button class="btn btn-outline-secondary" @click="showForm = false">Cancel</button>
      </div>
    </div>

    <div class="panel">
      <input v-model="q" class="form-control mb-3" placeholder="Search treks by name or ID..." @input="load" />
      <div class="table-responsive">
        <table class="table align-middle mb-0">
          <thead><tr><th>ID</th><th>Trek Name</th><th>Location</th><th>Difficulty</th><th>Dates</th><th>Slots</th><th>Status</th><th>Staff</th><th>Actions</th></tr></thead>
          <tbody>
            <tr v-for="t in pagedTreks" :key="t.id">
              <td>{{ t.id }}</td><td>{{ t.name }}</td><td>{{ t.location }}</td><td>{{ t.difficulty }}</td>
              <td class="small">{{ fmtDate(t.start_date) }} - {{ fmtDate(t.end_date) }}<br />({{ t.duration }} days)</td>
              <td>{{ t.available_slots }} / {{ t.total_slots }}</td>
              <td><StatusBadge :text="t.status" /></td>
              <td>{{ t.staff_name || '-' }}</td>
              <td class="text-nowrap">
                <button class="btn btn-sm btn-outline-primary me-1" title="Edit" @click="openEdit(t)">Edit</button>
                <button class="btn btn-sm btn-outline-danger" title="Remove" @click="remove(t)">Remove</button>
              </td>
            </tr>
            <tr v-if="!treks.length"><td colspan="9" class="text-center text-muted">No treks found</td></tr>
          </tbody>
        </table>
      </div>
      <div class="d-flex justify-content-end gap-1 mt-3">
        <button class="btn btn-sm btn-outline-secondary" :disabled="page === 1" @click="page--">‹</button>
        <button v-for="n in totalPages" :key="n" class="btn btn-sm" :class="n === page ? 'btn-primary' : 'btn-outline-secondary'" @click="page = n">{{ n }}</button>
        <button class="btn btn-sm btn-outline-secondary" :disabled="page === totalPages" @click="page++">›</button>
      </div>
    </div>
  </div>
</template>
