# GitHub Upload Instructies

## ✅ Stap 1: Code is al gecommit
Alle code is al toegevoegd en gecommit in de lokale git repository.

## 📋 Stap 2: GitHub Repository Aanmaken

1. Ga naar https://github.com
2. Klik op "New repository" (of ga naar https://github.com/new)
3. Repository naam: `mathtiger`
4. Beschrijving: "Ultieme automatiseringswebsite voor rekenen op de basisschool"
5. Kies **Public** of **Private**
6. **NIET** "Initialize with README" aanvinken (we hebben al code)
7. Klik "Create repository"

## 🚀 Stap 3: Remote Toevoegen en Pushen

Vervang `YOUR_USERNAME` met jouw GitHub username in de volgende commando's:

```bash
cd D:\Github\Rekenautomatisering

# Voeg de remote toe (vervang YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/mathtiger.git

# Push naar GitHub
git push -u origin main
```

## 🔐 Als je authenticatie nodig hebt:

Als GitHub vraagt om authenticatie, gebruik dan:
- **Personal Access Token** (aanbevolen) of
- **GitHub CLI** (`gh auth login`)

### Personal Access Token aanmaken:
1. Ga naar: https://github.com/settings/tokens
2. Klik "Generate new token" → "Generate new token (classic)"
3. Geef het een naam (bijv. "mathtiger-upload")
4. Selecteer scope: `repo` (volledige controle over repositories)
5. Klik "Generate token"
6. Kopieer de token (je ziet hem maar 1x!)
7. Gebruik de token als wachtwoord bij `git push`

## ✅ Na het pushen:

Je code staat nu op: `https://github.com/YOUR_USERNAME/mathtiger`

## 📝 Alternatief: Via GitHub CLI

Als je GitHub CLI hebt geïnstalleerd:

```bash
cd D:\Github\Rekenautomatisering
gh repo create mathtiger --public --source=. --remote=origin --push
```

