# SQL2STM — INTENT

**Durum:** Kullanıcı tarafından onaylandı (28.12.2026; aggregation kapsamda)

**Program:** AI-Powered Engineer

**Referans:** Onaylanan EDW_CUSTOMER_STM.xlsx (31 hedef kolon, 8 mapping kolonu; sürüm 2).

## Neden?

Veri ambarı projelerinde SQL SELECT sorgularının incelenip Source-to-Target Mapping (STM) dokümanına dönüştürülmesi zaman alan ve hataya açık bir analiz işidir. Özellikle birden fazla kaynak tablo, CASE ifadeleri, lookup, CTE, alt sorgular ve join zincirleri içeren sorgularda kolonların gerçek kaynaklarının ve dönüşüm kurallarının eksiksiz tespit edilmesi gerekir.

Amacım, bu işlemi AI agent'ları ile otomatikleştiren, güvenilirliği ölçülebilen ve standart bir Excel çıktısı üreten bir araç geliştirmektir. Analistin teknik inceleme ve onay görevini ortadan kaldırmak değil, manuel dokümantasyon yükünü azaltmak istiyorum.

## Kimin için?

Veri ambarı ve ETL/ELT projelerinde çalışan veri mühendisleri, veri modelleyicileri, DWH analistleri ve çözüm mimarları.

## Ne yapacak?

1. Kullanıcı, bir SQL SELECT sorgusunu yapıştırır veya .sql dosyası olarak yükler; hedef tablo adını (ör. EDW.CUSTOMER) ve yükleme yöntemini belirtir. Yükleme yöntemi verilmezse NOT SPECIFIED kullanılır.
2. Uygulama Oracle SQL sorgusunu çalıştırmadan analiz eder. Hedef kolonları SELECT sırasına göre, fiziksel kaynak tablo/kolonları, dönüşüm ifadelerini ve JOIN koşullarını tespit eder.
3. Mapping agent, analiz edilmiş SQL bağlamından her hedef kolon için bir STM kaydı oluşturur. Kontrol agent, üretilen mapping'i SQL ve kurallarla karşılaştırır; belirsizlikleri ve tutarsızlıkları raporlar. Deterministik doğrulamalar da bağımsız olarak çalışır.
4. Kullanıcı arayüzünde mapping tablosu, kontrol sonucu, uyarılar ve aşama durumları görüntülenir. Kullanıcı sonucu inceler ve Excel olarak dışarı alır.
5. Excel standardı, onaylanan STM ile uyumlu olacaktır:

Üst bilgi:
- TARGET TABLE NAME
- TARGET LOAD METHOD
- SQL QUERY (girilen sorgunun tamamı)

| TARGET SCHEMA | TARGET TABLE | TARGET COLUMN | SOURCE SCHEMA | SOURCE TABLE | SOURCE COLUMN | TRANSFORMATION RULE | JOIN CONDITION |
| --- | --- | --- | --- | --- | --- | --- | --- |

Bir hedef kolon için bir satır. Fiziksel kaynaklar çokluysa tablo/kolon ilişkisi kaybolmayacak biçimde ayrılarak yazılır. Kaynaksız sabit ve sistem ifadelerinde kaynak alanları "-" olur. CTE alias'ları fiziksel tablo yerine kullanılmaz. JOIN CONDITION alanında ilgili kolonun kaynak tablosuna ulaşan gerekli JOIN zinciri bulunur; korele EXISTS gibi SELECT ifadesinin parçası olan koşullar TRANSFORMATION RULE içinde korunur. Genel WHERE filtreleri sorgu üst bilgisinde aynen korunur; kullanıcı isteğiyle ayrı filtre paneli arayüzden kaldırılmıştır. Aggregation fonksiyonları, DISTINCT, GROUP BY ve HAVING ilişkisi TRANSFORMATION RULE alanında gösterilir; COUNT(*) kaynak satır düzeyinde * ile belirtilir, fiziksel kolon uydurulmaz. Yeni Excel kolonu eklenmez.

## Kapsam

- Oracle SQL: doğrudan eşleme, alias, birden fazla tablo, INNER/LEFT JOIN, CASE, NVL/COALESCE, CAST, metin/tarih işlemleri, sabitler, SYSDATE, CTE, ROW_NUMBER ile kayıt seçimi, korele EXISTS ve WHERE filtreleri; SUM, COUNT, AVG, MIN, MAX, COUNT DISTINCT, GROUP BY ve HAVING dâhil aggregation içeren fact/transaction sorguları.
- Örnek dimension: EDW.CUSTOMER; yedi fiziksel ODS tablosu, 31 hedef kolon. Kullanıcının onayladığı STM, referans beklenen çıktı olarak ele alınır.
- Birden fazla bağımsız sentetik test sorgusu ile ölçüm (dimension ve aggregation içeren fact/transaction senaryoları); referans mapping'lerin agent istemine dahil edilmemesi.
- Tek komutla çalıştırılabilir kullanıcı arayüzü, gerçek LLM entegrasyonu, test/evaluation sonuçları ve AI tarafından hazırlanmış demo video.
- Kullanıcıya açık belirsizlik uyarısı; kaynak tespiti için yeterli SQL bilgisi yoksa uydurma kaynak yerine çözümlenemeyen durum olarak işaretleme.

## Kapsam dışı

- SQL'i veri tabanında çalıştırmak, veri çekmek, ETL işlemi veya hedef tablo DDL/DML üretmek.
- Diğer SQL dialect'lerinin tam desteği.
- Kolon şeması/veri sözlüğü olmadan güvenilir biçimde çözülemeyen SELECT * veya belirsiz unqualified kolonların tahmini.
- Şirket/müşteri verisi, gerçek kimlik verisi, parola, API anahtarı ve benzeri gizli bilgilerin açık depoya konması.

## Başarıyı nasıl ölçeceğiz? (onaylanan kabul hedefleri)

- Referans CUSTOMER senaryosunda hedef kolon kapsamı: 31/31 (%100); aynı SELECT sırası, tekrarsız ve eksiksiz.
- Referans CUSTOMER senaryosunda fiziksel kaynak eşleştirme doğruluğu: %100 (hedef kolon başına fiziksel kaynak kolon kümeleri).
- Referans CUSTOMER senaryosunda gerekli JOIN zincirlerinin doğruluğu: %100; gereksiz veya yanlış JOIN bulunmaması.
- Dönüşüm kuralı kapsamı: en az %95, bağımsız tanımlanmış beklenen ifade/semantik kontrol maddelerine göre; kritik mantık (CASE, CTE sıralaması, EXISTS, sabit ve NULL, aggregation, GROUP BY ve HAVING) için tam kapsam.
- Ek bağımsız sentetik testlerde her bir mapping ve dönüşüm kategorisi için sayısal doğruluk; bilinmeyen durumlarda tahmin yapılmadığını gösteren negatif testler.
- Kaynak, join, dönüşüm ve format hataları diğer skorlardan ayrı raporlanır; gerçek LLM ile koşulan değerlendirme ve offline testler birbirine karıştırılmaz.
- Excel üst bilgisi, sekiz büyük harfli başlığı ve satır düzeni referans şablona uyar.
- Gerçek model çalıştırmasının doğrulama öncesi/sonrası skorları, süre ve hata/uyarı sayıları izlenir; manuel hazırlama zamanı ancak gerçek ölçüm varsa kıyaslanır.

## Güvenlik ve teslim

Yalnızca sentetik SQL ve örnek STM kullanılır. Uygulama SQL'i yürütmez. API anahtarları yerel .env dosyasındadır, Git'e eklenmez. Bulut LLM kullanıldığında sorgunun sağlayıcıya gönderileceği arayüzde açıklanır; gerçek şirket/müşteri sorgusu gönderilmemelidir. Açık GitHub deposu, tek komutla başlatma, README.md, PROGRESS.md, AGENTS.md, INTENT.md, ölçülmüş değerlendirme sonuçları ve AI tarafından hazırlanmış kısa video demo teslim edilecektir.
