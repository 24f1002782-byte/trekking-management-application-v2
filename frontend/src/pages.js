// Connects a menu key to the page (component) that is shown
import Welcome from './components/Welcome.vue'
import AdminDashboard from './components/AdminDashboard.vue'
import AdminTreks from './components/AdminTreks.vue'
import AdminStaff from './components/AdminStaff.vue'
import AdminUsers from './components/AdminUsers.vue'
import AdminBookings from './components/AdminBookings.vue'
import AdminSearch from './components/AdminSearch.vue'
import AdminReports from './components/AdminReports.vue'
import StaffDashboard from './components/StaffDashboard.vue'
import StaffTreks from './components/StaffTreks.vue'
import StaffManageTrek from './components/StaffManageTrek.vue'

export const pages = {
  admin: {
    dashboard: AdminDashboard,
    treks: AdminTreks,
    staff: AdminStaff,
    users: AdminUsers,
    bookings: AdminBookings,
    search: AdminSearch,
    reports: AdminReports,
  },
  staff: {
    dashboard: StaffDashboard,
    treks: StaffTreks,
    'treks-manage': StaffManageTrek,
  },
  trekker: {
    dashboard: Welcome,
  }
}
