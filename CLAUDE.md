# Otomatik Video Üretim Sistemi — Proje Kuralları

Bu depo; Instagram Reels, TikTok, YouTube Shorts ve YouTube uzun videoları için
Türkçe, merak uyandıran, sinematik canlandırmalı videoları otomatik üreten sistemdir.
Bu dosyadaki kurallar her oturumda geçerlidir.

## 0. Kanal

- Tek kanal: **Yapay Bilgin** — https://www.youtube.com/@yapaybilgin
  (kanal ID: UCAHOTfIjJkMvy1GDfxSIbDA). Tüm videolar bu kanal için üretilir.
- Herkese açık istatistik: `https://www.youtube.com/feeds/videos.xml?channel_id=UCAHOTfIjJkMvy1GDfxSIbDA`
  (son 15 video: tarih, izlenme, beğeni).
- Instagram: https://www.instagram.com/yapay_bilgin (giriş yapmadan veri alınamıyor; istatistik için
  kullanıcıdan Profesyonel panel ekran görüntüsü istenir).
- "Muamma" / "İhbar" / "Gizli Arşiv – Dosya" serisi bırakıldı; eski dallardaki
  bu içerikleri referans alma, devam ettirme.
- **Niş: Osmanlı ve tarih, rakamlarla** — maaş, maliyet, hazine, saray hayatı ve sırları;
  tanınan isimler (Fatih, Kanuni, Pargalı, Hürrem…). Bilim/uzay/sağlık şimdilik üretilmez.
  Dayanak: `research/2026-12-25-kanal-analizi.md` (Osmanlı Short'ları ~2 kat izlendi).

## 1. Video türleri ve sıklık

| Tür | Format | Süre | Sıklık |
|---|---|---|---|
| Kısa (Shorts / Reels / TikTok) | Dikey 1080x1920, 30 fps | 25–45 sn | Günde 1 |
| Uzun (YouTube) | Yatay 1920x1080, 30 fps | 12–15 dk | Haftada 1 |

- Haftalık toplam: 7 short + 1 uzun video (12–15 dk).
- Uzun videolar en az 8 dk olmalı (video ortası reklam); hedef 12–15 dk (izlenme saati).
- Konu kümesi: her uzun video, aynı konudan 3–4 Short ile beslenir; uzun video en güçlü
  Short'a "ilgili video" olarak bağlanır.
- Short cevabı kendi içinde verir; "cevabı uzun videoda" diye yarım bırakılmaz.
- Uzun videodan ayrıca 3–4 kısa video kesilebilir; ama her kısa video kendi
  başına anlamlı bir hikâye ve kendi giriş kancası olmalı.

## 2. Görsel kalite

- Varsayılan stil: gerçekçi, sinematik canlandırma (karanlık zemin, mum/pencere ışığı,
  derinlik). Toon/low-poly 3D kullanılmaz (Aralık 2026'da en zayıf sonuçlar).
- İlk kare kapak işlevi görür: büyük rakam veya iddia, en fazla 5–6 kelime.
- Sinematik kamera hareketleri (dolly, orbit, crane), sis, ışık, derinlik.
- Kinetik tipografi: başlık girişleri, bilgi etiketleri (yıl, sayı, yer),
  sahne geçişlerinde whip/flash/zoom geçişleri.
- Renk düzenlemesi, vinyet, hafif film greni.
- Dikey videoda alt %20 ve sağ kenar platform arayüzü için boş bırakılır.

## 3. Dil, seslendirme ve altyazı

- Dil: Türkçe.
- Seslendirme: kullanıcının kendi ses klonu (ElevenLabs). Yedek: **Google Cloud
  Text-to-Speech**, **erkek, derin ses**.
  - Varsayılan: `tr-TR-Wavenet-E` (erkek). Daha doğal bir erkek sesi varsa
    (ör. Chirp3-HD), API'nin `voices.list` çıktısından kontrol edip onu kullan.
  - Konuşma hızı ~0.95, perde −2 (gizem/belgesel tonu).
  - API anahtarı ortam değişkeninden okunur: `GOOGLE_TTS_API_KEY`. Anahtarı asla
    koda veya depoya yazma.
- Altyazı: videoya gömülü (kelime kelime vurgulu, 2–4 kelimelik parçalar) ve
  ayrıca `.srt` dosyası olarak (YouTube'a yüklemek için).

## 4. Ses tasarımı (tamamen sentezlenir, telifli ses/müzik kullanılmaz)

- Arka plan atmosferi: konuya uygun drone/pad (ör. İstanbul için Hicaz makamı
  tınısı), rüzgâr/deniz dokusu.
- Geçişler: whoosh, riser.
- Vurgular: impact/boom (başlık girişleri), shimmer (bilgi etiketleri).
- Seslendirme konuşurken müzik otomatik kısılır (ducking).
- Final miks: −14 LUFS (YouTube/TikTok standardı).

## 5. İçerik kuralları (YouTube para kazanma uyumu)

YouTube "inauthentic content" politikası, şablonla seri üretilmiş ve videodan
videoya az farklılık gösteren içerikleri para kazanmaya kapatır. Bu yüzden:

- Her video **farklı** olmalı: farklı sahneler, kamera kurgusu, renk paleti,
  müzik teması ve anlatım yapısı. Aynı şablonu sadece metni değiştirerek kullanma.
- Her senaryo özgün bir hikâye anlatmalı (giriş kancası → gelişme → sürpriz
  bilgi → kapanış/soru).
- Bilgiler doğru olmalı; tarih, sayı ve isimler kaynaktan doğrulanır. Efsaneler
  "rivayete göre" diye belirtilir.
- Yanıltıcı clickbait, korkutucu/rahatsız edici içerik, telifli görsel, müzik
  veya marka kullanılmaz.
- YouTube'a yüklerken "değiştirilmiş veya sentetik içerik" beyanı gerekiyorsa
  işaretlenir; gerçekçi yapay zekâ canlandırması (tarihî kişi yüzü dahil) varsa her zaman.

## 6. Merak uyandırma kuralları

- İlk 2 saniyede güçlü kanca (soru, şaşırtıcı bilgi veya gizem).
- Her 5–8 saniyede yeni bir bilgi veya görsel değişim.
- Kapanışta izleyiciye soru sor ("Sence…? Yorumlara yaz.").
- Başlık ve açıklama Türkçe arama alışkanlıklarına göre yazılır; 3–5 hashtag.
- Başlık: soru + isim/rakam (ör. "Pargalı İbrahim Ayda Kaç Asgari Ücret Kazanıyordu?");
  başlığa `#shorts` yazılmaz.
- Kapanış sorusu iki seçenekli olur ("1 mi, 2 mi? Yoruma yaz."); ilk saatte gelen
  yorumlara cevap verilir.

## 7. Yayınlama: onaydan sonra otomatik

1. Sistem videoyu, kapak görselini, başlığı, açıklamayı, etiketleri ve `.srt`
   dosyasını `output/<tarih>-<konu>/` klasörüne üretir.
2. Kullanıcı videoyu izler ve onaylar. **Onay olmadan hiçbir şey yayınlanmaz.**
3. Onaydan sonra yüklenir:
   - YouTube: YouTube Data API v3 (OAuth; bilgiler `YOUTUBE_*` ortam değişkenlerinde).
   - Instagram: Instagram Graph API (profesyonel hesap gerekir).
   - TikTok: Content Posting API (TikTok geliştirici onayı gerekir).
   API erişimi olmayan platform için video dosyası elle yüklemeye hazır bırakılır.

## 8. Konu sırası

- Konular `topics.txt` dosyasından sırayla alınır; her konu üretimden önce
  `bilgi-dogrulayici` ile doğrulanır.

## 9. Araştırma ajanları (`.claude/agents/`)

- `gundem-arastirmaci`: Türkiye/dünya gündemi, trendler, 30 günlük takvim.
- `kanal-buyume-stratejisti`: algoritma, para kazanma şartları, SEO, paylaşım saatleri.
- `ai-video-tarayici`: dünyada ve Türkiye'de AI video kanalları, formatlar, boşluklar.
- `bilgi-dogrulayici`: her senaryo seslendirmeden önce bununla doğrulanır (zorunlu).
- `/arastirma [odak]` komutu ilk üçünü paralel çalıştırıp haftalık özet çıkarır.
- Raporlar `research/` klasörüne yazılır ve depoya commit edilir.

## 10. Üretim sistemi

- Komutlar ve dosya yapısı: README.md. Tam video:
  `python3 pipeline/build.py videos/<id>/script.json`
- Yeni video akışı: konu → senaryo (`videos/<id>/script.json`) → `bilgi-dogrulayici`
  → `--stills` ile kontrol kareleri (gözle incele) → tam render → kullanıcı onayı.
- **Çeşitlilik zorunlu:** Her yeni konu için `engine/render.html` içindeki `SCENES`
  nesnesine o konuya özel en az 2 yeni sahne ve kamera hareketi yaz; renk paleti
  (`grade`, `accent`), makam (`music.scale`) ve `seed` her videoda farklı olsun.
  Sadece metni değiştirip eski sahneleri tekrar kullanma.
- Seslendirme anahtarı yoksa video sessiz anlatımla üretilir; anahtar eklenince
  aynı komut seslendirmeyi ekleyip süreleri yeniden hesaplar.

## 11. Teknik notlar

- Gizli anahtarlar sadece ortam değişkenlerinde veya GitHub Secrets'ta tutulur.
- Üretilen video dosyaları (`output/`) depoya commit edilmez.
