import request from './index'

export const authApi = {
  login: (data) => request.post('/api/auth/login', data),
  register: (data) => request.post('/api/auth/register', data),
  getProfile: () => request.get('/api/auth/profile'),
  updateProfile: (data) => request.put('/api/auth/profile', data),
}