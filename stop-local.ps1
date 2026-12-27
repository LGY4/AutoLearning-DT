# 停止 AutoLearning 本地服务（仅结束监听 8011 / 8012 / 8001 / 3782 端口的进程）
$ports = @(8011, 8012, 8001, 3782)
foreach ($port in $ports) {
    $conns = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
    foreach ($conn in ($conns | Select-Object -ExpandProperty OwningProcess -Unique)) {
        if ($conn -and $conn -ne $PID) {
            try {
                Stop-Process -Id $conn -Force -ErrorAction Stop
                Write-Host "已停止端口 $port 的进程 (PID $conn)"
            } catch {
                Write-Host "无法停止端口 $port 的进程 (PID $conn): $($_.Exception.Message)"
            }
        }
    }
}
