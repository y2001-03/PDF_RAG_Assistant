import { apiClient } from "./client";
import type { AskResponse, UploadResponse } from "../types";

export async function uploadPdf(file: File): Promise<UploadResponse> {
  const formData = new FormData();
  formData.append("file", file);
  const { data } = await apiClient.post<UploadResponse>("/documents/upload", formData);
  return data;
}

export async function askQuestion(question: string): Promise<AskResponse> {
  const { data } = await apiClient.post<AskResponse>("/chat/ask", {
    question,
    top_k: 5
  });
  return data;
}
