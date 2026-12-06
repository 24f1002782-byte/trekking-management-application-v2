// Connects a menu key to the page (component) that is shown
import AdminDashboard from './components/AdminDashboard.vue'
import AdminTreks from './components/AdminTreks.vue'
import AdminStaff from './components/AdminStaff.vue'
import AdminUsers from './components/AdminUsers.vue'
import AdminBookings from './components/AdminBookings.vue'
import AdminSearch from './components/AdminSearch.vue'
import AdminReports from './components/AdminReports.vue'
import AdminHistory from './components/AdminHistory.vue'
import StaffDashboard from './components/StaffDashboard.vue'
import StaffTreks from './components/StaffTreks.vue'
import StaffManageTrek from './components/StaffManageTrek.vue'
import StaffParticipants from './components/StaffParticipants.vue'
import UserDashboard from './components/UserDashboard.vue'
import BrowseTreks from './components/BrowseTreks.vue'
import MyBookings from './components/MyBookings.vue'
import History from './components/History.vue'
import Profile from './components/Profile.vue'

export const pages = {
  admin: {
    dashboard: AdminDashboard,
    treks: AdminTreks,
    staff: AdminStaff,
    users: AdminUsers,
    bookings: AdminBookings,
    history: AdminHistory,
    search: AdminSearch,
    reports: AdminReports,
    settings: Profile
  },
  staff: {
    dashboard: StaffDashboard,
    treks: StaffTreks,
    'treks-manage': StaffManageTrek,
    participants: StaffParticipants,
    profile: Profile
  },
  trekker: {
    dashboard: UserDashboard,
    browse: BrowseTreks,
    bookings: MyBookings,
    history: History,
    profile: Profile
  }
}
