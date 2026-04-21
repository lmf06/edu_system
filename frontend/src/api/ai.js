import request from './index'

export const aiApi = {
  gradeSubmission: (submissionId) => request.post(`/api/ai/grade/${submissionId}`),
  chat: (data) => request.post('/api/ai/chat', data),
  recommend: (userId) => request.get(`/api/ai/recommend/${userId}`),
}