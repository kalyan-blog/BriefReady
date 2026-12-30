# Restart only the local BriefReady API launched with this workspace's Python.
param([switch]$StopOnly)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$backend = Join-Path $root 'backend'
$python = (Resolve-Path (Join-Path $backend '.venv\Scripts\python.exe')).Path
$logDirectory = Join-Path $root '.local'
[void][IO.Directory]::CreateDirectory($logDirectory)
$listener = Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue
if ($listener) {
    $server = Get-CimInstance Win32_Process -Filter "ProcessId = $($listener.OwningProcess)"
    if ($server.CommandLine -ne ('"' + $python + '" -m uvicorn app.main:app --port 8000 --no-access-log')) {
        throw 'Port 8000 is used by another process. Stop it in its terminal before starting the API.'
    }
    Stop-Process -Id $server.ProcessId
    Wait-Process -Id $server.ProcessId -ErrorAction SilentlyContinue
}
if ($StopOnly) { return }
$process = Start-Process -FilePath $python -WorkingDirectory $backend -ArgumentList '-m','uvicorn','app.main:app','--port','8000','--no-access-log' -WindowStyle Hidden -RedirectStandardError (Join-Path $logDirectory 'dev-api.log') -PassThru
for ($attempt = 0; $attempt -lt 25; $attempt++) {
    Start-Sleep -Milliseconds 400
    if ($process.HasExited) { break }
    try {
        $health = Invoke-RestMethod http://127.0.0.1:8000/api/v1/health -TimeoutSec 3
        if ($health.status -eq 'ok') {
            Write-Output 'BriefReady API is running at http://localhost:8000'
            return
        }
    } catch { continue }
}
throw 'The API did not become ready. Check .local/dev-api.log and database availability.'
