import apiClient from './client'

export const poisApi = {
  getAll: async (params = {}) => {
    const response = await apiClient.get('/api/pois', { params })
    return response.data
  },

  getById: async (id) => {
    const response = await apiClient.get(`/api/pois/${id}`)
    return response.data
  },

  create: async (data) => {
    const response = await apiClient.post('/api/pois', data)
    return response.data
  },

  getStats: async () => {
    const response = await apiClient.get('/api/pois/stats')
    return response.data
  }
}