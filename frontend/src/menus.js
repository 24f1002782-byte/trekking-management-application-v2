// Sidebar menu of every role. "key" must match the keys in pages.js
export const menus = {
  admin: [
    { key: 'dashboard', label: 'Dashboard', icon: '🏠' },
    { key: 'treks', label: 'Treks', icon: '⛰️' },
    { key: 'staff', label: 'Trekking Staff', icon: '🧭' },
    { key: 'users', label: 'Users (Trekkers)', icon: '👥' },
    { key: 'bookings', label: 'Bookings', icon: '🎫' },
    { key: 'history', label: 'History', icon: '🕘' },
    { key: 'search', label: 'Search', icon: '🔍' },
    { key: 'reports', label: 'Reports', icon: '📊' },
    { key: 'settings', label: 'Settings', icon: '⚙️' }
  ],
  staff: [
    { key: 'dashboard', label: 'Dashboard', icon: '🏠' },
    { key: 'treks', label: 'My Treks', icon: '⛰️' },
    { key: 'participants', label: 'Participants', icon: '👥' },
    { key: 'profile', label: 'Profile', icon: '👤' }
  ],
  trekker: [
    { key: 'dashboard', label: 'Dashboard', icon: '🏠' },
    { key: 'browse', label: 'Browse Treks', icon: '🔎' },
    { key: 'bookings', label: 'My Bookings', icon: '🎫' },
    { key: 'history', label: 'History', icon: '🕘' },
    { key: 'profile', label: 'Profile', icon: '👤' }
  ]
}
