param(
    [switch]$SkipEmbedding,
    [switch]$SkipStt
)

# AutoLearning 本地一键启动：
#   本地嵌入(8011) + 本地语音识别(8012) + 后端(8001) + 前端(3782)
$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$python = Join-Path $Root '.venv\Scripts\python.exe'

if (-not (Test-Path $python)) {
    Write-Host '未找到 .venv，请先按 README 第 4 节创建 Python 环境并安装依赖。'
    exit 1
}

$env:DEEPTUTOR_HOME = $Root
$env:HF_ENDPOINT = 'https://hf-mirror.com'
$env:PYTHONUTF8 = '1'
$env:DEEPTUTOR_API_BASE_URL = 'http://127.0.0.1:8001'

$ffmpegDir = 'C:\ffmpeg\bin'
if (Test-Path $ffmpegDir) { $env:PATH = "$ffmpegDir;$env:PATH" }
$miktexDir = Join-Path $env:LOCALAPPDATA 'Programs\MiKTeX\miktex\bin\x64'
if (Test-Path $miktexDir) { $env:PATH = "$miktexDir;$env:PATH" }

if (-not $SkipEmbedding) {
    Start-Process -FilePath $python `
        -ArgumentList @('scripts\local_embedding_server.py', '--port', '8011') `
        -WorkingDirectory $Root -WindowStyle Minimized
}

if (-not $SkipStt) {
    $sttArgs = @('scripts\local_stt_server.py', '--port', '8012')
    $sttModels = @(
        @{ dir = 'faster-whisper-small'; min = 400MB },
        @{ dir = 'faster-whisper-base'; min = 120MB }
    )
    foreach ($m in $sttModels) {
        $sttDir = Join-Path $Root "data\models\$($m.dir)"
        $sttBin = Join-Path $sttDir 'model.bin'
        if ((Test-Path $sttBin) -and ((Get-Item $sttBin).Length -ge $m.min)) {
            $sttArgs = @('scripts\local_stt_server.py', '--model', $sttDir, '--port', '8012')
            break
        }
    }
    Start-Process -FilePath $python -ArgumentList $sttArgs -WorkingDirectory $Root -WindowStyle Minimized
}

Start-Process -FilePath $python `
    -ArgumentList @('-m', 'deeptutor_cli.main', 'serve', '--host', '127.0.0.1', '--port', '8001') `
    -WorkingDirectory $Root -WindowStyle Minimized

Start-Process -FilePath 'cmd.exe' `
    -ArgumentList @('/c', 'npm --cache ..\.npm-cache run dev -- -p 3782 -H 127.0.0.1') `
    -WorkingDirectory (Join-Path $Root 'web') -WindowStyle Minimized

Start-Sleep -Seconds 3
Write-Host 'AutoLearning 已启动：'
Write-Host '  前端: http://127.0.0.1:3782'
Write-Host '  后端: http://127.0.0.1:8001'
Write-Host '  本地嵌入: http://127.0.0.1:8011（--SkipEmbedding 可跳过）'
Write-Host '  本地语音识别: http://127.0.0.1:8012（--SkipStt 可跳过）'
Write-Host '停止服务请运行 .\stop-local.ps1'
