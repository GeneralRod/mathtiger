# PowerShell script om code naar GitHub te uploaden
# Gebruik: .\upload_to_github.ps1

Write-Host "=== GitHub Upload Script ===" -ForegroundColor Cyan
Write-Host ""

# Vraag GitHub username
$username = Read-Host "Voer je GitHub username in"

if ([string]::IsNullOrWhiteSpace($username)) {
    Write-Host "Error: Username is vereist!" -ForegroundColor Red
    exit 1
}

# Remote URL
$remoteUrl = "https://github.com/$username/mathtiger.git"

Write-Host ""
Write-Host "Remote URL: $remoteUrl" -ForegroundColor Yellow
Write-Host ""

# Bevestiging
$confirm = Read-Host "Is dit correct? (y/n)"
if ($confirm -ne "y" -and $confirm -ne "Y") {
    Write-Host "Geannuleerd." -ForegroundColor Yellow
    exit 0
}

Write-Host ""
Write-Host "Remote toevoegen..." -ForegroundColor Green
git remote add origin $remoteUrl

if ($LASTEXITCODE -ne 0) {
    Write-Host "Remote bestaat al, verwijderen en opnieuw toevoegen..." -ForegroundColor Yellow
    git remote remove origin
    git remote add origin $remoteUrl
}

Write-Host ""
Write-Host "Pushen naar GitHub..." -ForegroundColor Green
Write-Host "Let op: Je moet mogelijk authenticeren (username + Personal Access Token)" -ForegroundColor Yellow
Write-Host ""

git push -u origin main

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "✅ Succesvol geüpload naar GitHub!" -ForegroundColor Green
    Write-Host "Repository: https://github.com/$username/mathtiger" -ForegroundColor Cyan
} else {
    Write-Host ""
    Write-Host "❌ Push gefaald. Controleer:" -ForegroundColor Red
    Write-Host "  1. Is de repository 'mathtiger' aangemaakt op GitHub?" -ForegroundColor Yellow
    Write-Host "  2. Heb je de juiste authenticatie (Personal Access Token)?" -ForegroundColor Yellow
    Write-Host "  3. Zie GITHUB_UPLOAD.md voor gedetailleerde instructies" -ForegroundColor Yellow
}

