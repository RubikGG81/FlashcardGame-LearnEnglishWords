# Script di attivazione alternativa per il virtual environment
# Esegui questo script con: .\activate_venv.ps1

$venvPath = Join-Path $PSScriptRoot ".venv\Scripts\Activate.ps1"

if (Test-Path $venvPath) {
    & $venvPath
    Write-Host "Virtual environment attivato!" -ForegroundColor Green
    Write-Host "Python path: $(Get-Command python).Source" -ForegroundColor Cyan
} else {
    Write-Host "Errore: Virtual environment non trovato!" -ForegroundColor Red
}


