import { useEffect, useRef, useState, type KeyboardEvent, type ReactNode } from "react";
import { BookMarked, Compass, FileQuestion, Send, Sparkles, Trash2, X } from "lucide-react";

import { copy } from "../lib/i18n";
import type { ChatMessage, Citation, Language } from "../types";

interface ChatPanelProps {
  lang: Language;
  messages: ChatMessage[];
  documentCount: number;
  selectedCount: number;
  hasActiveKey: boolean;
  asking: boolean;
  error: string | null;
  activeCitationId: string | null;
  onDismissError: () => void;
  onAsk: (question: string) => void;
  onClearChat: () => void;
  onSelectCitation: (citation: Citation) => void;
}

function renderInlineWithCitations(
  text: string,
  citations: Citation[],
  onSelectCitation: (citation: Citation) => void
): ReactNode[] {
  const parts = text.split(/(\[\d+\])/g);
  return parts.map((part, idx) => {
    const match = /^\[(\d+)\]$/.exec(part);
    if (!match) {
      return <span key={idx}>{part}</span>;
    }
    const citeIndex = Number(match[1]);
    const cite = citations.find((c) => c.index === citeIndex);
    if (!cite) {
      return <span key={idx}>{part}</span>;
    }
    return (
      <button
        key={idx}
        type="button"
        className="cite-chip"
        title={`${cite.document_title} • p.${cite.page_number}`}
        onClick={() => onSelectCitation(cite)}
      >
        {citeIndex}
      </button>
    );
  });
}

function renderMessageBody(
  content: string,
  citations: Citation[],
  onSelectCitation: (citation: Citation) => void
): ReactNode[] {
  return content.split("\n").map((rawLine, idx) => {
    const line = rawLine.trim();
    if (!line) {
      return null;
    }
    if (line.startsWith("*(") && line.endsWith(")*")) {
      return (
        <p key={idx} className="msg-note">
          {line.slice(2, -2)}
        </p>
      );
    }
    if (line.startsWith("- ") || line.startsWith("* ")) {
      return (
        <div key={idx} className="msg-bullet">
          {renderInlineWithCitations(line.slice(2), citations, onSelectCitation)}
        </div>
      );
    }
    return (
      <p key={idx} className="msg-paragraph">
        {renderInlineWithCitations(line, citations, onSelectCitation)}
      </p>
    );
  });
}

export function ChatPanel({
  lang,
  messages,
  documentCount,
  selectedCount,
  hasActiveKey,
  asking,
  error,
  activeCitationId,
  onDismissError,
  onAsk,
  onClearChat,
  onSelectCitation,
}: ChatPanelProps) {
  const t = copy[lang];
  const [question, setQuestion] = useState("");
  const scrollEndRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    scrollEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages.length, asking]);

  const submit = (text: string) => {
    const trimmed = text.trim();
    if (!trimmed || asking) return;
    setQuestion("");
    onAsk(trimmed);
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      submit(question);
    }
  };

  const scopeText =
    selectedCount > 0 ? `${selectedCount} ${t.selectedScope}` : `${t.allScope} (${documentCount})`;

  return (
    <main className="chat-panel">
      <div className="chat-toolbar">
        <div className="scope-indicator">
          <BookMarked size={14} color="#0F766E" />
          <span>{scopeText}</span>
        </div>

        <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
          <span className={`mode-chip ${hasActiveKey ? "generative" : ""}`}>
            <Sparkles size={12} />
            {hasActiveKey ? t.modeGenerative : t.modeExtractive}
          </span>
          {messages.length > 0 && (
            <button
              id="btn-clear-chat"
              type="button"
              className="btn btn-ghost"
              style={{ fontSize: "0.76rem", padding: "5px 8px" }}
              onClick={onClearChat}
            >
              <Trash2 size={13} />
              {t.clearChat}
            </button>
          )}
        </div>
      </div>

      <div className="chat-scroll">
        <div className="chat-inner">
          {messages.length === 0 ? (
            <section className="welcome-card">
              <h2 className="welcome-title">{t.welcomeTitle}</h2>
              <p className="welcome-subtitle">{t.welcomeSubtitle}</p>

              <div className="quick-actions">
                <button
                  type="button"
                  className="quick-chip"
                  disabled={asking}
                  onClick={() => submit(t.quickSummarizePrompt)}
                >
                  <Sparkles size={13} />
                  {t.quickSummarize}
                </button>
                <button
                  type="button"
                  className="quick-chip"
                  disabled={asking}
                  onClick={() => submit(t.quickExamPrompt)}
                >
                  <FileQuestion size={13} />
                  {t.quickExam}
                </button>
                <button
                  type="button"
                  className="quick-chip"
                  disabled={asking}
                  onClick={() => submit(t.quickConceptsPrompt)}
                >
                  <Compass size={13} />
                  {t.quickConcepts}
                </button>
              </div>
            </section>
          ) : (
            messages.map((msg) => (
              <div key={msg.id} className={`msg-row ${msg.role}`}>
                <article className="msg-bubble">
                  {msg.role === "assistant"
                    ? renderMessageBody(msg.content, msg.citations, onSelectCitation)
                    : msg.content}
                </article>

                {msg.role === "assistant" && msg.citations.length > 0 && (
                  <div className="msg-citations-bar">
                    <span className="citations-bar-label">{t.citationsLabel}:</span>
                    {msg.citations.map((cite) => (
                      <button
                        key={cite.chunk_id}
                        type="button"
                        className={`source-pill ${activeCitationId === cite.chunk_id ? "active" : ""}`}
                        onClick={() => onSelectCitation(cite)}
                      >
                        <span className="source-pill-idx">[{cite.index}]</span>
                        <span>
                          {cite.document_title.length > 26
                            ? `${cite.document_title.slice(0, 26)}…`
                            : cite.document_title}
                        </span>
                        <span style={{ opacity: 0.7 }}>p.{cite.page_number}</span>
                      </button>
                    ))}
                  </div>
                )}
              </div>
            ))
          )}

          {asking && (
            <div className="msg-row assistant">
              <div className="msg-bubble" style={{ display: "flex", alignItems: "center", gap: 10 }}>
                <span className="spinner" />
                <span style={{ color: "var(--ink-secondary)", fontSize: "0.86rem" }}>
                  {t.thinking}
                </span>
              </div>
            </div>
          )}

          <div ref={scrollEndRef} />
        </div>
      </div>

      <div className="composer-wrap">
        {error && (
          <div className="alert-banner" role="alert">
            <span>
              <strong>{t.errorPrefix}:</strong> {error}
            </span>
            <button
              type="button"
              className="btn btn-ghost btn-icon"
              aria-label={t.close}
              onClick={onDismissError}
            >
              <X size={14} />
            </button>
          </div>
        )}

        {messages.length > 0 && (
          <div className="composer-quick-row">
            <button
              type="button"
              className="quick-chip"
              disabled={asking}
              onClick={() => submit(t.quickSummarizePrompt)}
            >
              {t.quickSummarize}
            </button>
            <button
              type="button"
              className="quick-chip"
              disabled={asking}
              onClick={() => submit(t.quickExamPrompt)}
            >
              {t.quickExam}
            </button>
            <button
              type="button"
              className="quick-chip"
              disabled={asking}
              onClick={() => submit(t.quickConceptsPrompt)}
            >
              {t.quickConcepts}
            </button>
          </div>
        )}

        <div className="composer-box">
          <textarea
            id="question-input"
            className="composer-textarea"
            rows={1}
            placeholder={t.placeholder}
            value={question}
            disabled={asking}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={handleKeyDown}
          />
          <button
            id="btn-send-question"
            type="button"
            className="btn btn-primary"
            disabled={asking || !question.trim()}
            onClick={() => submit(question)}
          >
            <Send size={14} />
            {t.send}
          </button>
        </div>
      </div>
    </main>
  );
}
