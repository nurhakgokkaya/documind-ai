import { useState } from "react";
import { X } from "lucide-react";

import { copy } from "../lib/i18n";
import type { Language } from "../types";

const COLORS = ["#0F766E", "#1D4ED8", "#B45309", "#BE123C", "#334155"];

interface NotebookModalProps {
  lang: Language;
  onClose: () => void;
  onCreate: (title: string, description: string, color: string) => void;
}

export function NotebookModal({ lang, onClose, onCreate }: NotebookModalProps) {
  const t = copy[lang];
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [color, setColor] = useState(COLORS[0]);

  return (
    <div className="modal-backdrop" role="dialog" aria-modal="true" onClick={onClose}>
      <div className="modal-card" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>{t.modalNotebookTitle}</h2>
          <button type="button" className="btn btn-ghost btn-icon" onClick={onClose}>
            <X size={16} />
          </button>
        </div>
        <div className="modal-body">
          <div className="field">
            <label htmlFor="nb-title">{t.notebookName}</label>
            <input
              id="nb-title"
              type="text"
              maxLength={120}
              value={title}
              autoFocus
              onChange={(e) => setTitle(e.target.value)}
            />
          </div>
          <div className="field">
            <label htmlFor="nb-desc">{t.notebookDesc}</label>
            <input
              id="nb-desc"
              type="text"
              maxLength={400}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
            />
          </div>
          <div className="field">
            <label>{t.notebookColor}</label>
            <div className="color-row">
              {COLORS.map((hex) => (
                <button
                  key={hex}
                  type="button"
                  aria-label={hex}
                  className={`color-swatch ${color === hex ? "active" : ""}`}
                  style={{ background: hex }}
                  onClick={() => setColor(hex)}
                />
              ))}
            </div>
          </div>
        </div>
        <div className="modal-footer">
          <button type="button" className="btn" onClick={onClose}>
            {t.cancel}
          </button>
          <button
            id="btn-confirm-notebook"
            type="button"
            className="btn btn-primary"
            disabled={!title.trim()}
            onClick={() => onCreate(title.trim(), description.trim(), color)}
          >
            {t.create}
          </button>
        </div>
      </div>
    </div>
  );
}

interface PasteNoteModalProps {
  lang: Language;
  onClose: () => void;
  onSave: (title: string, content: string) => void;
}

export function PasteNoteModal({ lang, onClose, onSave }: PasteNoteModalProps) {
  const t = copy[lang];
  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");

  return (
    <div className="modal-backdrop" role="dialog" aria-modal="true" onClick={onClose}>
      <div className="modal-card" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>{t.modalNoteTitle}</h2>
          <button type="button" className="btn btn-ghost btn-icon" onClick={onClose}>
            <X size={16} />
          </button>
        </div>
        <div className="modal-body">
          <div className="field">
            <label htmlFor="note-title">{t.noteTitleLabel}</label>
            <input
              id="note-title"
              type="text"
              maxLength={200}
              value={title}
              autoFocus
              onChange={(e) => setTitle(e.target.value)}
            />
          </div>
          <div className="field">
            <label htmlFor="note-content">{t.noteContentLabel}</label>
            <textarea
              id="note-content"
              value={content}
              onChange={(e) => setContent(e.target.value)}
            />
          </div>
        </div>
        <div className="modal-footer">
          <button type="button" className="btn" onClick={onClose}>
            {t.cancel}
          </button>
          <button
            id="btn-save-note"
            type="button"
            className="btn btn-primary"
            disabled={!title.trim() || content.trim().length < 10}
            onClick={() => onSave(title.trim(), content.trim())}
          >
            {t.saveNote}
          </button>
        </div>
      </div>
    </div>
  );
}

interface SettingsModalProps {
  lang: Language;
  currentKey: string;
  hasServerKey: boolean;
  onClose: () => void;
  onSaveKey: (key: string) => void;
}

export function SettingsModal({
  lang,
  currentKey,
  hasServerKey,
  onClose,
  onSaveKey,
}: SettingsModalProps) {
  const t = copy[lang];
  const [draftKey, setDraftKey] = useState(currentKey);

  return (
    <div className="modal-backdrop" role="dialog" aria-modal="true" onClick={onClose}>
      <div className="modal-card" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>{t.modalSettingsTitle}</h2>
          <button type="button" className="btn btn-ghost btn-icon" onClick={onClose}>
            <X size={16} />
          </button>
        </div>
        <div className="modal-body">
          {hasServerKey && (
            <p className="field-help" style={{ color: "var(--accent-ink)", fontWeight: 600 }}>
              {t.apiKeyActiveServer}
            </p>
          )}
          <div className="field">
            <label htmlFor="api-key-input">{t.apiKeyLabel}</label>
            <input
              id="api-key-input"
              type="password"
              autoComplete="off"
              placeholder={t.apiKeyPlaceholder}
              value={draftKey}
              onChange={(e) => setDraftKey(e.target.value)}
            />
            <p className="field-help">{t.apiKeyHelp}</p>
          </div>
        </div>
        <div className="modal-footer">
          {currentKey && (
            <button
              type="button"
              className="btn"
              onClick={() => {
                onSaveKey("");
                onClose();
              }}
            >
              {t.clearKey}
            </button>
          )}
          <button type="button" className="btn" onClick={onClose}>
            {t.cancel}
          </button>
          <button
            id="btn-save-key"
            type="button"
            className="btn btn-primary"
            onClick={() => {
              onSaveKey(draftKey.trim());
              onClose();
            }}
          >
            {t.saveKey}
          </button>
        </div>
      </div>
    </div>
  );
}
