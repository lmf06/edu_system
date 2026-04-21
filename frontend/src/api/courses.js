import request from './index'

export const coursesApi = {
  list: (params) => request.get('/api/courses/', { params }),
  getById: (id) => request.get(`/api/courses/${id}`),
  create: (data) => request.post('/api/courses/', data),
  update: (id, d) => request.put(`/api/courses/${id}`, d),
  enroll: (id) => request.post(`/api/courses/${id}/enroll`),
  myCourses: () => request.get('/api/courses/my'),
}