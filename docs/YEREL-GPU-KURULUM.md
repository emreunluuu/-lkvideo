# Yerel (GPU) üretim — kurulum ve devir notu

Bilgisayar: Windows, Palit RTX 5060 Ti 16 GB. Amaç: gerçekçi karakterli piramit Shorts'u (ve sonraki videolar).

## Neden yerel?
Buluttaki motor (engine/render.html) prosedürel WebGL: şekiller silindir/küre; gerçek yüz/el üretemez.
Yerelde GPU ile iki araç kullanılacak:
1. **Blender** (ücretsiz): sahne, kamera, taşlar, Nil, kızak, rampa — gerçek ışık (Cycles/Eevee), dokular, iskeletli insan modelleri.
2. **ComfyUI** (yerel yapay zekâ): gerçekçi Mısırlı yüzler/karakter görüntüleri ve kısa görüntüden-videoya klipler.
Mevcut pipeline (seslendirme bölme, altyazı, ses tasarımı, kinetik yazılar, −14 LUFS miks) aynen kullanılır;
sadece görüntü kaynağı Blender/ComfyUI çıktısı olur.

## Hızlı kurulum (otomatik)
Repo kökünde PowerShell:
```
powershell -ExecutionPolicy Bypass -File local\kurulum.ps1 -ComfyUI -Modeller
```
Git, Python 3.11, ffmpeg, 7-Zip, Blender (winget), pipeline bağımlılıkları, ComfyUI portable ve
Apache 2.0 lisanslı modeller (Wan 2.2 TI2V 5B, Qwen-Image fp8) kurulur. Model indirme adresleri bulut
oturumundan doğrulanamadı; biri inmezse ComfyUI > Templates menüsünden aynı modeli indir.
NVIDIA sürücüsü elle kurulur (betik sadece kontrol eder).

## Kurulacaklar (sırayla)
1. Claude masaüstü uygulaması (güncel sürüm) → bu repoyla yerel Claude Code oturumu.
2. Git, Python 3.11+, ffmpeg (PATH'te).
3. NVIDIA sürücüsü (güncel; RTX 50 serisi için en yeni Studio/Game Ready).
4. Blender 4.x LTS (blender.org).
5. ComfyUI (Windows portable, NVIDIA; RTX 50 serisini destekleyen güncel sürüm).
6. Modeller (16 GB VRAM'e uygun, fp8/quantize sürümler). Her modelin **lisansı ticari kullanım için kontrol edilecek**
   (YouTube para kazanma). Görüntüden-videoya için Apache 2.0 lisanslı modeller tercih edilecek.

## Kurallar (değişmez)
- Bilgiler `bilgi-dogrulayici` ile doğrulanır; telifli görsel/marka yok; gerçek görseller Wikimedia (lisanslı, kaynaklı).
- Gerçekçi yapay zekâ görüntüsü → YouTube'da "değiştirilmiş veya sentetik içerik" kutusu işaretlenir.
- Gerçek kişiye benzeyen yüz üretilmez; Atatürk/yaşayan kişi yok.
- Bu kanal Muamma/İhbar'dan bağımsız.

## Devam noktası
- Senaryo, doğrulama ve sahne listesi: `videos/piramitler-nasil-yapildi/` (script.json, SENARYO.md, img/KAYNAKLAR.md)
- Araştırmalar: `research/2026-12-02-*.md`
- Kullanıcının referans yüz fotoğrafları: Mısırlı genç erkek (uzun dalgalı siyah saç, küpe, altın-turkuaz yaka),
  firavun tarzı nemes başlık + sürmeli gözler. Her işçi benzer ama farklı olacak.
- Seslendirme: ElevenLabs, kullanıcı kaydeder (hız 1.05), tek dosya → sahnelere bölünür.

## Üretim akışı (piramit)
1. Blender sahneleri (çevre, taşlar, Nil, kızak, rampalar, kamera hareketleri):
   ```
   blender -b -P local/blender/piramit.py -- --sahne giza --taslak --kare 100   # kontrol karesi
   blender -b -P local/blender/piramit.py -- --sahne hepsi                      # tam (1080x1920, Cycles/OptiX)
   ```
   Kareler `videos/piramitler-nasil-yapildi/clips/<sahne>/kare_0001.png …` olarak çıkar.
   Elle düzenlemek için `--blend` ile .blend dosyasını da kaydet. Süreler `SURELER` içinde;
   seslendirme gelince `output/.../timeline.json` içindeki `dur` değerleriyle `--sure` ver.
2. ComfyUI: işçi yakın planları (Qwen-Image ile görüntü → Wan 2.2 ile 5 sn video). Köy sahnesi
   `clips/koy.mp4`. Yüzler kullanıcı referansına benzer ama gerçek kişi değil.
3. `script.json` her sahnede `clip` alanı taşır. Klip varsa 3D motor sahnesinin yerine geçer;
   yazılar, etiketler, bölünmüş ekran, altyazı ve geçişler aynen üstüne çizilir. Klip yoksa
   eski 3D sahne kullanılır (`NOT: klip yok` uyarısı). `clipSpeed` ile hız ayarlanır; kısa klip son karede bekler.
4. `python pipeline/build.py videos/piramitler-nasil-yapildi/script.json --stills` → kareleri incele → tam render.

## Durum (2026-12-03)
- Bulut oturumu bu bilgisayara bağlanamadı: "VİDEO İÇERİK" klasörü bulut oturumlarına sunulmuyor
  (Windows'ta Claude uygulamasını güncelle; klasör gizli bir dizinde olmasın). Kurulum yerelde yapılacak.
- Blender betiği bulutta (Blender 5.0, CPU) test edildi; klip hattı uçtan uca denendi (kızak sahnesi).
- Eksik: `img/tombs.jpg` (işçi mezarları görseli) repoda yok; Wikimedia'dan lisanslı biri eklenmeli.
