[CmdletBinding()]
param([switch]$SkipComfy, [switch]$SkipModel)
$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    function Fetch-File([string]$Url, [string]$Destination) {
        if (Test-Path -LiteralPath $Destination) { return }
        & curl.exe -fL -C - --retry 4 --retry-all-errors --speed-time 30 --speed-limit 10000 $Url -o "$Destination.partial"
        if ($LASTEXITCODE -ne 0) { throw "İndirme başarısız: $Url" }
        Move-Item -LiteralPath "$Destination.partial" -Destination $Destination
    }
    function Extract-Zip([string]$Url,[string]$Archive,[string]$Destination,[string]$Marker) {
        if (!(Test-Path -LiteralPath $Marker)) {
            Fetch-File $Url $Archive
            python -m zipfile -e $Archive $Destination
            if ($LASTEXITCODE -ne 0 -or !(Test-Path -LiteralPath $Marker)) { throw "Arşiv açılamadı: $Archive" }
        }
    }
    Extract-Zip 'https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesrgan-ncnn-vulkan-20220424-windows.zip' 'esrgan.zip' 'esrgan' 'esrgan/realesrgan-ncnn-vulkan.exe'
    Extract-Zip 'https://github.com/nihui/rife-ncnn-vulkan/releases/download/20221029/rife-ncnn-vulkan-20221029-windows.zip' 'rife2.zip' 'rife' 'rife/rife-ncnn-vulkan-20221029-windows/rife-ncnn-vulkan.exe'
    Extract-Zip 'https://github.com/ggml-org/whisper.cpp/releases/download/v1.7.6/whisper-bin-x64.zip' 'whisper-cpp.zip' 'whisper-cpp' 'whisper-cpp/Release/whisper-cli.exe'
    New-Item -ItemType Directory -Force models | Out-Null
    Fetch-File 'https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-tiny.bin' 'models/ggml-tiny.bin'
    if ((Get-FileHash models/ggml-tiny.bin).Hash -ne 'BE07E048E1E599AD46341C8D2A135645097A538221678B7ACDD1B1919C6E1B21') { throw 'Whisper.cpp model checksum mismatch' }
    $ffmpegFolder = '../.video-tools/imageio_ffmpeg/binaries'
    if (!(Get-ChildItem $ffmpegFolder -Filter 'ffmpeg*.exe' -ErrorAction SilentlyContinue)) {
        python -m pip install --target ../.video-tools imageio-ffmpeg
        if ($LASTEXITCODE -ne 0) { throw 'FFmpeg kurulamadı.' }
    }
    npm.cmd ci --prefix remotion --no-audit --no-fund
    if ($LASTEXITCODE -ne 0) { throw 'Remotion kurulamadı.' }
    if (!$SkipComfy) {
        $uv = Get-ChildItem fast -Filter uv.exe -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty FullName
        if (!$uv) {
            python -m pip install --target tools uv
            $uv = Get-ChildItem tools -Filter uv.exe -Recurse | Select-Object -First 1 -ExpandProperty FullName
        }
        if (!$uv) { throw 'uv kurulamadı.' }
        if (!(Test-Path 'src/ComfyUI-HEAD/main.py')) {
            Extract-Zip 'https://codeload.github.com/Comfy-Org/ComfyUI/zip/c4af008f71b4fc03ee2c9c168895dc0816355c55' 'comfy-pinned.zip' 'src' 'src/ComfyUI-c4af008f71b4fc03ee2c9c168895dc0816355c55/main.py'
            Rename-Item -LiteralPath 'src/ComfyUI-c4af008f71b4fc03ee2c9c168895dc0816355c55' -NewName 'ComfyUI-HEAD'
        }
        if (!(Test-Path 'src/whisper-HEAD/pyproject.toml')) {
            Extract-Zip 'https://codeload.github.com/openai/whisper/zip/86098128c0b4f24f0e2aa2994de830614b474227' 'whisper-pinned.zip' 'src' 'src/whisper-86098128c0b4f24f0e2aa2994de830614b474227/pyproject.toml'
            Rename-Item -LiteralPath 'src/whisper-86098128c0b4f24f0e2aa2994de830614b474227' -NewName 'whisper-HEAD'
        }
        Fetch-File 'https://openaipublic.azureedge.net/main/whisper/models/65147644a518d12f04e32d6f3b26facc3f8dd46e5390956a9424a650c0ce22b9/tiny.pt' 'models/tiny.pt'
        if (!(Test-Path '.venv/Scripts/python.exe')) {
            & $uv venv --python 3.12 .venv
            if ($LASTEXITCODE -ne 0) { throw 'Python 3.12 ortamı kurulamadı.' }
        }
        $env:UV_HTTP_TIMEOUT = '120'
        & $uv pip install --python .venv/Scripts/python.exe --torch-backend cu128 -r src/ComfyUI-HEAD/requirements.txt ./src/whisper-HEAD
        if ($LASTEXITCODE -ne 0) { throw 'ComfyUI/Whisper Python bağımlılıkları kurulamadı.' }
        if (!$SkipModel) {
            $checkpoint = 'src/ComfyUI-HEAD/models/checkpoints/v1-5-pruned-emaonly.safetensors'
            Fetch-File 'https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5/resolve/main/v1-5-pruned-emaonly.safetensors' $checkpoint
            if ((Get-FileHash $checkpoint).Hash -ne '6ce0161689b3853acaa03779ec93eafe75a02f4ced659bee03f50797806fa2fa') { throw 'Stable Diffusion model checksum mismatch' }
        }
    }
    & ./run.ps1 status
} finally {
    Pop-Location
}

