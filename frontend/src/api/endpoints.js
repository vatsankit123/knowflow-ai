// Thin wrappers over the backend contract in design/api-design.md.
// No business or authorization logic lives here: the backend decides.
import client from './client'

const data = (response) => response.data

export const authApi = {
  login: (email, password) => client.post('/auth/login', { email, password }).then(data),
  me: () => client.get('/auth/me').then(data),
}

export const categoriesApi = {
  list: () => client.get('/categories').then(data),
  create: (payload) => client.post('/categories', payload).then(data),
  update: (id, payload) => client.patch(`/categories/${id}`, payload).then(data),
  deactivate: (id) => client.delete(`/categories/${id}`).then(data),
}

export const articlesApi = {
  list: (params) => client.get('/articles', { params }).then(data),
  get: (id) => client.get(`/articles/${id}`).then(data),
  create: (payload) => client.post('/articles', payload).then(data),
  update: (id, payload) => client.patch(`/articles/${id}`, payload).then(data),
  publish: (id) => client.post(`/articles/${id}/publish`).then(data),
  archive: (id) => client.post(`/articles/${id}/archive`).then(data),
  remove: (id) => client.delete(`/articles/${id}`).then(data),
}

export const versionsApi = {
  list: (articleId) => client.get(`/articles/${articleId}/versions`).then(data),
  get: (articleId, versionNumber) =>
    client.get(`/articles/${articleId}/versions/${versionNumber}`).then(data),
}

export const agentApi = {
  ask: (question) => client.post('/agent/ask', { question }).then(data),
}
