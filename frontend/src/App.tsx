import { useCallback, useEffect, useState } from "react";
import { BookOpenText, FileSearch, PanelLeft, Settings } from "lucide-react";

import { ChatPanel } from "./components/ChatPanel";
import { NotebookModal, PasteNoteModal, SettingsModal } from "./components/Modals";
import { Sidebar } from "./components/Sidebar";
import { SourceInspector } from "./components/SourceInspector";
import { api } from "./lib/api";
import { copy } from "./lib/i18n";
import type {
  ChatMessage,
  ChunkDetail,
  Citation,
  HealthInfo,
  Language,
  Notebook,
  SampleInfo,
  StudyDocument,
} from "./types";

const SESSION_KEY_STORAGE = "documind_session_gemini_key";

export default function App() {
  const [lang, setLang] = useState<Language>("tr");
  const [health, setHealth] = useState<HealthInfo | null>(null);
  const [samples, setSamples] = useState<SampleInfo[]>([]);
  const [notebooks, setNotebooks] = useState<Notebook[]>([]);
  const [activeNotebookId, setActiveNotebookId] = useState<string | null>(null);
  const [documents, setDocuments] = useState<StudyDocument[]>([]);
  const [selectedDocIds, setSelectedDocIds] = useState<string[]>([]);
  const [messages, setMessages] = useState<ChatMessage[]>([]);

  const [sessionApiKey, setSessionApiKey] = useState<string>(
    () => window.sessionStorage.getItem(SESSION_KEY_STORAGE) ?? ""
  );

  const [uploading, setUploading] = useState(false);
  const [asking, setAsking] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [activeCitation, setActiveCitation] = useState<Citation | null>(null);
  const [activeChunk, setActiveChunk] = useState<ChunkDetail | null>(null);
  const [inspectedDoc, setInspectedDoc] = useState<StudyDocument | null>(null);
  const [docChunks, setDocChunks] = useState<ChunkDetail[]>([]);
  const [inspectorLoading, setInspectorLoading] = useState(false);

  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [inspectorOpen, setInspectorOpen] = useState(false);
  const [showNotebookModal, setShowNotebookModal] = useState(false);
  const [showPasteModal, setShowPasteModal] = useState(false);
  const [showSettingsModal, setShowSettingsModal] = useState(false);

  const t = copy[lang];
  const hasActiveKey = Boolean(sessionApiKey.trim() || health?.has_server_gemini_key);

  const refreshNotebooks = useCallback(async () => {
    const nbs = await api.listNotebooks();
    setNotebooks(nbs);
  }, []);

  const refreshWorkspace = useCallback(async (notebookId: string | null) => {
    const [docs, msgs] = await Promise.all([
      api.listDocuments(notebookId),
      api.listMessages(notebookId),
    ]);
    setDocuments(docs);
    setMessages(msgs);
    setSelectedDocIds((prev) => prev.filter((id) => docs.some((d) => d.id === id)));
  }, []);

  useEffect(() => {
    Promise.all([api.health(), api.samples(), api.listNotebooks()])
      .then(([h, s, nbs]) => {
        setHealth(h);
        setSamples(s);
        setNotebooks(nbs);
      })
      .catch((err: Error) => setError(err.message));
  }, []);

  useEffect(() => {
    refreshWorkspace(activeNotebookId).catch((err: Error) => setError(err.message));
  }, [activeNotebookId, refreshWorkspace]);

  const handleSaveApiKey = (nextKey: string) => {
    setSessionApiKey(nextKey);
    if (nextKey) {
      window.sessionStorage.setItem(SESSION_KEY_STORAGE, nextKey);
    } else {
      window.sessionStorage.removeItem(SESSION_KEY_STORAGE);
    }
  };

  const handleCreateNotebook = async (title: string, description: string, color: string) => {
    try {
      setError(null);
      const created = await api.createNotebook({ title, description, color });
      await refreshNotebooks();
      setActiveNotebookId(created.id);
      setShowNotebookModal(false);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    }
  };

  const handleDeleteNotebook = async (id: string) => {
    try {
      setError(null);
      await api.deleteNotebook(id);
      if (activeNotebookId === id) {
        setActiveNotebookId(null);
      }
      await refreshNotebooks();
      await refreshWorkspace(activeNotebookId === id ? null : activeNotebookId);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    }
  };

  const handleUploadFile = async (file: File) => {
    try {
      setError(null);
      setUploading(true);
      await api.uploadDocument(file, activeNotebookId, sessionApiKey);
      await Promise.all([refreshNotebooks(), refreshWorkspace(activeNotebookId)]);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setUploading(false);
    }
  };

  const handleSaveNote = async (title: string, content: string) => {
    try {
      setError(null);
      setShowPasteModal(false);
      setUploading(true);
      await api.createTextDocument(
        { title, content, notebook_id: activeNotebookId },
        sessionApiKey
      );
      await Promise.all([refreshNotebooks(), refreshWorkspace(activeNotebookId)]);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setUploading(false);
    }
  };

  const handleImportSample = async (sampleId: string) => {
    try {
      setError(null);
      setUploading(true);
      await api.importSample(sampleId, activeNotebookId, sessionApiKey);
      await Promise.all([refreshNotebooks(), refreshWorkspace(activeNotebookId)]);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setUploading(false);
    }
  };

  const handleDeleteDocument = async (docId: string) => {
    try {
      setError(null);
      await api.deleteDocument(docId);
      if (inspectedDoc?.id === docId || activeCitation?.document_id === docId) {
        setInspectedDoc(null);
        setActiveCitation(null);
        setActiveChunk(null);
        setDocChunks([]);
      }
      await Promise.all([refreshNotebooks(), refreshWorkspace(activeNotebookId)]);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    }
  };

  const handleInspectDocument = async (doc: StudyDocument) => {
    try {
      setError(null);
      setInspectorOpen(true);
      setSidebarOpen(false);
      setInspectorLoading(true);
      setActiveCitation(null);
      setActiveChunk(null);
      setInspectedDoc(doc);
      const chunks = await api.getDocumentChunks(doc.id);
      setDocChunks(chunks);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setInspectorLoading(false);
    }
  };

  const handleSelectCitation = async (citation: Citation) => {
    try {
      setError(null);
      setInspectorOpen(true);
      setInspectorLoading(true);
      setActiveCitation(citation);
      setInspectedDoc(null);
      const [chunk, allChunks] = await Promise.all([
        api.getChunk(citation.chunk_id),
        api.getDocumentChunks(citation.document_id),
      ]);
      setActiveChunk(chunk);
      setDocChunks(allChunks);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setInspectorLoading(false);
    }
  };

  const handleToggleDocSelection = (docId: string) => {
    setSelectedDocIds((prev) =>
      prev.includes(docId) ? prev.filter((id) => id !== docId) : [...prev, docId]
    );
  };

  const handleAsk = async (question: string) => {
    if (documents.length === 0) {
      setError(t.needDocsWarning);
      return;
    }
    try {
      setError(null);
      setAsking(true);
      const resp = await api.ask(
        {
          question,
          notebook_id: activeNotebookId,
          document_ids: selectedDocIds.length > 0 ? selectedDocIds : null,
          lang,
        },
        sessionApiKey
      );
      setMessages((prev) => [...prev, resp.user_message, resp.assistant_message]);
      if (resp.assistant_message.citations.length > 0) {
        const first = resp.assistant_message.citations[0];
        setActiveCitation(first);
        api
          .getChunk(first.chunk_id)
          .then(setActiveChunk)
          .catch(() => undefined);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setAsking(false);
    }
  };

  const handleClearChat = async () => {
    try {
      setError(null);
      await api.clearMessages(activeNotebookId);
      setMessages([]);
      setActiveCitation(null);
      setActiveChunk(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    }
  };

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <button
            type="button"
            className="btn btn-ghost btn-icon mobile-toggle mobile-library-btn"
            aria-label={t.showLibrary}
            onClick={() => setSidebarOpen((v) => !v)}
          >
            <PanelLeft size={18} />
          </button>
          <div className="brand-mark" aria-hidden="true">
            <BookOpenText size={18} />
          </div>
          <div className="brand-text">
            <h1 className="brand-title">DocuMind</h1>
            <span className="brand-subtitle">{t.appSubtitle}</span>
          </div>
        </div>

        <div className="topbar-actions">
          <div className="lang-toggle" role="group" aria-label="Language">
            <button
              id="lang-tr"
              type="button"
              className={`lang-btn ${lang === "tr" ? "active" : ""}`}
              onClick={() => setLang("tr")}
            >
              TR
            </button>
            <button
              id="lang-en"
              type="button"
              className={`lang-btn ${lang === "en" ? "active" : ""}`}
              onClick={() => setLang("en")}
            >
              EN
            </button>
          </div>

          <button
            id="btn-open-settings"
            type="button"
            className="btn"
            onClick={() => setShowSettingsModal(true)}
          >
            <Settings size={14} />
            <span>{t.settings}</span>
          </button>

          <button
            type="button"
            className="btn btn-ghost btn-icon mobile-toggle mobile-inspector-btn"
            aria-label={t.showInspector}
            onClick={() => setInspectorOpen((v) => !v)}
          >
            <FileSearch size={18} />
          </button>
        </div>
      </header>

      <div className="workspace">
        <Sidebar
          lang={lang}
          isOpen={sidebarOpen}
          notebooks={notebooks}
          activeNotebookId={activeNotebookId}
          documents={documents}
          selectedDocIds={selectedDocIds}
          samples={samples}
          uploading={uploading}
          onSelectNotebook={(id) => {
            setActiveNotebookId(id);
            setSidebarOpen(false);
          }}
          onOpenNewNotebook={() => setShowNotebookModal(true)}
          onDeleteNotebook={handleDeleteNotebook}
          onUploadFile={handleUploadFile}
          onOpenPasteNote={() => setShowPasteModal(true)}
          onImportSample={handleImportSample}
          onToggleDocSelection={handleToggleDocSelection}
          onInspectDocument={handleInspectDocument}
          onDeleteDocument={handleDeleteDocument}
        />

        <ChatPanel
          lang={lang}
          messages={messages}
          documentCount={documents.length}
          selectedCount={selectedDocIds.length}
          hasActiveKey={hasActiveKey}
          asking={asking}
          error={error}
          activeCitationId={activeCitation?.chunk_id ?? null}
          onDismissError={() => setError(null)}
          onAsk={handleAsk}
          onClearChat={handleClearChat}
          onSelectCitation={handleSelectCitation}
        />

        <SourceInspector
          lang={lang}
          isOpen={inspectorOpen}
          citation={activeCitation}
          activeChunk={activeChunk}
          inspectedDoc={inspectedDoc}
          docChunks={docChunks}
          loading={inspectorLoading}
          onClose={() => setInspectorOpen(false)}
        />
      </div>

      {showNotebookModal && (
        <NotebookModal
          lang={lang}
          onClose={() => setShowNotebookModal(false)}
          onCreate={handleCreateNotebook}
        />
      )}

      {showPasteModal && (
        <PasteNoteModal
          lang={lang}
          onClose={() => setShowPasteModal(false)}
          onSave={handleSaveNote}
        />
      )}

      {showSettingsModal && (
        <SettingsModal
          lang={lang}
          currentKey={sessionApiKey}
          hasServerKey={Boolean(health?.has_server_gemini_key)}
          onClose={() => setShowSettingsModal(false)}
          onSaveKey={handleSaveApiKey}
        />
      )}
    </div>
  );
}
