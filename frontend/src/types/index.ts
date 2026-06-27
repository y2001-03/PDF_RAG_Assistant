export interface UploadResponse {
  document_id: string;
  file_name: string;
  chunks_count: number;
  message: string;
}

export interface SourceItem {
  source_file: string;
  page_number: number;
  chunk_id: string;
}

export interface AskResponse {
  answer: string;
  sources: SourceItem[];
}

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}

