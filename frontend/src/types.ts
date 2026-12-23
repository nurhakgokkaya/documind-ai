export type Language = "tr" | "en";

export interface HealthInfo {
  status: string;
  database_backend: string;
  has_server_gemini_key: boolean;
  model: string;
  embedding_model: string;
}

export interface SampleInfo {
  id: string;
  title: string;
  language: "en" | "tr";
  description: string;
  page_count: number;
}

export interface Notebook {
  id: string;
  title: string;
  description: string;
  color: string;
  document_count: number;
  created_at: string;
  updated_at: string;
}

export interface StudyDocument {
  id: string;
  notebook_id: string | null;
  title: string;
  file_name: string;
  mime_type: string;
  char_count: number;
  chunk_count: number;
  page_count: number;
  summary: string;
  embedding_model: string | null;
  created_at: string;
}

export interface ChunkDetail {
  id: string;
  document_id: string;
  document_title: string;
  chunk_index: number;
  page_number: number;
  content: string;
  has_embedding: boolean;
  created_at: string;
}

export interface Citation {
  index: number;
  chunk_id: string;
  document_id: string;
  document_title: string;
  page_number: number;
  score: number;
  excerpt: string;
  retrieval_method: string;
}

export interface ChatMessage {
  id: string;
  notebook_id: string | null;
  role: "user" | "assistant";
  content: string;
  mode: string;
  citations: Citation[];
  created_at: string;
}

export interface AskResponse {
  user_message: ChatMessage;
  assistant_message: ChatMessage;
  retrieval_method: string;
}
