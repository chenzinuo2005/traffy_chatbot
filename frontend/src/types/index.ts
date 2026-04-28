export interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  imageUrl?: string
  streaming?: boolean
  timestamp: number
  hasError?: boolean
  retryCount?: number
}