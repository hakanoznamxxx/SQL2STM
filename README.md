<a name="turkce"></a>

# SQL2STM — Akıllı Source-to-Target Mapping Üreticisi

**Türkçe** | [English](#english)

**SQL2STM | Intelligent Workflow** — AI-Powered Engineer projesi.

Veri ambarı analistleri, veri mühendisleri ve çözüm mimarları için geliştirilmiş, açık bir GitHub deposunda yayımlanan ve yerel ortamda çalışan bir prototiptir. Oracle SELECT sorgularını analiz eder, fiziksel kaynak kolonlarını belirler, dönüşüm kurallarını ve ilgili JOIN koşullarını dokümante eder ve standart bir Source-to-Target Mapping (STM) Excel dosyası oluşturur. Amaç, analistin inceleme ve kontrol sürecini koruyarak manuel dokümantasyon eforunu azaltmaktır. Uygulama SQL çalıştırmaz ve kaynak sistem metadatası üzerinden yapılacak doğrulamanın yerine geçmez.

## Hızlı başlangıç

Python 3.11 veya üzeri gereklidir (Python 3.12 ile test edilmiştir). Windows, macOS veya Linux ortamında proje dizininde bir terminal açarak aşağıdaki komutu çalıştırın:

```bash
python run.py
```

Windows'ta `python` komutu tanınmıyorsa ve Python Launcher kuruluysa, uygun Python sürümüyle aşağıdaki komutu kullanabilirsiniz:

```bash
py run.py
```

Başlatma betiği yerel bir sanal ortam oluşturur, gerektiğinde sürümleri sabitlenmiş bağımlılıkları yükler ve uygulamayı **http://127.0.0.1:8765/** adresinde başlatır. Offline SQL analizi için API anahtarı gerekmez. Uygulamayı durdurmak için Ctrl+C kullanın. Bağımlılıklar önceden yüklenmişse `python run.py --no-install` komutuyla başlatabilirsiniz.

## AI Agent yapılandırması

`.env.example` dosyasını yerel bir `.env` dosyasına kopyalayın. OpenAI uyumlu Chat Completions API ve JSON nesnesi çıktısını destekleyen bir sağlayıcı/model için `LLM_API_KEY` ve `LLM_MODEL` değerlerini tanımlayın; gerektiğinde `LLM_BASE_URL` değerini güncelleyin. Uygulamayı yeniden başlatın, AI çalışma modunu seçin ve sentetik SQL kullanımı için gerekli gönderim iznini verin.

Mapping Agent ve bağımsız Review Agent çağrıları, referans STM sonuçlarını değil, SQL sorgusunu ve SQL Analyzer tarafından üretilen yapılandırılmış analiz bulgularını kullanır. Deterministik doğrulama mekanizması, sekiz mapping alanının tamamını parser çıktısıyla karşılaştırır. İncelenen satır farklılık içeriyorsa güvenli parser çıktısı geri yüklenir ve uyuşmazlıklar raporlanır. API hataları açıkça gösterilir; offline bir çalışma, LLM çalıştırılmış gibi sunulmaz.

Gerekli anahtar ve model ayarları tanımlandığında uygulama başlığında **AI Agent yapılandırıldı** ifadesi görüntülenir. Bu, yapılandırmanın mevcut olduğunu gösterir; canlı API bağlantısının başarılı olduğuna dair bir bağlantı testi değildir.

API anahtarınızı Git deposuna, ekran görüntülerine, sohbetlere veya dışa aktarılan dosyalara eklemeyin. AI modunda SQL sorgusu yapılandırılan sağlayıcıya gönderilir. Bu prototipte yalnızca sentetik SQL kullanılmalıdır. SQL çalıştırılmaz ve veritabanı bağlantısı gerekmez. Sunucu yalnızca yerel ağ döngüsü (loopback) adresine bağlanır; herkese açık üretim ortamı için değil, yerel demo amacıyla tasarlanmıştır.

## Çalışma akışı

1. SELECT sorgusunu yapıştırın veya bir `.sql` dosyası yükleyin. **Örnek SQL** butonu, doğrudan eşleştirme, JOIN, CTE ve aggregation içeren sentetik müşteri/hesap özeti sorgusunu sağlar.
2. Hedef tabloyu `SCHEMA.TABLE` biçiminde girin ve yükleme yöntemini seçin. Yükleme yöntemi otomatik olarak çıkarılmaz.
3. STM oluşturun; kaynak kolonları, dönüşüm kurallarını, JOIN ilişkilerini, filtreleri, uyarıları ve aşama sürelerini saniye cinsinden inceleyin. Parser ve agent bulguları ana uyarı alanında Türkçe gösterilir. Ayrıntılı WHERE / GROUP BY / HAVING ve agent inceleme panelleri arayüzde gösterilmez. SQL sorgusu, mapping kuralları ve iç değerlendirme kanıtları korunur.
4. XLSX dosyasını indirin. Excel çıktısı üç üst bilgi alanını, gönderilen SQL sorgusunun tamamını ve belirlenen sıradaki sekiz büyük harfli mapping kolonunu içerir.

**Aggregation fonksiyonları desteklenmektedir.** SUM, COUNT(*), COUNT(DISTINCT...), AVG, MIN, MAX, GROUP BY, HAVING, aggregation içinde CASE ifadeleri ve basit CTE'ler üzerinden aggregate kolonlar kapsama dahildir. COUNT(*) ve COUNT(sabit değer) işlemlerinde, fiziksel kolon adı üretilmez; kaynak satır kümeleri * işaretiyle gösterilir. GROUP BY ve HAVING de dönüşüm bağlamına dahil edilir. Arayüzde tek bir birleşik örnek bulunur. İlk CUSTOMER ve bağımsız FACT test senaryoları değerlendirme amacıyla ayrı tutulur; referans CUSTOMER mapping sonucu değiştirilmemiştir.

Çalıştırma modu ve analiz akışındaki her aşamanın yanında bulunan bilgi (i) butonları, bileşenin görevini ve offline/AI modlarındaki çalışma durumunu açıklar. Bilgiyi görmek için butonun üzerine gelin, klavyeyle odaklanın veya dokunun; Escape tuşu ya da alanın dışına tıklamak açıklamayı kapatır.

## Mimari

- `app/analyzer.py`: SQLGlot Oracle AST, sorgu kapsamlarının incelenmesi, CTE çözümleme, fiziksel kaynak ve JOIN ilişkilerinin belirlenmesi. SQL çalıştırmaz.
- `app/agents.py`: Mapping ve Review Agent için ayrı system prompt'lar, yapılandırılmış JSON kullanan LLM çağrıları, deterministik uyum kontrolü, uyarılar ve işlem izleri.
- `app/exporter.py`: Metinleri olduğu gibi yazan, Excel formül enjeksiyonunu önleyen, belirlenen üst bilgileri ve kolon başlıklarını içeren Excel üreticisi.
- `app/server.py` / `app/static/`: Yerel HTTP API ve farklı ekran boyutlarına uyum sağlayan web arayüzü.
- `evaluation/run.py`: Bağımsız beklenen sonuç kontrolleri. CUSTOMER referans sonucu, belirlenen STM dosyasından elde edilmiştir; FACT referansı ayrıca tanımlanmıştır. Referans sonuçlar LLM'e gönderilmez.
- `tests/test_mapgen.py`: Birim, entegrasyon ve negatif senaryo testleri; simüle edilmiş (**mock**) LLM doğrulama mekanizması testi.

## Proje kapsamında uygulanan eğitim konuları

| Alan | Konu | Uygulama |
|---|---|---|
| Context | System prompt | Mapping ve Review Agent için ayrı prompt'lar; SQL'in veri olarak işlenmesi |
| Context | Context engineering | SELECT kolon sırası, sorgu kapsamları, JOIN ilişkileri, dönüşüm bağlamı ve uyarılardan oluşan yapılandırılmış parser bulguları |
| Action | Tools | Oracle SQL Analyzer ve XLSX üreticisi |
| Action | Agents | Mapping ve Review görevleri için yapılandırılabilir, gerçek LLM çağrıları |
| Control | Evaluation harness (in depth) | Sabit CUSTOMER referansı, bağımsız FACT referansı, yapılandırılmış kaynak ve JOIN kontrolleri, ifade/CTE değişmezleri, format ve negatif senaryo kontrolleri |
| Control | Observability | Aşama süreleri, durum, sağlayıcı ilettiğinde token kullanımı, uyuşmazlıklar ve ilk/inceleme/nihai sonuçların parser ile uyumu; API anahtarı veya SQL loglanmaz |

## Değerlendirme

Kurulumdan sonra proje dizininde aşağıdaki komutlarla testleri çalıştırabilirsiniz:

- Windows: `.venv\Scripts\python -m unittest discover -s tests -v`
- macOS/Linux: `.venv/bin/python -m unittest discover -s tests -v`
- Offline değerlendirme: ilgili Python yorumlayıcısıyla `-m evaluation.run --out evaluation/offline-results.json` komutunu çalıştırın.
- Gerçek bulut LLM değerlendirmesi: `.env` dosyasını yapılandırın ve `-m evaluation.run --mode ai --out evaluation/ai-results.json` komutunu çalıştırın. Sağlayıcıya yalnızca paketteki iki sentetik sorgu gönderilir.

Ölçülen **offline** sonuçlar (bkz. [offline-results.json](evaluation/offline-results.json)): CUSTOMER için 31/31, FACT için 10/10 hedef kolon; kaynak kümeleri, normalize edilmiş JOIN koşulları ve dönüşüm kontrolleri başarılıdır. Her iki Excel format kontrolü de başarıyla tamamlanmıştır. FACT dönüşüm kontrolleri belirtilen zorunlu SQL öğelerini ve ifadelerini doğrular; tam anlamsal eşdeğerlik garantisi vermez. CUSTOMER karşılaştırmaları AST normalizasyonu (kolon niteleyicilerinin kaldırılması ve ayrıca fiziksel kaynak kontrolü) ile CTE değişmezlerini kullanır. Simüle edilmiş agent uyuşmazlıkları ve Türkçe hata mesajı kontrolleri de dahil olmak üzere 18 otomatik test başarılıdır. Bu skorlar test senaryolarına özgüdür; ölçülmüş bir LLM doğruluk skoru veya canlı veritabanı doğruluk garantisi değildir.

## Doğrulama sonuçları

| Değerlendirme | Sonuç | Kapsam |
|---|---|---|
| Otomatik birim ve entegrasyon testleri | 18 başarılı | Kaydedilmiş önceki test çalışması; negatif ve mock-agent senaryoları dahil |
| Offline CUSTOMER senaryosu | Kontrol kategorilerinin her birinde 31/31 | Hedef kolonlar, fiziksel kaynaklar, normalize edilmiş JOIN koşulları ve dönüşüm kontrolleri |
| Offline FACT senaryosu | Kontrol kategorilerinin her birinde 10/10 | Hedef kolonlar, fiziksel kaynaklar, normalize edilmiş JOIN koşulları ve gerekli dönüşüm öğeleri |
| Excel formatı | 2/2 başarılı | Üç üst bilgi alanı, sekiz kolon başlığı ve beklenen satır sayısı |
| Gerçek AI çalışması (ekran kaydı) | 31 hedef kolon, 7 fiziksel kaynak tablo, 0 raporlanan uyarı | Sentetik EDW.CUSTOMER sorgusu |
| Bağımsız bulut LLM referans değerlendirmesi | Geliştirme ortamında çalıştırılmadı | Değerlendirme altyapısı mevcut; sonuçların yeniden üretilmesi ve genişletilmesi için kullanılabilir |

Ekran kaydında görüntülenen gerçek AI çalışma süreleri:

| Aşama / metrik | Süre (saniye) |
|---|---:|
| SQL Analyzer | 0,035 |
| Mapping Agent | 54,347 |
| Review Agent | 116,810 |
| Uygulamanın raporladığı toplam süre | 171,233 |

Bu değerler, tek bir çalışma için uygulama tarafından raporlanan ölçümlerdir; genel LLM doğruluğunu veya çalışma süresi garantisini ifade etmez. INTENT.md dokümanında tanımlanan başarı kriterleri değişmemiştir.

## Demo videosu

[SQL2STM_Demo.mp4](demo/SQL2STM_Demo.mp4) — Sentetik EDW.CUSTOMER sorgusunun gerçek LLM çalışmasına ait ekran kaydından oluşturulmuş 75 saniyelik Full HD demo videosu. SQL sorgusunun girilmesi, yükleme yönteminin seçilmesi, AI modu ve gönderim izni, STM oluşturulması, aşama süreleri, mapping sonuçları ve dışa aktarılan Excel dosyası gösterilmektedir.

Gerçek çalışma sonucunda 31 hedef kolon, 7 fiziksel kaynak tablo, 0 uygulama uyarısı ve toplam 171,233 saniye çalışma süresi raporlanmıştır (Mapping Agent 54,347 sn; Review Agent 116,810 sn). Demo kısa bir sunum formatına göre düzenlenmiştir; gerçek ölçüm süresi ekranda görünür. Video, uygulamanın orijinal logosuyla hazırlanan hareketli Türkçe açılış ve kapanış, vurgulanan işlemler, profesyonel Türkçe açıklamalar ve kesintisiz, özgün AI üretimi enstrümantal müzik içerir. Offline çalışma gösterilmez.

Demo, başarılı bir gerçek LLM çalışmasının kanıtıdır; bağımsız bir referans STM doğruluk değerlendirmesi değildir. Sunum, görsel düzenleme, animasyon, açıklamalar ve müzik AI ile hazırlanmıştır; gerçek LLM ekran kaydı proje sahibi tarafından sağlanmıştır. API anahtarları kaydedilmemeli veya paylaşılmamalıdır.

## Bilinen sınırlamalar ve kalan teslim adımları

- Oracle SELECT sorgularının belirli bir alt kümesi desteklenir; SQL çalıştırma veya DDL/DML desteği yoktur. Tüm SQL dialect'leri ve genel amaçlı SQL derleyici işlevi kapsam dışındadır. UNION/küme operatörleri, bağımsız SELECT *, alias'ı olmayan hesaplanan ifadeler ve tekrarlanan hedef kolon adları açıkça reddedilir.
- Fiziksel kolonların varlığı ve veri tipi ile niteleyicisi bulunmayan belirsiz kolon referansları, şema/katalog metadatası olmadan güvenilir biçimde doğrulanamaz. Belirsizlikler işaretlenir; çözümlenemeyen değerler incelenmelidir. Test edilen kapsamın dışındaki karmaşık Oracle yapıları, tırnaklı tanımlayıcılar, eski outer join sözdizimi, ilişkili JOIN ifadeleri ve iç içe/recursive senaryolar analist incelemesi gerektirir.
- Excel satır yüksekliği sınırlıdır. Çok uzun SQL sorguları ve dönüşüm kuralları Excel'in hücre karakter sınırı dahilinde eksiksiz saklanır; metnin tamamını görmek için hücreyi açmak gerekebilir.
- Gerçek LLM metrikleri ekran kaydı alınan çalışmayı temsil eder. Bağımsız bulut referans değerlendirmesi, mevcut değerlendirme altyapısıyla ayrıca yapılabilir. Pakette kimlik bilgisi veya API anahtarı bulunmaz. HTTP/API, JavaScript sözdizimi, birleşik örnek sorgunun Chromium arayüz testi ve Excel indirme kontrolleri başarıyla tamamlanmıştır. Demo gerçek bir başarılı LLM çağrısını, uygulamanın raporladığı metrikleri ve Excel çıktısını gösterir; bu metrikler bağımsız doğruluk skorları değildir. Proje [hakanoznamxxx/SQL2STM](https://github.com/hakanoznamxxx/SQL2STM) adresinde yayımlanmıştır. Açık depo uygulamayı, kaynak kodunu, dokümantasyonu, değerlendirme senaryolarını ve demoyu içerir; internet üzerinden çalışan bir uygulama yayını değildir.
- Kimlik doğrulama, eşzamanlı kullanım, veri yönetişimi, tenant izolasyonu, sağlayıcının veri saklama politikası ve harici ortamda yayın gibi üretim ortamı gereksinimleri bu yerel prototipin kapsamı dışındadır.

## Teknik referanslar

- SQLGlot API: https://sqlglot.com/sqlglot.html
- SQLGlot scope ve lineage: https://sqlglot.com/sqlglot/lineage.html
- Oracle generator: https://sqlglot.com/sqlglot/generators/oracle.html
- OpenAI Chat API: https://platform.openai.com/docs/api-reference/chat/create
- openpyxl: https://openpyxl.readthedocs.io/en/stable/tutorial.html
- Python HTTP sunucusu (yalnızca yerel prototip): https://docs.python.org/3/library/http.server.html

---

<a name="english"></a>

[↑ Türkçe](#turkce) | **English**

# SQL2STM — Intelligent Source-to-Target Mapping Generator

**SQL2STM | Intelligent Workflow** — AI-Powered Engineer project.

A local prototype published in a public repository for data warehouse analysts, data engineers and solution architects. Analyze Oracle SELECT SQL, trace physical source columns, document transformations and relevant joins, and download a standardized STM Excel. The aim is to reduce manual documentation effort while preserving analyst review; it is not a SQL executor or a substitute for validation against source-system metadata.

## Quick start

Python 3.11+ (tested with Python 3.12). On Windows, macOS or Linux, open a terminal in the project directory and run:

```bash
python run.py
```

On Windows, if the `python` command is not recognized and the Python Launcher is installed, use `py run.py` instead (with an appropriate installed Python version).

The bootstrap creates a local virtual environment, installs pinned dependencies if needed, and starts the application at **http://127.0.0.1:8765/**. Offline SQL analysis runs without an API key. Stop with Ctrl+C. If dependencies are already installed, use `python run.py --no-install`.

## Real AI agents

Copy `.env.example` to a local `.env` file, fill in `LLM_API_KEY` and `LLM_MODEL` for a provider/model that supports an OpenAI-compatible Chat Completions API and JSON-object output; adjust `LLM_BASE_URL` if required. Restart the app. Select AI mode and confirm the synthetic-query consent. The mapping and independent review calls use the SQL and structured parser facts, not the golden fixtures. A deterministic gate checks all eight fields against the parser draft; if a reviewed row differs, the safe draft is restored and discrepancies are reported. An API failure is shown explicitly; the app never pretends an offline run used an LLM.

The header displays **AI Agent yapılandırıldı** when the required key and model settings are present; this is a configuration indicator, not a successful live API connectivity check.

Never put your key in Git, screenshots, chat, or exported files. SQL in AI mode is sent to the configured endpoint. Use only synthetic SQL with this prototype. No SQL is executed, and no database connection is needed. This server binds to loopback and is designed for a local demo, not public production deployment.

## Workflow

1. Paste SELECT SQL or load a .sql file. Use the single Örnek SQL button for a synthetic customer/account summary that combines direct mapping, joins, CTE and aggregation.
2. Enter the target as SCHEMA.TABLE and select load method (not inferred).
3. Generate STM and inspect source columns, transformation rules, join paths, filters, warnings, and stage durations in seconds. Parser and agent findings are presented in Turkish in the main warning area; the detailed WHERE / GROUP BY / HAVING and agent review panels are not displayed. The SQL, mapping rules, and internal evaluation evidence are retained.
4. Download the XLSX. It contains the three metadata fields, the exact submitted query, and the eight uppercase columns in the approved order.

**Aggregation is supported.** Includes SUM, COUNT(*), COUNT(DISTINCT...), AVG, MIN, MAX, GROUP BY, HAVING, CASE-inside-aggregation, and aggregate projections through simple CTEs. For COUNT(*)/COUNT(constant), sources are row sets marked with *, not fabricated physical columns. Grouping and HAVING are also included in transformation context. The UI has one combined sample. The original CUSTOMER and independent FACT fixtures remain separate for evaluation; the approved CUSTOMER mapping is unchanged.

The information (i) buttons next to the execution mode and each pipeline stage explain their actual responsibilities and offline/AI availability. Hover, keyboard focus or tap to view; Escape or an outside click dismisses the tooltip.

## Architecture

- `app/analyzer.py`: SQLGlot Oracle AST, scope traversal, CTE resolution, physical source and join evidence. No executor.
- `app/agents.py`: separate system prompts, mapping/review LLM calls using structured JSON; deterministic agreement gate, warnings and trace.
- `app/exporter.py`: literal-text Excel exporter, no formula injection, approved metadata and headers.
- `app/server.py` / `app/static/`: local HTTP API and responsive web interface.
- `evaluation/run.py`: independent expected-results checking. Customer gold is derived from the approved STM file, Fact gold is manually specified. No gold reference data is sent to the model.
- `tests/test_mapgen.py`: unit/integration and negative cases, including a **mock** LLM validation gate test.

## Course topics

| Area | Topic | Implementation |
|---|---|---|
| Context | System prompt | Separate Mapping and Review agent prompts; SQL treated as data |
| Context | Context engineering | Structured parser evidence: SELECT order, scopes, joins, transformation context and warnings |
| Action | Tools | Oracle SQL analyzer and XLSX exporter |
| Action | Agents | Real configurable LLM calls with mapping and review roles |
| Control | Evaluation harness (in depth) | Frozen CUSTOMER gold, separately authored FACT gold, structured source and join checks, expression/CTE invariants, format checks and negative tests |
| Control | Observability | Stage duration, status, token usage where provided, discrepancies, before/review/final parser agreement; no API key or SQL logs |

## Evaluation

From the project directory after setup:
- Windows: `.venv\Scripts\python -m unittest discover -s tests -v`
- macOS/Linux: `.venv/bin/python -m unittest discover -s tests -v`
- Offline evaluation: run the corresponding Python interpreter with `-m evaluation.run --out evaluation/offline-results.json`.
- True cloud evaluation: configure .env and run `-m evaluation.run --mode ai --out evaluation/ai-results.json`. This sends only the two included synthetic queries to the provider.

Measured **offline** result (see [offline-results.json](evaluation/offline-results.json)): 31/31 CUSTOMER + 10/10 FACT target columns, source sets, normalized joins and transformation checks passed; both workbook format checks passed. Fact transformation checks validate the listed required tokens/clauses, not complete semantic equivalence. Customer comparisons use AST normalization (unqualification plus separate physical-source checks) and CTE invariants. 18 automated tests passed, including simulated agent discrepancies and Turkish error localization. These scores are fixture-specific; they are not a measured LLM score or live-database correctness guarantee.

## Validation results

| Evidence | Result | Scope |
|---|---|---|
| Automated unit and integration tests | 18 passed | Previously recorded test run; includes negative and mock-agent cases |
| Offline CUSTOMER fixture | 31/31 per checked category | Target, physical sources, normalized joins and transformation checks |
| Offline FACT fixture | 10/10 per checked category | Target, physical sources, normalized joins and required transformation tokens/clauses |
| Workbook format | 2/2 fixtures passed | Three metadata fields, eight headers, expected row count |
| Actual AI run (user recording) | 31 target columns; 7 physical source tables; 0 reported warnings | Synthetic EDW.CUSTOMER |
| Independent cloud golden-fixture evaluation | Not run in the development environment | Harness is available; optional for reproducing and extending the evidence |

Actual AI execution durations, from the recorded UI:

| Stage / metric | Time (seconds) |
|---|---:|
| SQL Analyzer | 0.035 |
| Mapping Agent | 54.347 |
| Review Agent | 116.810 |
| Total application-reported elapsed time | 171.233 |

These are single-run, application-reported measurements, not general LLM accuracy or a latency guarantee. The approved success criteria in INTENT.md remain unchanged.

## Demo

See [demo/SQL2STM_Demo.mp4](demo/SQL2STM_Demo.mp4). The 75-second Full HD demo is edited from the user-provided recording of an actual LLM run for the synthetic EDW.CUSTOMER query. It shows SQL entry, load method, AI mode and consent, STM generation, stage durations, mapping results, and the exported workbook. The actual run reported 31 target columns, 7 physical source tables, 0 application warnings and 171.233 seconds elapsed (Mapping Agent 54.347 s, Review Agent 116.810 s). Waiting footage has been edited for the short demo; the true measured duration remains visible. Animated Turkish introduction and closing with the exact application logo, highlighted actions, professional Turkish captions and a continuous newly generated instrumental soundtrack are included. No offline execution is demonstrated. This is evidence of one successful user-recorded run, not an independent golden-fixture evaluation. The presentation, visual editing, animation, captions and soundtrack were made by AI; the underlying live-LLM screen capture was supplied by the project owner. Do not record or share API keys.

## Known limitations / remaining delivery steps

- Oracle SELECT subset, no SQL execution or DDL/DML. No full dialect coverage or arbitrary SQL compiler. UNION/set operators, standalone SELECT *, missing computed aliases, and duplicate target names are explicitly rejected.
- Physical column existence/type and ambiguous unqualified references cannot be reliably verified without a schema/catalog. Ambiguity is flagged; unresolved values must be reviewed. Complex Oracle constructs, quoted identifiers, legacy outer joins, correlated joins and nested/recursive cases outside the tested subset require analyst review.
- Excel displays a finite row height; very long SQL/rules are stored intact within Excel's cell length limit, and may require opening the cell to see all text.
- The reported live LLM metrics represent the recorded execution. Independent cloud golden-fixture scoring is available through the evaluation harness and is separate from these metrics. No credentials are included. HTTP/API and JS syntax checks, plus Chromium UI smoke tests for the combined example and an Excel download passed. The included demo shows an actual successful LLM invocation recorded by the user, with the application-reported metrics and Excel output; these metrics are not independent accuracy scores. The project is published at [hakanoznamxxx/SQL2STM](https://github.com/hakanoznamxxx/SQL2STM). The public repository provides the application, source code, documentation, evaluation fixtures and demo; it is not a hosted application.
- Production hardening (auth, concurrency, data governance, tenant isolation, provider retention policy, external deployment) is outside this local prototype.

## Technical references

- SQLGlot API: https://sqlglot.com/sqlglot.html
- SQLGlot scope and lineage: https://sqlglot.com/sqlglot/lineage.html
- Oracle generator: https://sqlglot.com/sqlglot/generators/oracle.html
- OpenAI Chat API: https://platform.openai.com/docs/api-reference/chat/create
- openpyxl: https://openpyxl.readthedocs.io/en/stable/tutorial.html
- Python HTTP server (local prototype only): https://docs.python.org/3/library/http.server.html
