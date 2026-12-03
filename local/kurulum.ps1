# Yerel GPU üretim kurulumu (Windows 10/11, NVIDIA RTX). Ayrıntı: docs/YEREL-GPU-KURULUM.md
# Çalıştırma (repo kökünde, PowerShell):
#   powershell -ExecutionPolicy Bypass -File local\kurulum.ps1            # araçlar + pipeline
#   powershell -ExecutionPolicy Bypass -File local\kurulum.ps1 -ComfyUI   # + ComfyUI portable
#   powershell -ExecutionPolicy Bypass -File local\kurulum.ps1 -ComfyUI -Modeller  # + Wan 2.2 / Qwen-Image modelleri (~35 GB)
param([switch]$ComfyUI, [switch]$Modeller, [string]$Hedef = "$env:USERPROFILE\AI")
$ErrorActionPreference = "Stop"
$Repo = Split-Path -Parent $PSScriptRoot

function Adim($m) { Write-Host "`n== $m" -ForegroundColor Cyan }
function Kur($id) {
  $var = winget list --id $id -e 2>$null | Select-String $id
  if ($var) { Write-Host "  zaten kurulu: $id" }
  else { winget install --id $id -e --accept-source-agreements --accept-package-agreements --silent }
}

Adim "1) NVIDIA sürücüsü"
try { nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader }
catch { Write-Warning "nvidia-smi yok: NVIDIA sürücüsünü kur (RTX 50 için en yeni Studio sürücü), sonra tekrar çalıştır." }

Adim "2) Git, Python 3.11, ffmpeg, 7-Zip, Blender"
Kur "Git.Git"; Kur "Python.Python.3.11"; Kur "Gyan.FFmpeg"; Kur "7zip.7zip"; Kur "BlenderFoundation.Blender"
$env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")

Adim "3) Blender PATH"
$bl = Get-ChildItem "C:\Program Files\Blender Foundation" -Recurse -Filter blender.exe -ErrorAction SilentlyContinue | Sort-Object FullName -Descending | Select-Object -First 1
if ($bl) {
  $d = $bl.DirectoryName
  if (([Environment]::GetEnvironmentVariable("Path", "User")) -notlike "*$d*") {
    [Environment]::SetEnvironmentVariable("Path", [Environment]::GetEnvironmentVariable("Path", "User") + ";$d", "User"); $env:Path += ";$d" }
  & $bl.FullName --version | Select-Object -First 1
} else { Write-Warning "blender.exe bulunamadı" }

Adim "4) Pipeline bağımlılıkları (numpy, scipy, playwright + Chromium)"
py -3.11 -m pip install -r "$Repo\requirements.txt"
py -3.11 -m playwright install chromium

if ($ComfyUI) {
  Adim "5) ComfyUI portable (NVIDIA)"
  New-Item -ItemType Directory -Force $Hedef | Out-Null
  $cdir = Join-Path $Hedef "ComfyUI_windows_portable"
  if (-not (Test-Path $cdir)) {
    $rel = Invoke-RestMethod "https://api.github.com/repos/comfyanonymous/ComfyUI/releases/latest"
    $as = $rel.assets | Where-Object { $_.name -eq "ComfyUI_windows_portable_nvidia.7z" } | Select-Object -First 1
    if (-not $as) { throw "ComfyUI portable paketi bulunamadı; github.com/comfyanonymous/ComfyUI/releases adresinden elle indir." }
    $zip = Join-Path $Hedef $as.name
    Invoke-WebRequest $as.browser_download_url -OutFile $zip
    & "C:\Program Files\7-Zip\7z.exe" x $zip "-o$Hedef" -y | Out-Null
    Remove-Item $zip
  }
  Write-Host "  ComfyUI: $cdir  (başlat: run_nvidia_gpu.bat, adres http://127.0.0.1:8188)"

  if ($Modeller) {
    Adim "6) Modeller (lisans: Apache 2.0 — ticari kullanım uygun; indirmeden önce model sayfasında yeniden kontrol et)"
    $m = Join-Path $cdir "ComfyUI\models"
    $liste = @(
      # Wan 2.2 TI2V 5B: metinden/görüntüden videoya, 16 GB VRAM'e sığar
      @("Comfy-Org/Wan_2.2_ComfyUI_Repackaged", "split_files/diffusion_models/wan2.2_ti2v_5B_fp16.safetensors", "diffusion_models"),
      @("Comfy-Org/Wan_2.2_ComfyUI_Repackaged", "split_files/vae/wan2.2_vae.safetensors", "vae"),
      @("Comfy-Org/Wan_2.1_ComfyUI_repackaged", "split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors", "text_encoders"),
      # Qwen-Image: gerçekçi karakter/yakın plan görüntüleri (fp8; ComfyUI gerekirse RAM'e taşır)
      @("Comfy-Org/Qwen-Image_ComfyUI", "split_files/diffusion_models/qwen_image_fp8_e4m3fn.safetensors", "diffusion_models"),
      @("Comfy-Org/Qwen-Image_ComfyUI", "split_files/text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors", "text_encoders"),
      @("Comfy-Org/Qwen-Image_ComfyUI", "split_files/vae/qwen_image_vae.safetensors", "vae")
    )
    foreach ($x in $liste) {
      $dst = Join-Path (Join-Path $m $x[2]) (Split-Path $x[1] -Leaf)
      if (Test-Path $dst) { Write-Host "  var: $(Split-Path $dst -Leaf)"; continue }
      New-Item -ItemType Directory -Force (Split-Path $dst) | Out-Null
      $url = "https://huggingface.co/$($x[0])/resolve/main/$($x[1])"
      Write-Host "  indiriliyor: $url"
      try { curl.exe -L --fail -o $dst $url } catch { Write-Warning "indirilemedi: $url (ComfyUI > Templates menüsünden indirilebilir)" }
    }
  }
}

Adim "Kontrol"
foreach ($c in "git", "ffmpeg", "blender") { if (Get-Command $c -ErrorAction SilentlyContinue) { Write-Host "  OK  $c" } else { Write-Warning "  YOK $c (yeni bir PowerShell aç)" } }
Write-Host "`nTest: blender -b -P local\blender\piramit.py -- --sahne giza --taslak --kare 100"
