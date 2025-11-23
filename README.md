# Rekenautomatisering Platform

Ultieme automatiseringswebsite voor rekenen op de basisschool.

## Setup Instructies

### Backend Setup

1. **Installeer dependencies:**
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

2. **Initialiseer database en seed test data:**
```bash
python seed_test_data.py
```

3. **Start de backend server:**
```bash
uvicorn app.main:app --reload --port 8000
```

De API is nu beschikbaar op: http://localhost:8000
API docs: http://localhost:8000/docs

### Frontend Setup

1. **Installeer dependencies:**
```bash
cd frontend
npm install
```

2. **Start de development server:**
```bash
npm run dev
```

De frontend is nu beschikbaar op: http://localhost:5173

## Test Data

Na het runnen van `seed_test_data.py` heb je:
- **School**: Test Basisschool
- **Teacher**: Juf Jansen (ID: 1)
- **Class**: Groep 4A (ID: 1)
- **Student**: Test Leerling (ID: 1)
- **Exercise Templates**: 5 basis templates (Splitsen tot 10, Optellen tot 10/20, Tafel van 2/5)

## API Endpoints

### Students
- `GET /api/students` - Lijst alle studenten
- `GET /api/students/{id}` - Haal specifieke student op
- `POST /api/students` - Maak nieuwe student

### Exercises
- `POST /api/exercises/session` - Genereer oefensessie
- `POST /api/exercises/{id}/answer` - Verstuur antwoord
- `GET /api/exercises/student/{id}/results` - Haal resultaten op

### Teacher Dashboard
- `GET /api/teacher/class/{id}/help-needed` - Leerlingen die hulp nodig hebben
- `GET /api/teacher/class/{id}/progress-status` - Voortgang status
- `GET /api/teacher/class/{id}/week-progress` - Week voortgang

### Rekenmuur
- `GET /api/rekenmuur/student/{id}` - Rekenmuur visualisatie

## Troubleshooting

### "Alles moet laden" probleem

1. **Controleer of backend draait:**
   - Open http://localhost:8000/docs
   - Als dit niet werkt, start de backend opnieuw

2. **Controleer of database is geïnitialiseerd:**
   ```bash
   cd backend
   python seed_test_data.py
   ```

3. **Controleer browser console:**
   - Open Developer Tools (F12)
   - Kijk naar Console tab voor errors
   - Kijk naar Network tab voor failed requests

4. **Controleer CORS:**
   - Backend moet draaien op poort 8000
   - Frontend moet draaien op poort 5173
   - CORS is geconfigureerd in `backend/app/main.py`

### Database errors

Als je database errors krijgt:
```bash
cd backend
# Verwijder oude database
rm data/rekenautomatisering.db
# Herinitialiseer
python seed_test_data.py
```

### API errors

Als API calls falen:
1. Controleer of backend draait: `curl http://localhost:8000/api/students`
2. Controleer logs in terminal waar backend draait
3. Check of alle services bestaan in `backend/app/services/`

## Development

### Backend Structure
```
backend/
├── app/
│   ├── main.py           # FastAPI app
│   ├── database.py       # Database configuratie
│   ├── models/           # SQLAlchemy modellen
│   ├── schemas/          # Pydantic schemas
│   ├── routers/          # API endpoints
│   └── services/         # Business logic
├── data/                 # SQLite database
└── requirements.txt     # Python dependencies
```

### Frontend Structure
```
frontend/
├── src/
│   ├── components/       # React componenten
│   ├── services/         # API clients
│   └── types/           # TypeScript types
└── package.json
```

## Features

✅ 2D Diagnostisch Systeem (snelheid + juistheid)
✅ Adaptief Curriculum (Rekenmuur model)
✅ Rekenmuur Visualisatie
✅ Getalbegrip Assessments
✅ Retention Protocol (Spaced Repetition)
✅ Motivatie Systeem (3 lagen)
✅ Ouder Dashboard
✅ ML Diagnostiek
✅ Rapport Generatie
✅ Integraties (LTI, Method Mappers)
✅ Speciale Behoeften Support
