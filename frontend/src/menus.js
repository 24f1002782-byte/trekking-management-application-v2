// Sidebar menu of every role. "key" must match the keys in pages.js
export const menus = {
  admin: [
    { key: 'dashboard', label: 'Dashboard' },
    { key: 'treks', label: 'Treks' },
    { key: 'staff', label: 'Trekking Staff' },
    { key: 'users', label: 'Users (Trekkers)' },
    { key: 'bookings', label: 'Bookings' },
    { key: 'history', label: 'History' },
    { key: 'search', label: 'Search' },
    { key: 'reports', label: 'Reports' },
    { key: 'settings', label: 'Settings' }
  ],
  staff: [
    { key: 'dashboard', label: 'Dashboard' },
    { key: 'treks', label: 'My Treks' },
    { key: 'participants', label: 'Participants' },
    { key: 'profile', label: 'Profile' }
  ],
  trekker: [
    { key: 'dashboard', label: 'Dashboard' },
    { key: 'browse', label: 'Browse Treks' },
    { key: 'bookings', label: 'My Bookings' },
    { key: 'history', label: 'History' },
    { key: 'profile', label: 'Profile' }
  ]
}
