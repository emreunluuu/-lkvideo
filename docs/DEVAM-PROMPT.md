Bu repo (emreunluuu/-lkvideo) Türkçe otomatik video üretim sistemi. Kurallar CLAUDE.md'de.
Çalışma dalı: claude/intelligent-lovelace-os6rw5 (önce `git fetch && git checkout claude/intelligent-lovelace-os6rw5 && git pull`).

Bu oturum benim Windows bilgisayarımda (Palit RTX 5060 Ti 16 GB) çalışıyor. Görevin:

1. Şunları oku: docs/YEREL-GPU-KURULUM.md, videos/piramitler-nasil-yapildi/TALIMATLAR.md (benim tüm
   tasarım ve revizyon isteklerim, kelimesi kelimesine — hepsi geçerli), SENARYO.md, script.json,
   research/2026-12-02-piramit-shorts-arastirma.md. Videoya baştan başlama; bu tasarımın üstüne devam et.
2. Kurulumu tamamla: `powershell -ExecutionPolicy Bypass -File local\kurulum.ps1 -ComfyUI -Modeller`
   - Önce `nvidia-smi` ile sürücüyü kontrol et; yoksa ya da eskiyse bana söyle (sürücüyü ben kurarım).
   - Hata veren adımı düzelt, betiği de düzelt ve commit et. İnmeyen modeli ComfyUI Templates'ten indirmemi söyle.
   - Model lisanslarını (ticari kullanım) model sayfasından kontrol et.
3. Blender testi: `blender -b -P local/blender/piramit.py -- --sahne giza --taslak --kare 100` → kareyi incele.
4. Piramit videosuna devam (videos/piramitler-nasil-yapildi/):
   - Blender sahnelerini GPU (Cycles/OptiX) ile güzelleştir: gerçekçi taş dokusu, kumul, pus, Nil, palmiyeler,
     kızak/halat ayrıntısı. Her sahneden kontrol karesi al, bana göster, sonra tam render (`--sahne hepsi`).
   - Referans yüz fotoğraflarımı bu oturuma ekliyorum; videos/piramitler-nasil-yapildi/ref/ içine kaydet.
   - ComfyUI ile işçi yakın planları (revizyon 3: taş döşeyen işçiler, eller/tutuşlar, halat kavrayışı) ve köy sahnesi (clips/koy.mp4): Mısırlı genç erkekler, uzun dalgalı siyah saç,
     küpe, altın-turkuaz yaka; firavun nemes + sürmeli göz. Benzer ama farklı yüzler; gerçek kişiye benzemesin.
   - `python pipeline/build.py videos/piramitler-nasil-yapildi/script.json --stills` → kareleri incele → tam render.
   - Seslendirme: ElevenLabs dosyalarını ben veririm (voice/1.mp3 … 7.mp3); yoksa sessiz devam et.
   - Eksik: img/tombs.jpg (işçi mezarları) → Wikimedia'dan lisanslı görsel bul, KAYNAKLAR.md'ye ekle.
5. Kurallar: bilgi-dogrulayici ile doğrulama, telifli görsel/marka yok, sentetik içerik beyanı, onaysız yayın yok,
   output/ ve clips/ commit edilmez. Her adımı kısa raporla; işi commit edip aynı dala push et.
