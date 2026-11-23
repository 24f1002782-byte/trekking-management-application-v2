<script setup>
import { ref } from 'vue'
import { api } from '../api.js'

const emit = defineEmits(['show-login'])
const form = ref({ name: '', email: '', password: '', confirm: '', contact: '' })
const error = ref('')
const success = ref('')

async function register() {
  error.value = ''
  success.value = ''
  if (form.value.password !== form.value.confirm) {
    error.value = 'Password and Confirm Password do not match'
    return
  }
  try {
    const data = await api('/register', 'POST', form.value)
    success.value = data.message
    form.value = { name: '', email: '', password: '', confirm: '', contact: '' }
  } catch (e) {
    error.value = e.message
  }
}
</script>

<template>
  <div class="auth-page">
    <div class="auth-card p-4" style="max-width: 460px; width: 100%">
      <h4 class="text-center">Create User Account</h4>
      <p class="text-center text-muted small">Register as a Trekker</p>

      <div v-if="error" class="alert alert-danger py-2">{{ error }}</div>
      <div v-if="success" class="alert alert-success py-2">{{ success }}</div>

      <input v-model="form.name" class="form-control mb-3" placeholder="Full Name" />
      <input v-model="form.email" type="email" class="form-control mb-3" placeholder="Email address" />
      <input v-model="form.password" type="password" class="form-control mb-3" placeholder="Password (min 6 characters)" />
      <input v-model="form.confirm" type="password" class="form-control mb-3" placeholder="Confirm Password" />
      <input v-model="form.contact" class="form-control mb-3" placeholder="Contact Number" />
      <button class="btn btn-primary w-100" @click="register">Register</button>

      <p class="text-center small mt-3">
        Already have an account? <a href="#" @click.prevent="emit('show-login')">Login here</a>
      </p>
      <div class="alert alert-primary small mb-0">
        ℹ️ <b>Note:</b> Only Users (Trekkers) can register themselves. Trekking Staff are created by Admin.
      </div>
    </div>
  </div>
</template>
