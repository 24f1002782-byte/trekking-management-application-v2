<script setup>
import { ref, reactive, provide, computed } from 'vue'
import Login from './components/Login.vue'
import Register from './components/Register.vue'
import Layout from './components/Layout.vue'
import { menus } from './menus.js'
import { pages } from './pages.js'
import { getUser, clearSession, updateStoredUser } from './api.js'

// "nav" is shared with every page (page name, parameters, logged in user)
const nav = reactive({ user: getUser(), page: 'dashboard', params: {} })
nav.go = (page, params = {}) => {
  nav.page = page
  nav.params = params
}
nav.setUser = (user) => {
  nav.user = user
  updateStoredUser(user)
}
provide('nav', nav)

const screen = ref('login') // login or register

function onLoggedIn(user) {
  nav.user = user
  nav.page = 'dashboard' // every role starts on its own dashboard
  nav.params = {}
}

function logout() {
  clearSession()
  nav.user = null
  screen.value = 'login'
}

const currentPage = computed(() => (nav.user ? pages[nav.user.role][nav.page] : null))
</script>

<template>
  <div v-if="!nav.user">
    <Login v-if="screen === 'login'" @logged-in="onLoggedIn" @show-register="screen = 'register'" />
    <Register v-else @show-login="screen = 'login'" />
  </div>

  <Layout v-else :menu="menus[nav.user.role]" :page="nav.page" :user="nav.user"
          @navigate="nav.go" @logout="logout">
    <component :is="currentPage" :key="nav.page + JSON.stringify(nav.params)" />
  </Layout>
</template>
