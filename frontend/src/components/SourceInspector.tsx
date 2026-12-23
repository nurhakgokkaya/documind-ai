import { FileSearch, X } from "lucide-react";

import { copy } from "../lib/i18n";
import type { ChunkDetail, Citation, Language, StudyDocument } from "../types";

interface SourceInspectorProps {
  lang: Language;
  isOpen: boolean;
  citation: Citation | null;
  activeChunk: ChunkDetail | null;
  inspectedDoc: StudyDocument | null;
  docChunks: ChunkDetail[];
  loading: boolean;
  onClose: () => void;
}

export function SourceInspector({
  lang,
  isOpen,
  citation,
  activeChunk,
  inspectedDoc,
  docChunks,
  loading,
  onClose,
}: SourceInspectorProps) {
  const t = copy[lang];
  const hasContent = Boolean(citation || inspectedDoc);
  const matchPercent = citation ? Math.round(Math.max(0.05, Math.min(1, citation.score)) * 100) : null;

  return (
    <aside className={`inspector ${isOpen ? "open" : ""}`} aria-label={t.inspectorTitle}>
      <div className="inspector-header">
        <h2 className="inspector-title">
          <FileSearch size={16} color="#0F766E" />
          {t.inspectorTitle}
        </h2>
        <button
          type="button"
          className="btn btn-ghost btn-icon"
          aria-label={t.close}
          onClick={onClose}
        >
          <X size={16} />
        </button>
      </div>

      <div className="inspector-body">
        {loading && (
          <div style={{ display: "flex", alignItems: "center", gap: 8, color: "var(--ink-muted)" }}>
            <span className="spinner" />
            <span style={{ fontSize: "0.82rem" }}>{t.thinking}</span>
          </div>
        )}

        {!loading && !hasContent && (
          <div className="inspector-empty">
            <FileSearch size={28} strokeWidth={1.5} />
            <strong>{t.inspectorEmptyTitle}</strong>
            <p>{t.inspectorEmptyBody}</p>
          </div>
        )}

        {!loading && citation && (
          <div className="inspector-card">
            <div className="inspector-doc-name">
              [{citation.index}] {citation.document_title}
            </div>
            <div className="inspector-meta-row">
              <span>
                {t.page} {citation.page_number}
              </span>
              {matchPercent !== null && (
                <span>
                  {t.relevance}: {matchPercent}%
                </span>
              )}
            </div>
            {matchPercent !== null && (
              <div className="score-track" style={{ marginBottom: 12 }}>
                <div className="score-fill" style={{ width: `${matchPercent}%` }} />
              </div>
            )}
            <div className="section-label" style={{ marginBottom: 6 }}>
              {t.passage}
            </div>
            <div className="passage-highlight">
              <p className="passage-text">{activeChunk?.content ?? citation.excerpt}</p>
            </div>
          </div>
        )}

        {!loading && inspectedDoc && !citation && (
          <div className="inspector-card">
            <div className="inspector-doc-name">{inspectedDoc.title}</div>
            <div className="inspector-meta-row">
              <span>
                {inspectedDoc.page_count} {t.pages}
              </span>
              <span>
                {inspectedDoc.chunk_count} {t.chunks}
              </span>
            </div>
            <p className="field-help">{inspectedDoc.summary}</p>
          </div>
        )}

        {!loading && docChunks.length > 0 && (
          <div>
            <div className="section-label" style={{ marginBottom: 8 }}>
              {t.fullDocPassages} ({docChunks.length})
            </div>
            <div className="chunk-list">
              {docChunks.map((chunk) => {
                const isCurrent = citation?.chunk_id === chunk.id;
                return (
                  <div key={chunk.id} className={`chunk-item ${isCurrent ? "current" : ""}`}>
                    <div className="chunk-item-head">
                      {t.page} {chunk.page_number} • #{chunk.chunk_index + 1}
                    </div>
                    <p className="passage-text">{chunk.content}</p>
                  </div>
                );
              })}
            </div>
          </div>
        )}
      </div>
    </aside>
  );
}
