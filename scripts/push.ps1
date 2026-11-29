# 一键推送（本机 github.com 的 DNS 被拦截，需要走本地 DoH 代理）
# 用法：powershell -ExecutionPolicy Bypass -File scripts\push.ps1 -Message "content: 新增 20 词"

param([string]$Message = "content: update")

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$proxyUrl = "http://127.0.0.1:8899"
$alive = $false
try { $alive = (Test-NetConnection 127.0.0.1 -Port 8899 -InformationLevel Quiet -WarningAction SilentlyContinue) } catch { $alive = $false }

if (-not $alive) {
  Write-Host "启动本地 DoH 代理 ..."
  Start-Process -WindowStyle Hidden -FilePath "python" `
    -ArgumentList "`"$root\scripts\ghproxy.py`"", "8899" -WorkingDirectory $root
  Start-Sleep -Seconds 2
}

git config http.proxy $proxyUrl
git add -A
git -c user.name="wangji330330-ops" `
    -c user.email="334927522+wangji330330-ops@users.noreply.github.com" `
    commit -m $Message
if ($LASTEXITCODE -ne 0) { Write-Host "没有需要提交的改动，直接推送。" }
git -c http.sslBackend=openssl push origin main
Write-Host "完成：https://wangji330330-ops.github.io/CETS/"