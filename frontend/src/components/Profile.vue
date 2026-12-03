<script setup>
import { ref, inject } from 'vue'
import { api } from '../api.js'

const nav = inject('nav')
const form = ref({ name: nav.user.name, contact: nav.user.contact || '', current_password: '', new_password: '' })
const error = ref('')
const message = ref('')

async function save() {
  error.value = ''
  message.value = ''
  try {
    const data = await api('/profile', 'PUT', form.value)
    nav.setUser(data.user)
    form.value.current_password = ''
    form.value.new_password = ''
    message.value = data.message
  } catch (e) {
    error.value = e.message
  }
}
</script>

<template>
  <div>
    <h4 class="mb-3">{{ nav.user.role === 'admin' ? 'Settings' : 'Profile' }}</h4>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="message" class="alert alert-success">{{ message }}</div>
    <div class="panel" style="max-width: 520px">
      <label class="form-label small">Email (cannot be changed)</label>
      <input :value="nav.user.email" class="form-control mb-3" disabled />
      <label class="form-label small">Full Name</label>
      <input v-model="form.name" class="form-control mb-3" />
      <label class="form-label small">Contact Number</label>
      <input v-model="form.contact" class="form-control mb-3" />
      <hr />
      <p class="small text-muted">To change your password fill both boxes below (optional).</p>
      <input v-model="form.current_password" type="password" class="form-control mb-3" placeholder="Current password" />
      <input v-model="form.new_password" type="password" class="form-control mb-3" placeholder="New password (min 6 characters)" />
      <button class="btn btn-primary" @click="save">Save Profile</button>
    </div>
  </div>
</template>
