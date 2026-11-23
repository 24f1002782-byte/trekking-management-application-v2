<script setup>
const props = defineProps({ menu: Array, page: String, user: Object })
const emit = defineEmits(['navigate', 'logout'])

const roleNames = { admin: 'Admin', staff: 'Trek Staff', trekker: 'Trekker' }

// "treks-manage" keeps the "treks" menu item highlighted
function isActive(key) {
  return props.page === key || props.page.startsWith(key + '-')
}
</script>

<template>
  <div class="d-flex">
    <aside class="sidebar p-3 d-flex flex-column">
      <div class="brand">🏔️ Trekking Management Application</div>
      <nav>
        <button v-for="item in menu" :key="item.key" class="menu-item"
                :class="{ active: isActive(item.key) }" @click="emit('navigate', item.key)">
          {{ item.icon }} {{ item.label }}
        </button>
      </nav>
      <button class="menu-item mt-auto" @click="emit('logout')">🚪 Logout</button>
    </aside>

    <div class="flex-grow-1 main-area">
      <header class="topbar">
        <span class="fw-semibold">Trekking Management Application</span>
        <span>👤 {{ user.name }} <span class="text-muted small">({{ roleNames[user.role] }})</span></span>
      </header>
      <main class="p-4">
        <slot />
      </main>
    </div>
  </div>
</template>
