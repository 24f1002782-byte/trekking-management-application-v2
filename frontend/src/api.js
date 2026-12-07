// Small helper used by every page to talk to the Flask API

export function getToken() {
  return localStorage.getItem('token') || sessionStorage.getItem('token')
}

export function getUser() {
  const text = localStorage.getItem('user') || sessionStorage.getItem('user')
  return text ? JSON.parse(text) : null
}

export function saveSession(data, remember) {
  const store = remember ? localStorage : sessionStorage
  store.setItem('token', data.token)
  store.setItem('user', JSON.stringify(data.user))
}

export function updateStoredUser(user) {
  const store = localStorage.getItem('token') ? localStorage : sessionStorage
  store.setItem('user', JSON.stringify(user))
}

export function clearSession() {
  localStorage.clear()
  sessionStorage.clear()
}

export async function api(path, method = 'GET', body = null) {
  const token = getToken()
  const headers = {}
  if (body) headers['Content-Type'] = 'application/json'
  if (token) headers['Authorization'] = 'Bearer ' + token

  const response = await fetch('/api' + path, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined
  })

  let data = {}
  try {
    data = await response.json()
  } catch (e) {
    // response had no JSON
  }

  // token expired -> go back to login page
  if (response.status === 401 && token) {
    clearSession()
    window.location.reload()
  }
  if (!response.ok) {
    throw new Error(data.error || data.msg || 'Something went wrong')
  }
  return data
}

// 2026-05-20  ->  20 May 2026
export function fmtDate(text) {
  if (!text) return '-'
  const date = new Date(text.length === 10 ? text + 'T00:00:00' : text)
  return date.toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' })
}

// Downloads a file from the API (the login token must be sent, so we use fetch)
export async function downloadFile(path, filename) {
  const response = await fetch('/api' + path, { headers: { Authorization: 'Bearer ' + getToken() } })
  if (!response.ok) throw new Error('Download failed')
  const blob = await response.blob()
  const link = document.createElement('a')
  link.href = URL.createObjectURL(blob)
  link.download = filename
  link.click()
}
