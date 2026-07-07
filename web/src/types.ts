export type AgentTaskStatus =
  | 'CREATED'
  | 'QUEUED'
  | 'RUNNING'
  | 'SUCCESS'
  | 'FAILED'
  | 'TIMEOUT'
  | 'CANCELED'

export interface RiskItem {
  level: 'low' | 'medium' | 'high'
  message: string
}

export interface AgentResult {
  summary?: string
  signals?: unknown[]
  risks?: RiskItem[]
  suggestions?: string[]
  raw_report_markdown?: string
}

export interface AgentTask {
  taskId: string
  domain: string
  question: string
  taskType: string
  status: AgentTaskStatus
  result?: AgentResult
  errorMessage?: string
  createdAt: string
  updatedAt: string
}

export interface CreateTaskPayload {
  domain: string
  question: string
  taskType: string
}
