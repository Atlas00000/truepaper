Param(
  [switch]$Build
)

$composeCmd = "docker compose"
if ($Build) { $composeCmd += " build --no-cache"; iex $composeCmd }

docker compose up -d
Write-Host "Waiting for services..." -ForegroundColor Cyan
Start-Sleep -Seconds 3

docker compose ps
Write-Host "Logs (Ctrl+C to stop tailing):" -ForegroundColor Green

docker compose logs -f --tail=100
