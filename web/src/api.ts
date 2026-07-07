import type { AgentTask, CreateTaskPayload } from './types'

const apiBase = import.meta.env.VITE_API_BASE_URL ?? '/api'

async function request<T>(url: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${apiBase}${url}`, {
    headers: {
      'Content-Type': 'application/json',
      ...(init?.headers ?? {}),
    },
    ...init,
  })

  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`)
  }

  return response.json() as Promise<T>
}

export function createTask(payload: CreateTaskPayload): Promise<AgentTask> {
  return request<AgentTask>('/tasks', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function listTasks(): Promise<AgentTask[]> {
  return request<AgentTask[]>('/tasks')
}

export function getTask(taskId: string): Promise<AgentTask> {
  return request<AgentTask>(`/tasks/${taskId}`)
}
