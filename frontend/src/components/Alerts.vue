<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { api, downloadFile } from '../api.js'

const alerts = ref([])
let timer = null

async function load() {
  try {
    const data = await api('/notifications')
    alerts.value = data.notifications
  } catch (e) {
    // ignore (the page shows its own errors)
  }
}

async function dismiss(n) {
  await api('/notifications/' + n.id + '/read', 'POST')
  load()
}

async function download(n) {
  await downloadFile('/export/download/' + n.id, n.link)
  dismiss(n)
}

onMounted(() => {
  load()
  timer = setInterval(load, 5000) // checks for new alerts every 5 seconds
})
onUnmounted(() => clearInterval(timer))
</script>

<template>
  <div>
    <div v-for="n in alerts" :key="n.id" class="alert alert-success d-flex justify-content-between align-items-center">
      <span>🔔 {{ n.message }}</span>
      <span>
        <button v-if="n.link" class="btn btn-sm btn-success me-2" @click="download(n)">⬇ Download CSV</button>
        <button class="btn btn-sm btn-outline-secondary" @click="dismiss(n)">Dismiss</button>
      </span>
    </div>
  </div>
</template>
