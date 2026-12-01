// Sidebar menu of every role. "key" must match the keys in pages.js
export const menus = {
  admin: [
    { key: 'dashboard', label: 'Dashboard', icon: '🏠' },
    { key: 'treks', label: 'Treks', icon: '⛰️' },
    { key: 'staff', label: 'Trekking Staff', icon: '🧭' },
    { key: 'users', label: 'Users (Trekkers)', icon: '👥' },
    { key: 'bookings', label: 'Bookings', icon: '🎫' },
    { key: 'search', label: 'Search', icon: '🔍' },
    { key: 'reports', label: 'Reports', icon: '📊' },
  ],
  staff: [
    { key: 'dashboard', label: 'Dashboard', icon: '🏠' },
    { key: 'treks', label: 'My Treks', icon: '⛰️' },
  ],
  trekker: [
    { key: 'dashboard', label: 'Dashboard', icon: '🏠' },
  ]
}
