import { useState, type DragEvent } from "react";
import { BookOpen, Eye, FileText, FolderPlus, Plus, Trash2, UploadCloud } from "lucide-react";

import { copy } from "../lib/i18n";
import type { Language, Notebook, SampleInfo, StudyDocument } from "../types";

interface SidebarProps {
  lang: Language;
  isOpen: boolean;
  notebooks: Notebook[];
  activeNotebookId: string | null;
  documents: StudyDocument[];
  selectedDocIds: string[];
  samples: SampleInfo[];
  uploading: boolean;
  onSelectNotebook: (id: string | null) => void;
  onOpenNewNotebook: () => void;
  onDeleteNotebook: (id: string) => void;
  onUploadFile: (file: File) => void;
  onOpenPasteNote: () => void;
  onImportSample: (sampleId: string) => void;
  onToggleDocSelection: (docId: string) => void;
  onInspectDocument: (doc: StudyDocument) => void;
  onDeleteDocument: (docId: string) => void;
}

export function Sidebar({
  lang,
  isOpen,
  notebooks,
  activeNotebookId,
  documents,
  selectedDocIds,
  samples,
  uploading,
  onSelectNotebook,
  onOpenNewNotebook,
  onDeleteNotebook,
  onUploadFile,
  onOpenPasteNote,
  onImportSample,
  onToggleDocSelection,
  onInspectDocument,
  onDeleteDocument,
}: SidebarProps) {
  const t = copy[lang];
  const [dragging, setDragging] = useState(false);

  const handleDrop = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setDragging(false);
    const file = e.dataTransfer.files?.[0];
    if (file) {
      onUploadFile(file);
    }
  };

  const totalDocs = notebooks.reduce((sum, nb) => sum + nb.document_count, 0);

  return (
    <aside className={`sidebar ${isOpen ? "open" : ""}`} aria-label={t.documents}>
      <section>
        <div className="section-header">
          <span className="section-label">{t.notebooks}</span>
          <button
            id="btn-new-notebook"
            type="button"
            className="btn btn-ghost btn-icon"
            title={t.newNotebook}
            onClick={onOpenNewNotebook}
          >
            <FolderPlus size={15} />
          </button>
        </div>

        <div className="notebook-list">
          <button
            type="button"
            className={`notebook-item ${activeNotebookId === null ? "active" : ""}`}
            onClick={() => onSelectNotebook(null)}
          >
            <span className="notebook-main">
              <span className="notebook-dot" style={{ background: "#0F766E" }} />
              <span className="notebook-name">{t.allNotebooks}</span>
            </span>
            <span className="notebook-count">{Math.max(totalDocs, activeNotebookId === null ? documents.length : 0)}</span>
          </button>

          {notebooks.map((nb) => (
            <div
              key={nb.id}
              className={`notebook-item ${activeNotebookId === nb.id ? "active" : ""}`}
            >
              <button
                type="button"
                className="notebook-main"
                style={{ border: "none", background: "transparent", padding: 0, textAlign: "left" }}
                onClick={() => onSelectNotebook(nb.id)}
              >
                <span className="notebook-dot" style={{ background: nb.color }} />
                <span className="notebook-name">{nb.title}</span>
              </button>
              <span className="notebook-count">{nb.document_count}</span>
              <button
                type="button"
                className="item-delete-btn"
                title={t.deleteNotebook}
                aria-label={`${t.deleteNotebook}: ${nb.title}`}
                onClick={() => onDeleteNotebook(nb.id)}
              >
                <Trash2 size={13} />
              </button>
            </div>
          ))}
        </div>
      </section>

      <section>
        <div className="section-header">
          <span className="section-label">{t.documents}</span>
        </div>

        <div
          className={`dropzone ${dragging ? "dragging" : ""}`}
          onDragOver={(e) => {
            e.preventDefault();
            setDragging(true);
          }}
          onDragLeave={() => setDragging(false)}
          onDrop={handleDrop}
        >
          <input
            id="file-upload-input"
            className="dropzone-input"
            type="file"
            accept=".pdf,.md,.txt,application/pdf,text/plain,text/markdown"
            disabled={uploading}
            onChange={(e) => {
              const file = e.target.files?.[0];
              if (file) {
                onUploadFile(file);
              }
              e.target.value = "";
            }}
          />
          {uploading ? <span className="spinner" /> : <UploadCloud size={20} color="#0F766E" />}
          <span className="dropzone-title">{uploading ? t.uploading : t.dropTitle}</span>
          {!uploading && <span className="dropzone-hint">{t.dropHint}</span>}
        </div>

        <div className="upload-actions">
          <button
            id="btn-paste-note"
            type="button"
            className="btn"
            disabled={uploading}
            onClick={onOpenPasteNote}
          >
            <Plus size={14} />
            {t.pasteNote}
          </button>
        </div>
      </section>

      <section>
        {documents.length === 0 ? (
          <div className="empty-sidebar-note">
            <strong>{t.noDocsTitle}</strong>
            <p>{t.noDocsBody}</p>
          </div>
        ) : (
          <div className="doc-list">
            {documents.map((doc) => {
              const checked = selectedDocIds.includes(doc.id);
              return (
                <div key={doc.id} className={`doc-card ${checked ? "selected" : ""}`}>
                  <div className="doc-card-top">
                    <input
                      type="checkbox"
                      className="doc-checkbox"
                      checked={checked}
                      aria-label={doc.title}
                      onChange={() => onToggleDocSelection(doc.id)}
                    />
                    <div className="doc-title-wrap">
                      <div className="doc-title">{doc.title}</div>
                      <div className="doc-meta">
                        <span>
                          {doc.page_count} {t.pages}
                        </span>
                        <span>•</span>
                        <span>
                          {doc.chunk_count} {t.chunks}
                        </span>
                      </div>
                    </div>
                  </div>
                  <div className="doc-card-actions">
                    <button
                      type="button"
                      className="doc-inspect-btn"
                      onClick={() => onInspectDocument(doc)}
                    >
                      <Eye size={13} />
                      {t.inspectDoc}
                    </button>
                    <button
                      type="button"
                      className="item-delete-btn"
                      style={{ opacity: 0.75 }}
                      title={t.deleteDoc}
                      aria-label={`${t.deleteDoc}: ${doc.title}`}
                      onClick={() => onDeleteDocument(doc.id)}
                    >
                      <Trash2 size={13} />
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </section>

      <section>
        <div className="section-header">
          <span className="section-label">{t.sampleNotes}</span>
        </div>
        <div className="sample-list">
          {samples.map((sample) => (
            <button
              key={sample.id}
              type="button"
              className="sample-btn"
              disabled={uploading}
              onClick={() => onImportSample(sample.id)}
            >
              {sample.language === "tr" ? (
                <BookOpen size={15} style={{ marginTop: 2, flexShrink: 0, color: "#0F766E" }} />
              ) : (
                <FileText size={15} style={{ marginTop: 2, flexShrink: 0, color: "#0F766E" }} />
              )}
              <div>
                <div className="sample-btn-title">{sample.title}</div>
                <div className="sample-btn-meta">
                  {sample.language.toUpperCase()} • {sample.page_count} {t.pages}
                </div>
              </div>
            </button>
          ))}
        </div>
      </section>
    </aside>
  );
}
