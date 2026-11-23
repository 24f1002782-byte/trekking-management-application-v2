<script setup>
import { inject } from 'vue'
const nav = inject('nav')
</script>

<template>
  <div class="panel">
    <h4>Welcome, {{ nav.user.name }}! 👋</h4>
    <p class="text-muted mb-0">
      You are logged in as <b>{{ nav.user.role }}</b>. This dashboard will be built in the next milestones.
    </p>
  </div>
</template>
