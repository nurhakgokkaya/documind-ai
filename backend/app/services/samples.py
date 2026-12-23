"""Built-in sample lecture notes for quick exploration of DocuMind AI."""

SAMPLES: list[dict] = [
    {
        "id": "is-architecture",
        "title": "Enterprise Information Systems & Cloud Architecture",
        "file_name": "enterprise_is_lecture_notes.md",
        "language": "en",
        "description": (
            "Structured lecture notes covering ERP/CRM integration, relational normalization, "
            "ACID transactions, RESTful APIs, and Retrieval-Augmented Generation (RAG)."
        ),
        "pages": [
            (
                "Page 1 — ERP, CRM, and Enterprise Data Integration\n\n"
                "Modern organizations rely on Enterprise Information Systems to synchronize "
                "core workflows across finance, supply chain, human resources, and customer "
                "relationships. Enterprise Resource Planning (ERP) platforms act as the "
                "operational system of record for inventory, procurement, and accounting, while "
                "Customer Relationship Management (CRM) systems track sales pipelines, support "
                "tickets, and retention metrics.\n\n"
                "When ERP and CRM databases operate in silos, teams experience duplicate master "
                "data, inconsistent reporting, and delayed decision-making. Integration patterns "
                "such as API gateways, message brokers, and event-driven webhooks keep customer "
                "and order records aligned without tightly coupling individual services."
            ),
            (
                "Page 2 — Relational Databases, Normalization, and ACID Guarantees\n\n"
                "PostgreSQL and other relational database management systems enforce structural "
                "integrity through schemas, foreign keys, and normalization. Third Normal Form "
                "(3NF) eliminates transitive dependencies and reduces update anomalies across "
                "transactional tables such as orders, invoices, and shipments.\n\n"
                "Mission-critical operations depend on ACID properties: Atomicity ensures "
                "multi-step transactions succeed or roll back together; Consistency enforces "
                "defined constraints; Isolation prevents concurrent writes from corrupting reads; "
                "and Durability guarantees committed records survive restarts. B-tree indexes "
                "accelerate exact-match lookups and range queries, while JSONB columns let "
                "relational systems store flexible metadata and vector arrays cleanly."
            ),
            (
                "Page 3 — RESTful Microservices and RAG Knowledge Architectures\n\n"
                "Clean backend architectures separate transport layers (REST endpoints with "
                "explicit schema validation), domain services, and persistence repositories. "
                "Stateless HTTP APIs simplify horizontal scaling, caching, and automated CI "
                "testing.\n\n"
                "Retrieval-Augmented Generation (RAG) bridges enterprise databases and Large "
                "Language Models (LLMs). Instead of expecting a model to memorize private lecture "
                "notes or policies, a RAG pipeline splits documents into overlapping chunks, "
                "retrieves the most relevant passages via hybrid BM25 and dense vector search, "
                "and injects those passages into the model context with inline citations. This "
                "reduces hallucination, keeps knowledge up to date, and allows every answer to "
                "be audited back to its original page."
            ),
        ],
    },
    {
        "id": "ai-rag-notes-tr",
        "title": "Yapay Zekâ Uygulamaları ve RAG Mimarisi",
        "file_name": "yapay_zeka_rag_ders_notlari.md",
        "language": "tr",
        "description": (
            "Chunking stratejileri, BM25 ve vektör hibrit arama, halüsinasyon azaltma "
            "ve kaynak doğrulama konularını içeren Türkçe ders notları."
        ),
        "pages": [
            (
                "Sayfa 1 — RAG (Retrieval-Augmented Generation) Nedir?\n\n"
                "Büyük dil modelleri (LLM) geniş genel bilgiye sahip olsa da güncel şirket "
                "belgeleri, kişisel ders notları veya özel veri tabanları hakkında doğrudan "
                "bilgi sahibi değildir. RAG mimarisi, modeli yeniden eğitmek yerine dış bilgi "
                "kaynaklarını anlık olarak sorgulayıp yanıt üretim sürecine bağlam olarak "
                "ekleyen pratik bir mühendislik yaklaşımıdır.\n\n"
                "Bir RAG sisteminin temel üç aşaması vardır: (1) Doküman alma ve parçalama "
                "(ingestion & chunking), (2) İlgili pasajların aranıp sıralanması (retrieval), "
                "(3) Kaynaklara dayalı ve atıflı yanıt üretimi (grounded generation). Bu yapı "
                "sayesinde halüsinasyon riski ciddi ölçüde azalır ve kullanıcı her bilginin "
                "hangi sayfadan geldiğini doğrulayabilir."
            ),
            (
                "Sayfa 2 — Parçalama (Chunking) Stratejileri ve Hibrit Arama\n\n"
                "Dokümanların tek parça halinde modele gönderilmesi yerine anlamlı ve birbirini "
                "hafifçe örten (overlap) parçalara bölünmesi gerekir. Çok küçük parçalar bağlam "
                "bütünlüğünü kaybeder; çok büyük parçalar ise gereksiz gürültü ve maliyet üretir. "
                "Genellikle 700–1000 karakterlik parçalar ve %15–20 örtüşme (overlap) ders "
                "notları ve teknik belgeler için dengeli bir başlangıç sağlar.\n\n"
                "Hibrit arama, iki güçlü tekniği birleştirir: BM25 kelime eşleşmesi teknik "
                "terimleri, kısaltmaları ve özel isimleri kesin biçimde yakalar; embedding "
                "tabanlı kosinüs benzerliği ise farklı kelimelerle sorulmuş anlamsal soruları "
                "bulur. İki skorun ağırlıklı birleşimi tek başına kullanılan yöntemlere göre "
                "daha tutarlı ve güvenilir sonuçlar verir."
            ),
            (
                "Sayfa 3 — Halüsinasyon Azaltma, Değerlendirme ve Bilişim Sistemleri Etkisi\n\n"
                "Güvenilir bir yapay zekâ uygulamasında sistem yönergesi (system instruction), "
                "modeli yalnızca sağlanan numaralı kaynaklarla sınırlamalı ve bilgi eksikse "
                "bunu açıkça belirtmesini istemelidir. Satır içi [1], [2] atıfları ve etkileşimli "
                "kaynak inceleyici, kullanıcının yapay zekâ çıktısına körü körüne güvenmesi "
                "yerine kanıt temelli karar vermesini sağlar.\n\n"
                "Bilişim sistemleri perspektifinden RAG, kurumların ve öğrencilerin dağınık PDF, "
                "rapor ve not arşivlerini sorgulanabilir bilgi varlıklarına dönüştürür. "
                "PostgreSQL gibi ilişkisel veri tabanlarıyla birleştiğinde doküman sürümleme, "
                "kategori bazlı çalışma defterleri ve sohbet geçmişi takibi kurumsal ölçekte "
                "kolayca yönetilebilir."
            ),
        ],
    },
]


def get_sample_metadata() -> list[dict]:
    return [
        {
            "id": item["id"],
            "title": item["title"],
            "language": item["language"],
            "description": item["description"],
            "page_count": len(item["pages"]),
        }
        for item in SAMPLES
    ]


def get_sample_by_id(sample_id: str) -> dict | None:
    for item in SAMPLES:
        if item["id"] == sample_id:
            return item
    return None
