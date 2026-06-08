import axios from 'axios'

const api = axios.create({ baseURL: '/api' })

export const uploadDocument = (file, onProgress) => {
  const form = new FormData()
  form.append('file', file)
  return api.post('/documents/upload', form, {
    onUploadProgress: (e) => onProgress?.(Math.round((e.loaded / e.total) * 100)),
  })
}

export const listDocuments = () => api.get('/documents/')

export const deleteDocument = (id) => api.delete(`/documents/${id}`)

export const queryDocuments = (question, topK = 5) =>
  api.post('/query', { question, top_k: topK })
