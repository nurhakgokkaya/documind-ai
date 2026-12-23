import type {
  AskResponse,
  ChatMessage,
  ChunkDetail,
  HealthInfo,
  Language,
  Notebook,
  SampleInfo,
  StudyDocument,
} from "../types";

const BASE = "/api";

function authHeaders(apiKey: string, extra?: Record<string, string>): Record<string, string> {
  const headers: Record<string, string> = { ...extra };
  const trimmed = apiKey.trim();
  if (trimmed) {
    headers["X-Gemini-Api-Key"] = trimmed;
  }
  return headers;
}

async function handleResponse<T>(resp: Response): Promise<T> {
  if (!resp.ok) {
    let message = `Request failed (${resp.status})`;
    try {
      const data = (await resp.json()) as { detail?: string };
      if (data.detail) {
        message = data.detail;
      }
    } catch {
      // keep default message
    }
    throw new Error(message);
  }
  if (resp.status === 204) {
    return undefined as T;
  }
  return (await resp.json()) as T;
}

export const api = {
  health: () => fetch(`${BASE}/health`).then((r) => handleResponse<HealthInfo>(r)),

  samples: () => fetch(`${BASE}/samples`).then((r) => handleResponse<SampleInfo[]>(r)),

  listNotebooks: () => fetch(`${BASE}/notebooks`).then((r) => handleResponse<Notebook[]>(r)),

  createNotebook: (payload: { title: string; description: string; color: string }) =>
    fetch(`${BASE}/notebooks`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }).then((r) => handleResponse<Notebook>(r)),

  deleteNotebook: (id: string) =>
    fetch(`${BASE}/notebooks/${encodeURIComponent(id)}`, { method: "DELETE" }).then((r) =>
      handleResponse<void>(r)
    ),

  listDocuments: (notebookId: string | null) => {
    const qs = notebookId ? `?notebook_id=${encodeURIComponent(notebookId)}` : "";
    return fetch(`${BASE}/documents${qs}`).then((r) => handleResponse<StudyDocument[]>(r));
  },

  uploadDocument: (file: File, notebookId: string | null, apiKey: string, title?: string) => {
    const form = new FormData();
    form.append("file", file);
    if (notebookId) form.append("notebook_id", notebookId);
    if (title) form.append("title", title);
    return fetch(`${BASE}/documents/upload`, {
      method: "POST",
      headers: authHeaders(apiKey),
      body: form,
    }).then((r) => handleResponse<StudyDocument>(r));
  },

  createTextDocument: (
    payload: { title: string; content: string; notebook_id: string | null },
    apiKey: string
  ) =>
    fetch(`${BASE}/documents/text`, {
      method: "POST",
      headers: authHeaders(apiKey, { "Content-Type": "application/json" }),
      body: JSON.stringify(payload),
    }).then((r) => handleResponse<StudyDocument>(r)),

  importSample: (sampleId: string, notebookId: string | null, apiKey: string) =>
    fetch(`${BASE}/documents/sample`, {
      method: "POST",
      headers: authHeaders(apiKey, { "Content-Type": "application/json" }),
      body: JSON.stringify({ sample_id: sampleId, notebook_id: notebookId }),
    }).then((r) => handleResponse<StudyDocument>(r)),

  getDocumentChunks: (documentId: string) =>
    fetch(`${BASE}/documents/${encodeURIComponent(documentId)}/chunks`).then((r) =>
      handleResponse<ChunkDetail[]>(r)
    ),

  deleteDocument: (documentId: string) =>
    fetch(`${BASE}/documents/${encodeURIComponent(documentId)}`, { method: "DELETE" }).then((r) =>
      handleResponse<void>(r)
    ),

  getChunk: (chunkId: string) =>
    fetch(`${BASE}/chunks/${encodeURIComponent(chunkId)}`).then((r) =>
      handleResponse<ChunkDetail>(r)
    ),

  listMessages: (notebookId: string | null) => {
    const qs = notebookId ? `?notebook_id=${encodeURIComponent(notebookId)}` : "";
    return fetch(`${BASE}/messages${qs}`).then((r) => handleResponse<ChatMessage[]>(r));
  },

  clearMessages: (notebookId: string | null) => {
    const qs = notebookId ? `?notebook_id=${encodeURIComponent(notebookId)}` : "";
    return fetch(`${BASE}/messages${qs}`, { method: "DELETE" }).then((r) =>
      handleResponse<void>(r)
    );
  },

  ask: (
    payload: {
      question: string;
      notebook_id: string | null;
      document_ids: string[] | null;
      lang: Language;
    },
    apiKey: string
  ) =>
    fetch(`${BASE}/ask`, {
      method: "POST",
      headers: authHeaders(apiKey, { "Content-Type": "application/json" }),
      body: JSON.stringify(payload),
    }).then((r) => handleResponse<AskResponse>(r)),
};
