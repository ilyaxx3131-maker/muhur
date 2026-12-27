# Story otomasyonu – video ve yapay zekâ araçları

Proje merkezinden PowerShell ile çalıştırılır. 

```powershell
.\ai\run.ps1 status
.\ai\run.ps1 ffmpeg -version
.\ai\run.ps1 esrgan -i input.png -o output.png -n realesrgan-x4plus
.\ai\run.ps1 rife -0 first.png -1 second.png -o middle.png
.\ai\run.ps1 ffmpeg -i video.mp4 -ar 16000 -ac 1 speech.wav
.\ai\run.ps1 whisper -f speech.wav -l tr -osrt -of altyazi
.\ai\run.ps1 stabilize input.mp4 stabilized.mp4
.\ai\run.ps1 lighting stabilized.mp4 graded.mp4
.\ai\run.ps1 remotion studio index.jsx
.\ai\run.ps1 comfy
.\ai\run.ps1 resolve
```

Remotion projesi 1080 × 1920, 30 fps, 12 saniyelik düzenlenebilir ClinicReel kompozisyonunu içerir. Kaynak videoyu ai/remotion/public içine koyun ve Studio'da file, title, subtitle alanlarını doldurun. ComfyUI yerel 127.0.0.1:8188 adresinde açılır. Kurulum varsayılan olarak Stable Diffusion 1.5 başlangıç modelini (4,27 GB) indirir. Başka iş akışları farklı model ağırlıkları gerektirebilir.

## Araç kaynakları

| Araç | Kaynak / sürüm |
|---|---|
| Whisper | https://github.com/openai/whisper (86098128c0b4f24f0e2aa2994de830614b474227) |
| Whisper.cpp | https://github.com/ggml-org/whisper.cpp/releases/tag/v1.7.6 |
| ComfyUI | https://github.com/Comfy-Org/ComfyUI (c4af008f71b4fc03ee2c9c168895dc0816355c55) |
| Real-ESRGAN | https://github.com/xinntao/Real-ESRGAN (a4abfb2979a7bbff3f69f58f58ae324608821e27) |
| Real-ESRGAN Windows | https://github.com/xinntao/Real-ESRGAN/releases/tag/v0.2.5.0 |
| RIFE | https://github.com/hzwer/ECCV2022-RIFE (5d8adbdd40e12c2c8f91930eff838aebe561c086) |
| RIFE Windows | https://github.com/nihui/rife-ncnn-vulkan/releases/tag/20221029 |
| Remotion | https://www.remotion.dev (4.0.550) |
| FFmpeg | https://ffmpeg.org |
| DaVinci Resolve | https://www.blackmagicdesign.com/products/davinciresolve |

Canva, Kling, Video Lighting, Video Stabilizer ve Video Understanding Codex eklentileri üzerinden kullanılabilir. Canva, Kling, Video Lighting, Video Stabilizer ve Video Understanding bağlantıları 18 Aralık 2026 tarihinde başarıyla doğrulandı. DaVinci Resolve çalıştırıcısı resmi uygulamanın yerel kurulumu mevcut olduğunda açılır.

Başka bilgisayarda: .\ai\setup.ps1 (GPU bağımlılıkları dahil); .\ai\setup.ps1 -SkipComfy (hızlı video araçları).

Stable Diffusion model kaynağı: https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5 . Kurulumda yalnızca ComfyUI modelini atlamak için -SkipModel kullanılır.

