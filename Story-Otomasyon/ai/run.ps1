$Tool = if ($args.Count) { $args[0] } else { 'status' }
$ToolArgs = @($args | Select-Object -Skip 1)
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$project = Split-Path $root
$ffmpeg = Get-ChildItem (Join-Path $project '.video-tools/imageio_ffmpeg/binaries') -Filter 'ffmpeg*.exe' | Select-Object -First 1 -ExpandProperty FullName
$esrgan = Join-Path $root 'esrgan/realesrgan-ncnn-vulkan.exe'
$rife = Join-Path $root 'rife/rife-ncnn-vulkan-20221029-windows/rife-ncnn-vulkan.exe'
$python = Join-Path $root '.venv/Scripts/python.exe'
$whisperCpp = Get-ChildItem (Join-Path $root 'whisper-cpp') -Filter 'whisper-cli.exe' -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty FullName
$remotion = Join-Path $root 'remotion/node_modules/.bin/remotion.cmd'
$resolve = Join-Path $env:ProgramFiles 'Blackmagic Design/DaVinci Resolve/Resolve.exe'
if ($Tool -eq 'status') {
    ([ordered]@{FFmpeg=$ffmpeg; 'Real-ESRGAN'=$esrgan; RIFE=$rife; 'Python environment'=$python; 'Whisper.cpp'=$whisperCpp; 'ComfyUI kaynak dosyası'=(Join-Path $root 'src/ComfyUI-HEAD/main.py'); 'SD 1.5 modeli'=(Join-Path $root 'src/ComfyUI-HEAD/models/checkpoints/v1-5-pruned-emaonly.safetensors'); Remotion=$remotion; 'DaVinci Resolve'=$resolve}).GetEnumerator() | ForEach-Object {
        [pscustomobject]@{Tool=$_.Key; Present=([bool]$_.Value -and (Test-Path -LiteralPath $_.Value)); Path=$_.Value}
    } | Format-Table -AutoSize
    if (Test-Path $python) {
        & $python -c "import importlib.util; print('Whisper:', bool(importlib.util.find_spec('whisper'))); print('PyTorch:', bool(importlib.util.find_spec('torch')))"
    }
    return
}
switch ($Tool) {
    ffmpeg { & $ffmpeg @ToolArgs }
    esrgan { & $esrgan -m (Join-Path $root 'esrgan/models') @ToolArgs }
    rife { & $rife -m (Join-Path (Split-Path $rife) 'rife-v4.6') @ToolArgs }
    whisper {
        if (!$whisperCpp -or !(Test-Path (Join-Path $root 'models/ggml-tiny.bin'))) { throw 'Whisper.cpp veya modeli kurulmamış.' }
        & $whisperCpp -m (Join-Path $root 'models/ggml-tiny.bin') @ToolArgs
    }
    whisper-python {
        if (!(Test-Path $python)) { throw 'Whisper Python ortamı kurulmamış.' }
        $env:PATH = (Split-Path $ffmpeg) + ';' + $env:PATH
        $ffmpegAlias = Join-Path (Split-Path $ffmpeg) 'ffmpeg.exe'
        if (!(Test-Path $ffmpegAlias)) { Copy-Item -LiteralPath $ffmpeg -Destination $ffmpegAlias }
        & $python -m whisper --model_dir (Join-Path $root 'models') @ToolArgs
    }
    comfy {
        if (!(Test-Path $python)) { throw 'ComfyUI için Python ortamı kurulmamış.' }
        & $python (Join-Path $root 'src/ComfyUI-HEAD/main.py') --listen 127.0.0.1 --lowvram @ToolArgs
    }
    remotion {
        Push-Location (Join-Path $root 'remotion')
        try { & $remotion @ToolArgs } finally { Pop-Location }
    }
    stabilize {
        if ($ToolArgs.Count -ne 2) { throw 'Kullanım: stabilize input.mp4 output.mp4' }
        & $ffmpeg -n -i $ToolArgs[0] -vf 'deshake=rx=16:ry=16:edge=mirror' -c:v libx264 -crf 18 -c:a copy $ToolArgs[1]
    }
    lighting {
        if ($ToolArgs.Count -ne 2) { throw 'Kullanım: lighting input.mp4 output.mp4' }
        & $ffmpeg -n -i $ToolArgs[0] -vf 'eq=brightness=0.025:contrast=1.04:saturation=0.96:gamma=1.04' -c:v libx264 -crf 18 -c:a copy $ToolArgs[1]
    }
    resolve {
        if (!(Test-Path $resolve)) { throw 'DaVinci Resolve kurulu değil. https://www.blackmagicdesign.com/products/davinciresolve' }
        & $resolve @ToolArgs
    }
    default { throw "Bilinmeyen araç: $Tool" }
}
if ($LASTEXITCODE -ne 0) { throw "$Tool exit code: $LASTEXITCODE" }








