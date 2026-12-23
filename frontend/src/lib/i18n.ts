import type { Language } from "../types";

export const copy: Record<
  Language,
  {
    appSubtitle: string;
    notebooks: string;
    allNotebooks: string;
    newNotebook: string;
    documents: string;
    dropTitle: string;
    dropHint: string;
    uploading: string;
    pasteNote: string;
    sampleNotes: string;
    noDocsTitle: string;
    noDocsBody: string;
    pages: string;
    chunks: string;
    inspectDoc: string;
    deleteDoc: string;
    deleteNotebook: string;
    selectedScope: string;
    allScope: string;
    clearChat: string;
    settings: string;
    modeExtractive: string;
    modeGenerative: string;
    welcomeTitle: string;
    welcomeSubtitle: string;
    quickSummarize: string;
    quickSummarizePrompt: string;
    quickExam: string;
    quickExamPrompt: string;
    quickConcepts: string;
    quickConceptsPrompt: string;
    placeholder: string;
    send: string;
    thinking: string;
    citationsLabel: string;
    inspectorTitle: string;
    inspectorEmptyTitle: string;
    inspectorEmptyBody: string;
    relevance: string;
    page: string;
    passage: string;
    fullDocPassages: string;
    close: string;
    modalNotebookTitle: string;
    notebookName: string;
    notebookDesc: string;
    notebookColor: string;
    create: string;
    cancel: string;
    modalNoteTitle: string;
    noteTitleLabel: string;
    noteContentLabel: string;
    saveNote: string;
    modalSettingsTitle: string;
    apiKeyLabel: string;
    apiKeyHelp: string;
    apiKeyPlaceholder: string;
    apiKeyActiveServer: string;
    saveKey: string;
    clearKey: string;
    errorPrefix: string;
    needDocsWarning: string;
    showLibrary: string;
    showInspector: string;
  }
> = {
  tr: {
    appSubtitle: "Kaynak Atıflı Çalışma Masası",
    notebooks: "Çalışma Defterleri",
    allNotebooks: "Tüm Belgeler",
    newNotebook: "Yeni Defter",
    documents: "Kütüphane",
    dropTitle: "PDF, MD veya TXT sürükleyin",
    dropHint: "veya dosya seçmek için tıklayın (maks. 10 MB)",
    uploading: "İşleniyor ve indeksleniyor...",
    pasteNote: "Not Yapıştır",
    sampleNotes: "Örnek Ders Notları",
    noDocsTitle: "Kütüphane henüz boş",
    noDocsBody: "Bir ders notu yükleyin veya aşağıdaki hazır örneklerden birini tek tıkla ekleyin.",
    pages: "sayfa",
    chunks: "parça",
    inspectDoc: "İçeriği incele",
    deleteDoc: "Belgeyi sil",
    deleteNotebook: "Defteri sil",
    selectedScope: "seçili belge",
    allScope: "Tüm kütüphane",
    clearChat: "Sohbeti Temizle",
    settings: "Yanıt Modu",
    modeExtractive: "Çıkarımsal Atıf Modu",
    modeGenerative: "Gemini 4 Yanıt Modu",
    welcomeTitle: "Notlarınıza kanıta dayalı sorular sorun",
    welcomeSubtitle:
      "Her yanıt doğrudan yüklediğiniz belgelerdeki pasajlara bağlanır. Numaralı [1] atıflara tıklayarak orijinal bölümü sağ panelde doğrulayabilirsiniz.",
    quickSummarize: "Özetle",
    quickSummarizePrompt: "Bu belgelerdeki ana konuları ve en kritik noktaları maddeler halinde özetler misin?",
    quickExam: "5 Sınav Sorusu",
    quickExamPrompt: "Bu notlara dayanarak önemli kavramları ölçen 5 çalışma sorusu ve kısa yanıtları hazırlar mısın?",
    quickConcepts: "Anahtar Kavramlar",
    quickConceptsPrompt: "Metinlerde geçen temel kavramları ve tanımlarını çıkarır mısın?",
    placeholder: "Seçili belgeler hakkında bir soru sorun...",
    send: "Gönder",
    thinking: "Kaynaklar taranıyor...",
    citationsLabel: "Kaynaklar",
    inspectorTitle: "Kaynak İnceleyici",
    inspectorEmptyTitle: "Henüz bir kaynak seçilmedi",
    inspectorEmptyBody:
      "Bir yanıttaki [1] atıf etiketine tıklayın veya sol listeden bir belgeyi açıp ilgili pasajları burada inceleyin.",
    relevance: "Eşleşme",
    page: "Sayfa",
    passage: "Alıntılanan Pasaj",
    fullDocPassages: "Belgedeki Diğer Pasajlar",
    close: "Kapat",
    modalNotebookTitle: "Yeni Çalışma Defteri",
    notebookName: "Defter Adı",
    notebookDesc: "Kısa Açıklama",
    notebookColor: "Vurgu Rengi",
    create: "Oluştur",
    cancel: "Vazgeç",
    modalNoteTitle: "Ders Notu veya Metin Ekle",
    noteTitleLabel: "Başlık",
    noteContentLabel: "İçerik (Markdown desteklenir)",
    saveNote: "Kütüphaneye Ekle",
    modalSettingsTitle: "Yanıt Modu & API Anahtarı",
    apiKeyLabel: "İsteğe Bağlı Gemini API Anahtarı (Oturumluk)",
    apiKeyHelp:
      "Anahtar girmezseniz sistem ücretsiz Çıkarımsal Atıf modunda çalışır. Kendi anahtarınız yalnızca bu tarayıcı oturumunda saklanır ve sentezlenmiş Gemini 4 yanıtlarını açar.",
    apiKeyPlaceholder: "AIza...",
    apiKeyActiveServer: "Sunucu tarafında yapılandırılmış bir anahtar etkin.",
    saveKey: "Kaydet",
    clearKey: "Anahtarı Temizle",
    errorPrefix: "Bir sorun oluştu",
    needDocsWarning: "Soru sormadan önce en az bir belge yükleyin veya örnek not ekleyin.",
    showLibrary: "Kütüphane",
    showInspector: "Kaynak",
  },
  en: {
    appSubtitle: "Source-Cited Study Desk",
    notebooks: "Notebooks",
    allNotebooks: "All Documents",
    newNotebook: "New Notebook",
    documents: "Library",
    dropTitle: "Drop a PDF, MD, or TXT file",
    dropHint: "or click to browse (max 10 MB)",
    uploading: "Parsing and indexing...",
    pasteNote: "Paste Note",
    sampleNotes: "Sample Lecture Notes",
    noDocsTitle: "Your library is empty",
    noDocsBody: "Upload a lecture note or import one of the curated study packs below in one click.",
    pages: "pages",
    chunks: "chunks",
    inspectDoc: "Inspect passages",
    deleteDoc: "Delete document",
    deleteNotebook: "Delete notebook",
    selectedScope: "selected docs",
    allScope: "Full library",
    clearChat: "Clear Chat",
    settings: "Answer Mode",
    modeExtractive: "Extractive Citation Mode",
    modeGenerative: "Gemini 4 Answer Mode",
    welcomeTitle: "Ask evidence-backed questions",
    welcomeSubtitle:
      "Every answer is grounded in passages from your uploaded notes. Click any inline [1] citation chip to verify the original excerpt in the inspector.",
    quickSummarize: "Summarize",
    quickSummarizePrompt: "Summarize the core themes and key takeaways across these documents.",
    quickExam: "5 Exam Questions",
    quickExamPrompt: "Generate 5 study or exam questions with concise answers strictly from these notes.",
    quickConcepts: "Key Concepts",
    quickConceptsPrompt: "List and define the most important concepts introduced in these documents.",
    placeholder: "Ask a question about the selected documents...",
    send: "Send",
    thinking: "Searching passages...",
    citationsLabel: "Sources",
    inspectorTitle: "Source Inspector",
    inspectorEmptyTitle: "No citation selected yet",
    inspectorEmptyBody:
      "Click any inline [1] citation chip in an answer or open a document from the library to verify its exact text here.",
    relevance: "Match",
    page: "Page",
    passage: "Cited Passage",
    fullDocPassages: "All Document Passages",
    close: "Close",
    modalNotebookTitle: "Create Study Notebook",
    notebookName: "Notebook Name",
    notebookDesc: "Short Description",
    notebookColor: "Accent Color",
    create: "Create",
    cancel: "Cancel",
    modalNoteTitle: "Paste Lecture Note or Text",
    noteTitleLabel: "Title",
    noteContentLabel: "Content (Markdown supported)",
    saveNote: "Add to Library",
    modalSettingsTitle: "Answer Mode & API Key",
    apiKeyLabel: "Optional Gemini API Key (Session Only)",
    apiKeyHelp:
      "Without a key, DocuMind runs in grounded Extractive Citation mode. Any key you enter stays in this browser session only and enables synthesized Gemini 4 answers.",
    apiKeyPlaceholder: "AIza...",
    apiKeyActiveServer: "A server-side API key is already configured.",
    saveKey: "Save",
    clearKey: "Clear Key",
    errorPrefix: "Something went wrong",
    needDocsWarning: "Upload a document or import a sample note before asking a question.",
    showLibrary: "Library",
    showInspector: "Sources",
  },
};
