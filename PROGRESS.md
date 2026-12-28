# SQL2STM — PROGRESS

## 28.12.2026 — Kapsam ve tasarım

**Durum:** INTENT.md ve mimari plan onaylandı; aggregation dahil edilerek geliştirme başlıyor.

Tamamlananlar:
- AI-Powered Programı proje rehberi incelendi (yedi kabul kriteri).
- Oracle örnek SELECT sorgusu, aggregation ve transaction tabloları olmadan CUSTOMER dimension için belirlendi.
- EDW_CUSTOMER_STM.xlsx sürüm 2, kullanıcı tarafından proje referans çıktısı olarak kabul edildi.
- Üst bilgi ve sekiz kolonlu STM standardı sabitlendi (JOIN CONDITION ayrı).
- Başarı ölçütleri, güvenlik sınırları ve mimari tanımlandı.
- Kullanıcı aggregation fonksiyonlarını kapsamda tutmamızı istedi; fact/transaction örnekleri ek test setine alınarak onay işlendi.

## Önerilen mimari

1. **UI** — Python tabanlı web arayüzü (öneri: Streamlit). SQL editörü/dosya yükleme, target schema.table, load method, analiz, önizleme, uyarılar ve Excel indirme.
2. **SQL Analyzer Tool** — Oracle dialect destekli AST parser (öneri: SQLGlot). SELECT projection sırası, alias ve scope, CTE/alt sorgu lineage, join graph, filtreler, aggregation, GROUP BY ve HAVING. SQL'i çalıştırmaz.
3. **Mapping Agent** — yapılandırılmış JSON şemasında fiziksel kaynaklar ve dönüşüm kurallarını çıkarır; parser çıktısı ve STM kural setini bağlam olarak alır; referans yanıtı almaz.
4. **Review Agent + Validation Harness** — kaynak/kolon ve projection kontrolleri, JOIN yol kontrolü, dönüşüm kapsamı, belirsizlik yönetimi. Review agent bulguları ve deterministik kontroller ile gerekirse sınırlı düzeltme; sorunlar çözülmezse kullanıcıya uyarı. Model çıktısı doğrulama olmadan güvenilir sayılmaz.
5. **Excel Exporter** — onaylanan üst bilgi, sekiz büyük harfli başlık ve hedef sırasıyla .xlsx oluşturur (öneri: openpyxl). Formül enjeksiyonunu önleyecek literal metin yazımı.
6. **Evaluation + Observability** — bağımsız beklenen sonuçlar, per-column kaynak/join/transform puanları, öncesi/sonrası skor, aşama süresi, uyarı ve hata özeti; gerçek LLM ve offline test çıktıları ayrılır.

LLM: API anahtarı ortam değişkenlerinden alınan yapılandırılabilir bulut modeli önerilir. Kullanıcının erişimi olan sağlayıcı belirlenecek; anahtar alınmayacak ya da sohbet/depo içinde paylaşılmayacak. Model kullanılamadığında offline test çalıştırılabilir, ancak bu gerçek model değerlendirmesi olarak sunulmaz.

## Kurs alanları

| Alan | Konu | Uygulamadaki karşılığı |
| --- | --- | --- |
| Context | System prompt, context engineering | STM standardı, AST/scope/lineage bilgisi, kaynak ve dönüşüm kuralları; prompt injection'a karşı SQL içeriklerinin veri olarak ele alınması |
| Action | Tool'lar, agent'lar | SQL analyzer, mapping agent, review agent, Excel exporter |
| Control (derinlemesine) | Evaluation harness, observability | Golden dataset, bağımsız test seti, otomatik doğrulama, hata raporu, aşama trace'leri ve ölçülen skorlar |

## Uygulama planı (onaylandı)

1. AGENTS.md, README.md, .gitignore, .env.example ve proje dizinlerini kur. Kütüphane seçimini güncel resmi belgelerle doğrula ve bağımlılıkları sabitle.
2. Onaylı örnek SQL ve STM'yi sentetik fixture olarak al; STM'yi test beklentilerine dönüştür. Test setine CTE, join zinciri, CASE, sabit, EXISTS, SUM, COUNT, AVG, COUNT DISTINCT, GROUP BY, HAVING, belirsiz kolon ve hatalı SQL gibi senaryolar ekle; beklenen sonuçları model çıktısından bağımsız tanımla.
3. SQL analyzer, yapılandırılmış mapping agent ve review agent'ı entegre et.
4. Deterministik güvenlik/doğrulama, sınırlı revizyon, evaluation ve trace katmanını oluştur.
5. Excel üretimini referans şablona uyarla; UI'a girdiler, durum, mapping, uyarı ve indirme işlevlerini bağla.
6. Unit/integration ve gerçek API değerlendirmelerini koş; hataları düzelt, ölçülen skorları ve kısıtları raporla.
7. Tek komutla çalıştırılabilir kurulum, README ve AGENTS dokümanlarını sonlandır; gizlilik ve depodaki örnek veri kontrolünü yap.
8. AI ile ekran akışını gösteren, altyazı, özgün arka plan müziği ve geçişleri olan kısa demo video hazırla (rehberde HyperFrames/brag seçenekleri var; erişim ve uygunluk kontrol edilecek).
9. Kullanıcının GitHub hesabı/erişimi ile herkese açık depoyu oluştur veya mevcut erişilebilir depoya aktar; README, test sonuçları ve video teslimatını doğrula.

## Kabul kriterlerine izlenebilirlik

| Kriter | Planlanan kanıt |
| --- | --- |
| 1. Gerçek ihtiyaç | STM otomasyonu; INTENT.md |
| 2. En az üç entegre bileşen | UI, AI pipeline, parser/exporter, evaluation ve trace |
| 3. Kurs konuları | README'de Context/Action/Control; evaluation derinlemesine |
| 4. Başkası için çalışır | Tek başlatma komutu ve AI video demo |
| 5. Ölçülmüş sonuç | Referans ve bağımsız testlerde sayısal değerlendirme; gerçek model koşusu |
| 6. Belgelenmiş açık repo | INTENT, README, PROGRESS, AGENTS ve public GitHub URL |
| 7. Güvenli | Sentetik fixture, .env/.gitignore, SQL çalıştırmama, gizli bilgi kontrolü |

## Açık kararlar

- INTENT.md ve mimari plan onayı alındı.
- LLM sağlayıcısı ve gerçek API testinin hangi ortamda/anahtarla yapılacağı (anahtar sohbet veya açık depoda bulunmayacak).
- GitHub repo yayınlama erişimi (teslim aşamasında gerekecek).

## 28.12.2026 — İlk çalışan uygulama paketi

- Oracle parser için güncel SQLGlot 30.41.0 kuruldu ve resmi AST/Oracle/lineage belgeleri incelendi. Portatif Python çözümü için openpyxl 3.1.5, yerel HTTP sunucusu ve statik UI seçildi; Streamlit yerine ek framework gerektirmeyen arayüz ile tek komutla başlangıç sağlandı.
- Parser/lineage, mapping ve review prompt'ları, OpenAI-compatible API bağlantısı, deterministik doğrulama, Excel exporter, basit local UI ve CLI kurulum tamamlandı.
- Onaylı CUSTOMER gold 31 satır olarak değişmeden test fixture'ına aktarıldı. Ayrı elle belirlenmiş FACT gold: 10 satır, SUM/AVG/COUNT(*)/COUNT DISTINCT/MIN/MAX, case aggregation, GROUP BY/HAVING ve join zinciri. Gold dosyaları modele gönderilmiyor.
- SQLGlot Oracle serializer TRUNC granularity 'MM' değerini eşdeğer 'MONTH' olarak normalize ediyor. Girdi SQL'i üst bilgide birebir saklanıyor.
- Offline evaluation: CUSTOMER 31/31, FACT 10/10 target/source/join/transformation kontrolleri; iki Excel format kontrolü başarılı. 13 unit/integration ve negatif test başarılı. Gerçek LLM değerlendirmesi değil; Fact transformation kontrolleri belirtilen SQL token/clauses üzerinden.
- HTTP API smoke testinde her iki örnek başarıyla işlendi ve indirilen Excel openpyxl ile açılarak üst bilgi, yükleme yöntemi, sorgu ve row count doğrulandı. JS syntax check başarılı.
- İlk Chromium kurulum denemesi ağda engellendi; npm üzerinden Chromium çalıştırılabilir dosyası sağlandı. Playwright ile Customer ve Fact ekranları, Excel indirme ve tarayıcı hatası kontrolü başarılı. Girdi değiştirilince eski sonuçların geçersizleştirilmesi ve JOIN CONDITION yatay kaydırma düğmesi eklendi.
- 24 saniyelik AI tarafından oluşturulan offline demo, gerçek uygulama ekran görüntüleri, altyazılar, geçişler ve özgün AI üretimi arka plan müziğiyle hazırlandı. Gerçek model çalışması gösterilmedi; demo açıkça offline olarak etiketlendi.
- API anahtarı/model ve GitHub auth mevcut değil: gerçek LLM ölçümü ve public repository teslimi açık. Anahtar sohbet veya repo içinde paylaşılmamalıdır.

## 28.12.2026 — Kullanıcı arayüzü sadeleştirme

- Customer ve Fact örneği butonları tek **Örnek SQL** butonuyla değiştirildi. Kullanıcının önceki testinde verilen müşteri-hesap özeti (19 hedef kolon, 5 fiziksel kaynak tablo) CTE, JOIN zinciri, CASE ve aggregation'ı tek örnekte gösteriyor.
- Ayrı JOIN CONDITION kaydırma butonu kaldırıldı. JOIN CONDITION, sekizinci STM kolonu olarak hem web tablosunda yatay kaydırmayla hem Excel'de korunuyor.
- Onaylı CUSTOMER ve bağımsız FACT değerlendirme fixture'ları değiştirilmedi. 14 otomatik test başarılı (yeni birleşik örnek için doğrulama testi eklendi); Chromium testi ile tek örnek butonu, JOIN butonunun yokluğu, 8 kolon, 19 sonuç, 5 kaynak, 0 uyarı ve Excel indirme doğrulandı.
- 24 saniyelik offline demo güncel UI ekranlarıyla yeniden oluşturuldu; önceki özgün müzik korundu. Gerçek LLM çağrısı ve GitHub yayınlama henüz yapılmadı.

## 28.12.2026 — Bileşen ve çalışma modu bilgi simgeleri

- SQL Analyzer, Mapping Agent, Review Agent, Validation & Export ve Çalıştırma modu yanına Türkçe bilgi (i) simgeleri eklendi. Fareyle üzerine gelme, klavye odağı ve dokunma desteklenir; Escape veya dışarı tıklama ile kapatılır.
- Açıklamalar gerçek mevcut davranışı belirtir: parser iki modda da taslak STM üretir; Mapping ve Review Agent yalnızca AI modunda çağrılır; doğrulama farklılık durumunda parser satırını korur; Excel dışa aktarma Openpyxl ile yapılır.
- Mobil görünümde de analiz akışı görünür hale getirildi. 14 otomatik test, JS syntax kontrolü ve Chromium testi başarılı: 5 hover + 5 dokunma, klavye odağı/Escape, pencere sınırları, 19 hedef kolon, 5 kaynak, 0 uyarı ve 8 kolonlu Excel indirme doğrulandı.
- Agent mantığı, STM şablonu, mevcut örnek SQL, API ayarları ve offline demo video değiştirilmedi. Gerçek LLM değerlendirmesi ve GitHub yayını hâlâ açık.

## 28.12.2026 — SQL2STM adı, saniye bazlı süreler ve Türkçe uyarılar

- Uygulama adı SQL2STM olarak güncellendi; tarayıcı başlığı, marka, footer, terminal ve paket belgelerine yansıtıldı. Paket kök dizini sql2stm.
- Analiz akışındaki süreler ve toplam süre kullanıcı arayüzünde Türkçe ondalık gösterimle saniye cinsinden gösteriliyor. Çalıştırılmayan LLM bileşenlerinde süre yerine çizgi gösteriliyor. Excel üretim süresi ayrıca ölçülüyor; toplam süreye dahil. İç evaluation trace milisaniye alanını geriye uyumluluk için koruyor.
- Sonuç açıklamasındaki Aggregation ibaresi ve ayrı WHERE / GROUP BY / HAVING / JOIN ve agent kontrol bulguları ayrıntı panelleri kaldırıldı. Aggregation desteği, SQL ifadesi, STM kuralları ve iç kontrol kanıtları korunuyor.
- Parser, API ve doğrulama hataları Türkçeleştirildi; HTTP 503/429 gibi durumlarda anlaşılır açıklama ve başarısız agent aşaması gösteriliyor. Review Agent yapılandırılmış hata kategorileri döndürecek şekilde güncellendi; uygulama kategorileri Türkçe mesajlara dönüştürüyor. Agent inceleme önerileri ve deterministik uyuşmazlıklar ayrı ayrıntı paneli yerine ana uyarı alanında gösteriliyor.
- 18 otomatik test, JS kontrolü, 31/31 CUSTOMER ve 10/10 FACT offline referans değerlendirmesi ve Chromium smoke testi başarılı. UI testinde AI aşamasında Türkçe bulgu ve süreler simüle model yanıtlarıyla doğrulandı; bu canlı LLM testi değildir.
- 24 saniyelik demo yeni ad, arayüz ve gerçek offline ekranlarla yeniden hazırlandı. AI modu açıklaması gösteriliyor; geliştirme ortamında gerçek Gemini erişimi/anahtarı bulunmadığı için gerçek LLM çalıştırma sahnesi henüz eklenemedi. Kullanıcıdan kendi ortamında sentetik SQL ile başarılı AI koşusunun ekran kaydı istendi; anahtar paylaşımı gerekmez.

## 28.12.2026 — Intelligent Workflow logosu ve AI durum metni

- Kullanıcının seçtiği akıllı iş akışı simgesi, mevcut lacivert logo alanına harici bağımlılık olmadan yerleştirildi. Uygulama ve terminalde yapılandırma durumu "AI Agent yapılandırıldı" olarak gösteriliyor; bu ifade API ayarlarının mevcut olduğunu belirtir, canlı bağlantı testi yapıldığı anlamına gelmez.
- 18 otomatik test ve tarayıcı smoke testi (offline ve simüle yapılandırılmış AI durumları, Excel indirme) başarılı. Mevcut SQL/STM mantığı değiştirilmedi. Offline demo yeni logo ile güncellendi, gerçek LLM kaydı hâlâ bekleniyor.

## 28.12.2026 — Kullanıcının gerçek LLM kaydından demo

- Kullanıcının sağladığı 239 saniyelik ekran kaydı gerçek AI Mapping + Review Agent modunda EDW.CUSTOMER için başarılı bir STM oluşturulmasını ve Excel çıktısının açılmasını içeriyor. Ekranda bildirilen sonuç: 31 hedef kolon, 7 fiziksel kaynak tablo, 0 uygulama uyarısı, 171,233 sn toplam; Mapping Agent 54,347 sn ve Review Agent 116,810 sn. Bunlar tek koşunun arayüzde raporlanan değerleridir, bağımsız gold doğruluk değerlendirmesi değildir.
- Demo 75,375 saniye, 1920×1080, H.264/AAC olarak düzenlendi. Kayan maddeli tanıtım, önemli tıklamalarda ince kırmızı çerçeveler, Türkçe anlatım bantları, gerçek agent sürelerinin yakın görünümü, Excel çıktısı ve sonuç özeti eklendi. Bekleme bölümü kısaltıldı ve gerçek süre açıkça belirtildi. Offline koşu gösterilmedi; önceki özgün AI enstrümantal müziği korundu.
- Video tüm sahneler için örnek karelerle görsel olarak ve FFmpeg ile dekodlama kontrolleriyle doğrulandı. Demo pakete eklendi; uygulama kodu, test fixture'ları ve önceki offline değerlendirme sonuçları değiştirilmedi. Bağımsız canlı model değerlendirmesi ve GitHub yayını halen açık.

## 28.12.2026 — Demo logo, metin ve müzik revizyonu

- Kullanıcının talebiyle bekleme notları video altyazılarından çıkarıldı; ekranda raporlanan gerçek toplam süre (171,233 sn) ve AI Agent süreleri korunuyor. Açılış ve kapanıştaki marka simgesi, uygulamanın mevcut SVG simgesi ve renkleriyle birebir değiştirildi.
- Müzik tek bir yeni AI üretimi enstrümantal parçadan, sessiz son bölümü ayıklanarak ve tempo uyarlanarak oluşturuldu; tekrar başlangıcı veya parça birleşimi kullanılmadı. Teknik ses kontrolünde son doğal fade dışında 0,3 sn ve üzeri sessizlik tespit edilmedi. Video 75,375 sn, Full HD H.264/AAC olarak doğrulandı. İşlevsel uygulama kodları değiştirilmedi.

## 28.12.2026 — Yayın hazırlığı ve teknik dokümantasyon

- README.md güncel mimari, kurulum, kurs konuları, otomatik test sonuçları, bağımsız offline referans skorları ve canlı AI koşusunun raporlanan süreleriyle tamamlandı. INTENT.md amaç, kapsam ve başarı hedefleriyle sınırlandırıldı; AGENTS.md yayın ve güvenlik kontrolü talimatlarıyla güncellendi.
- Ürün kodu, bağımlılıklar, test fixture'ları ve nihai demo videosu değiştirilmedi. Açık GitHub deposu, yayın erişimi ve depo hedefi belli olduğunda oluşturulacak/yayınlanacak; form teslimi ve depo URL doğrulaması henüz tamamlanmadı.
- Teslim paketi kontrolü: dokuz Python dosyasının sözdizimi ve JavaScript kontrolü başarılı; mevcut 27 dosyalı arşiv içeriğiyle kıyaslamada yalnızca dört belge değişti. Sentetik örnekler ve referans Excel (31 satır ve 8 mapping başlığı) incelendi, bilinen API/kişisel erişim anahtarı desenleri için tarandı; .env, .venv ve cache dosyaları arşiv dışında. Bu kontrol kapsamlı bir güvenlik denetimi değildir.

## 28.12.2026 — GitHub yayını

- Herkese açık depo: https://github.com/hakanoznamxxx/SQL2STM. Ana dal `main`; uygulama kaynakları, dört proje belgesi, örnek SQL sorguları, değerlendirme sonuçları, otomatik testler, referans Excel ve gerçek AI koşusundan hazırlanan demo yayımlandı.
- İlk yayın commit'i `3c2bf003a7017557364e99b5977c25ec860a49d2` için 27 dosyanın Git blob SHA değerleri ve boyutları teslim arşiviyle birebir eşleşti. Yayın durumunu yansıtmak üzere README ve PROGRESS güncellendi; işlevsel kaynaklar ve demo değişmedi.
- Bağımsız canlı model referans değerlendirmesi ile başvuru formu gönderimi bu yayından ayrı adımlardır.
