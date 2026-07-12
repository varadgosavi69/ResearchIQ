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

export const streamQuery = async (question, history, topK = 5, onToken, onDone, onError) => {
  try {
    const res = await fetch('/api/query/stream', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question, history, top_k: topK }),
    })

    if (!res.ok) {
      const err = await res.json().catch(() => ({}))
      onError?.(err.detail || `Request failed (${res.status})`)
      return
    }

    const reader = res.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break

      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')
      buffer = lines.pop()

      for (const line of lines) {
        if (!line.startsWith('data: ')) continue
        try {
          const data = JSON.parse(line.slice(6))
          if (data.error) { onError?.(data.error); return }
          if (data.token) onToken?.(data.token)
          if (data.done) onDone?.(data.citations ?? [])
        } catch { /* skip malformed lines */ }
      }
    }
  } catch (e) {
    onError?.(e.message || 'Connection error')
  }
}
