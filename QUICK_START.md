# Quick Start Guide

## Probleem: "Alles moet laden"

Als de frontend blijft laden, volg deze stappen:

### Stap 1: Start Backend

Open een **nieuwe terminal** en run:

```bash
cd D:\Github\Rekenautomatisering\backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python seed_test_data.py
uvicorn app.main:app --reload --port 8000
```

Je zou moeten zien: `Uvicorn running on http://127.0.0.1:8000`

### Stap 2: Test Backend

Open in browser: http://localhost:8000/docs

Klik op `GET /api/students` en klik "Try it out" → "Execute"

Als dit werkt, zie je de test student.

### Stap 3: Start Frontend

Open een **tweede terminal** en run:

```bash
cd D:\Github\Rekenautomatisering\frontend
npm install
npm run dev
```

Je zou moeten zien: `Local: http://localhost:5173/`

### Stap 4: Test Frontend

Open in browser: http://localhost:5173

Als het nog steeds laadt:
1. Open Developer Tools (F12)
2. Ga naar Console tab
3. Kijk naar errors (rood)
4. Ga naar Network tab
5. Refresh pagina
6. Kijk welke requests falen (rood)

## Veelvoorkomende Problemen

### "Network Error" of "CORS Error"
- Backend moet draaien op poort 8000
- Frontend moet draaien op poort 5173
- Beide moeten tegelijk draaien

### "404 Not Found"
- Backend draait niet
- Of verkeerde poort
- Check: http://localhost:8000/docs werkt

### "500 Internal Server Error"
- Database niet geïnitialiseerd
- Run: `python seed_test_data.py` in backend directory

### Database errors
```bash
cd backend
# Verwijder database
del data\rekenautomatisering.db
# Herinitialiseer
python seed_test_data.py
```

## Test Data

Na `seed_test_data.py` heb je:
- Student ID: **1** (Test Leerling)
- Class ID: **1** (Groep 4A)
- Teacher ID: **1** (Juf Jansen)

Gebruik deze IDs in de frontend!

