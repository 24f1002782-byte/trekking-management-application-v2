// Connects a menu key to the page (component) that is shown
import Welcome from './components/Welcome.vue'

export const pages = {
  admin: {
    dashboard: Welcome,
  },
  staff: {
    dashboard: Welcome,
  },
  trekker: {
    dashboard: Welcome,
  }
}
