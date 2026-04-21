import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '@/router'

const request = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000',
  timeout: 15000,
  headers: { 'Content-Type': 'application/json' },
})

// 请求拦截器 - 自动附加 JWT Token
request.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// 响应拦截器 - 统一错误处理 + Token 刷新
request.interceptors.response.use(
  (response) => {
    const { data } = response
    if (data.code && data.code !== 200) {
      ElMessage.error(data.msg || '请求失败')
      return Promise.reject(data)
    }
    return data
  },
  async (error) => {
    const { response } = error
    if (response?.status === 401) {
      // 尝试刷新 Token
      const refreshToken = localStorage.getItem('refresh_token')
      if (refreshToken) {
        try {
          const res = await axios.post('/api/auth/refresh', {}, {
            baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000',
            headers: { Authorization: `Bearer ${refreshToken}` }
          })
          const newToken = res.data.data.access_token
          localStorage.setItem('access_token', newToken)
          error.config.headers['Authorization'] = `Bearer ${newToken}`
          return request(error.config)
        } catch {
          localStorage.clear()
          router.push('/login')
        }
      } else {
        localStorage.clear()
        router.push('/login')
      }
    } else if (response?.status === 403) {
      ElMessage.error('权限不足')
    } else {
      ElMessage.error(response?.data?.msg || '网络错误')
    }
    return Promise.reject(error)
  }
)

export default request