<script setup>
import { ref } from 'vue'
import { api, saveSession, clearSession } from '../api.js'

const emit = defineEmits(['logged-in', 'show-register'])
const email = ref('')
const password = ref('')
const remember = ref(false)
const error = ref('')
const loading = ref(false)

async function login() {
  error.value = ''
  loading.value = true
  clearSession()
  try {
    const data = await api('/login', 'POST', { email: email.value, password: password.value })
    saveSession(data, remember.value)
    emit('logged-in', data.user)
  } catch (e) {
    error.value = e.message
  }
  loading.value = false
}
</script>

<template>
  <div class="auth-page">
    <div class="auth-card p-4" style="max-width: 820px; width: 100%">
      <div class="row g-4">
        <div class="col-md-6">
          <h3 class="text-primary fw-bold">🏔️ Trekking Management Application</h3>
          <p class="text-muted small mb-3">ROLES</p>
          <div class="role-box">🛡️ Admin</div>
          <div class="role-box">🧭 Trekking Staff</div>
          <div class="role-box">🥾 User (Trekker)</div>
        </div>
        <div class="col-md-6">
          <h4 class="text-center mb-1">Welcome Back!</h4>
          <p class="text-center text-muted small">Login to your account</p>

          <div v-if="error" class="alert alert-danger py-2">{{ error }}</div>

          <input v-model="email" type="email" class="form-control mb-3" placeholder="Email address" />
          <input v-model="password" type="password" class="form-control mb-3" placeholder="Password"
                 @keyup.enter="login" />
          <div class="form-check mb-3">
            <input id="remember" v-model="remember" type="checkbox" class="form-check-input" />
            <label for="remember" class="form-check-label small">Remember me</label>
          </div>
          <button class="btn btn-primary w-100" :disabled="loading" @click="login">Login</button>
          <p class="text-center small mt-3 mb-0">
            Don't have an account?<br />
            <a href="#" @click.prevent="emit('show-register')">Register as User (Trekker)</a>
          </p>
        </div>
      </div>
      <div class="alert alert-primary small mt-4 mb-0">
        ℹ️ <b>Note:</b> Only Users (Trekkers) can register themselves. Trekking Staff are created by Admin.
      </div>
    </div>
  </div>
</template>
