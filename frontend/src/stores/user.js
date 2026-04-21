import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '@/api/auth'
import router from '@/router'

export const useUserStore = defineStore('user', () => {
  const user = ref(null)
  const accessToken = ref(localStorage.getItem('access_token') || '')
  const refreshToken = ref(localStorage.getItem('refresh_token') || '')

  const isLoggedIn = computed(() => !!accessToken.value)
  const isStudent = computed(() => user.value?.role === 'student')
  const isTeacher = computed(() => user.value?.role === 'teacher')

  async function login(credentials) {
    const res = await authApi.login(credentials)
    const { user: u, access_token, refresh_token } = res.data
    user.value = u
    accessToken.value = access_token
    refreshToken.value = refresh_token
    localStorage.setItem('access_token', access_token)
    localStorage.setItem('refresh_token', refresh_token)
    localStorage.setItem('user_role', u.role)
    return u
  }

  async function fetchProfile() {
    const res = await authApi.getProfile()
    user.value = res.data
  }

  function logout() {
    user.value = null
    accessToken.value = ''
    refreshToken.value = ''
    localStorage.clear()
    router.push('/login')
  }

  return { user, accessToken, isLoggedIn, isStudent, isTeacher, login, fetchProfile, logout }
})