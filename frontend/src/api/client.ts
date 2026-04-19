import type { Analysis, UploadResponse } from "../types";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";

async function parseJson<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: "Request failed" }));
    throw new Error(error.detail ?? "Request failed");
  }
  return response.json() as Promise<T>;
}

export async function uploadResume(file: File): Promise<UploadResponse> {
  const formData = new FormData();
  formData.append("file", file);
  const response = await fetch(`${API_BASE_URL}/resumes/upload`, {
    method: "POST",
    body: formData,
  });
  return parseJson<UploadResponse>(response);
}

export async function parseResume(id: string): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/resumes/${id}/parse`, {
    method: "POST",
  });
  await parseJson<unknown>(response);
}

export async function analyzeResume(id: string, jobDescription: string): Promise<Analysis> {
  const response = await fetch(`${API_BASE_URL}/resumes/${id}/analyze`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ job_description: jobDescription }),
  });
  return parseJson<Analysis>(response);
}
