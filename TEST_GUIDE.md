# Test Guide - Rekenautomatisering Platform

## ✅ Transfer Controle

Alle bestanden zijn succesvol overgezet naar `D:\Github\Rekenautomatisering\`

### Backend Bestanden
- ✅ `app/models/` - student.py, exercise.py, learning_path.py, intervention.py
- ✅ `app/routers/` - students.py, exercises.py, teacher_dashboard.py
- ✅ `app/schemas/` - student.py, exercise.py, learning_path.py, intervention.py
- ✅ `app/services/` - diagnostic_engine.py, exercise_generator.py
- ✅ `app/database.py` - Database configuratie
- ✅ `app/main.py` - FastAPI app (zonder legacy imports)
- ✅ `migrate_seed_exercises.py` - Database seeding script
- ✅ `requirements.txt` - Python dependencies

### Frontend Bestanden
- ✅ `src/components/StudentExercise/` - Student oefeninterface
- ✅ `src/components/TeacherDashboard/` - Leerkracht dashboard
- ✅ `src/services/api.ts` - API client (alleen math automation)
- ✅ `src/types/index.ts` - TypeScript types (alleen math automation)
- ✅ `src/App.tsx` - Main app component
- ✅ Configuratiebestanden (package.json, vite.config.ts, etc.)

---

## 🚀 Hoe de Code Testen

### Stap 1: Backend Setup

1. **Navigeer naar backend directory:**
   ```bash
   cd D:\Github\Rekenautomatisering\backend
   ```

2. **Maak virtual environment aan:**
   ```bash
   python -m venv venv
   ```

3. **Activeer virtual environment:**
   - **Windows PowerShell:**
     ```bash
     .\venv\Scripts\Activate.ps1
     ```
   - **Windows CMD:**
     ```bash
     venv\Scripts\activate.bat
     ```
   - **Linux/Mac:**
     ```bash
     source venv/bin/activate
     ```

4. **Installeer dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Seed de database met oefentemplates:**
   ```bash
   python migrate_seed_exercises.py
   ```
   Je zou moeten zien: `Successfully seeded X exercise templates`

6. **Start de backend server:**
   ```bash
   uvicorn app.main:app --reload
   ```
   De server draait nu op: `http://localhost:8000`

7. **Test de API (optioneel):**
   - Open browser: `http://localhost:8000`
   - Je zou moeten zien: `{"message": "Rekenautomatisering Platform API"}`
   - Open API docs: `http://localhost:8000/docs`

### Stap 2: Frontend Setup

1. **Open een NIEUWE terminal** (laat backend draaien)

2. **Navigeer naar frontend directory:**
   ```bash
   cd D:\Github\Rekenautomatisering\frontend
   ```

3. **Installeer dependencies:**
   ```bash
   npm install
   ```

4. **Start de development server:**
   ```bash
   npm run dev
   ```
   De frontend draait nu op: `http://localhost:5173`

### Stap 3: Test de Applicatie

#### Test 1: API Endpoints (via Browser of Postman)

1. **Test root endpoint:**
   - URL: `http://localhost:8000/`
   - Verwacht: `{"message": "Rekenautomatisering Platform API"}`

2. **Test API docs:**
   - URL: `http://localhost:8000/docs`
   - Je ziet alle beschikbare endpoints

3. **Maak een student aan:**
   ```bash
   # Via curl (of gebruik Postman/Thunder Client)
   curl -X POST "http://localhost:8000/api/students" \
     -H "Content-Type: application/json" \
     -d '{
       "naam": "Test Leerling",
       "groep": 4,
       "actief": true
     }'
   ```

4. **Haal alle studenten op:**
   - URL: `http://localhost:8000/api/students`
   - Verwacht: JSON array met studenten

#### Test 2: Frontend Interface

1. **Open de applicatie:**
   - URL: `http://localhost:5173`

2. **Test Student Exercise:**
   - Klik op "Oefenen" in de navigatie
   - **LET OP:** Je hebt eerst een student nodig met ID 1
   - Als er geen student is, maak er een via de API of pas `studentId={1}` aan in App.tsx

3. **Test Teacher Dashboard:**
   - Klik op "Leerkracht Dashboard"
   - **LET OP:** Je hebt eerst een class nodig met ID 1
   - Als er geen class is, maak er een via de API of pas `classId={1}` aan

### Stap 4: Test Data Aanmaken

Voor een volledige test heb je test data nodig. Maak een test script:

**Maak bestand: `backend/test_setup.py`**
```python
from app.database import SessionLocal, init_db
from app.models.student import Student, Class, School, Teacher
from app.models.learning_path import LearningPath
from app.models.exercise import ExerciseTemplate

def setup_test_data():
    init_db()
    db = SessionLocal()
    
    try:
        # Maak school
        school = School(naam="Test School", actief=True)
        db.add(school)
        db.commit()
        db.refresh(school)
        
        # Maak leerkracht
        teacher = Teacher(naam="Test Leerkracht", school_id=school.id, actief=True)
        db.add(teacher)
        db.commit()
        db.refresh(teacher)
        
        # Maak klas
        klas = Class(naam="Groep 4A", groep=4, school_id=school.id, leerkracht_id=teacher.id, actief=True)
        db.add(klas)
        db.commit()
        db.refresh(klas)
        
        # Maak student
        student = Student(
            naam="Test Leerling",
            groep=4,
            klas_id=klas.id,
            actief=True
        )
        db.add(student)
        db.commit()
        db.refresh(student)
        
        print(f"✅ Test data aangemaakt:")
        print(f"   School ID: {school.id}")
        print(f"   Teacher ID: {teacher.id}")
        print(f"   Class ID: {klas.id}")
        print(f"   Student ID: {student.id}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    setup_test_data()
```

**Run het script:**
```bash
cd D:\Github\Rekenautomatisering\backend
python test_setup.py
```

### Stap 5: Volledige Test Flow

1. **Backend draait** op `http://localhost:8000`
2. **Frontend draait** op `http://localhost:5173`
3. **Test data is aangemaakt** (via test_setup.py)
4. **Open frontend** in browser
5. **Test oefeningen:**
   - Ga naar "Oefenen"
   - Systeem genereert automatisch oefeningen
   - Beantwoord oefeningen
   - Zie feedback en voortgang
6. **Test dashboard:**
   - Ga naar "Leerkracht Dashboard"
   - Zie "Wie Heeft Hulp Nodig?"
   - Zie "Wie Zit Op Schema?"
   - Zie "Voortgang Deze Week"

---

## 🔍 Troubleshooting

### Backend start niet
- **Check:** Is Python 3.8+ geïnstalleerd?
- **Check:** Zijn alle dependencies geïnstalleerd? (`pip list`)
- **Check:** Is de virtual environment geactiveerd?

### Frontend start niet
- **Check:** Is Node.js 18+ geïnstalleerd? (`node --version`)
- **Check:** Zijn alle dependencies geïnstalleerd? (`npm list`)
- **Check:** Is er een `node_modules` folder?

### API geeft errors
- **Check:** Draait de backend? (`http://localhost:8000`)
- **Check:** Is de database geseed? (`python migrate_seed_exercises.py`)
- **Check:** Zijn er test data? (`python test_setup.py`)

### Frontend kan backend niet bereiken
- **Check:** CORS is geconfigureerd voor `http://localhost:5173`
- **Check:** Backend draait op poort 8000
- **Check:** Geen firewall blokkeert de connectie

### Database errors
- **Check:** Bestaat de `data/` folder in backend?
- **Check:** Is de database file aanwezig? (`data/rekenautomatisering.db`)
- **Check:** Run `python migrate_seed_exercises.py` opnieuw

---

## 📊 API Endpoints Overzicht

### Students
- `GET /api/students` - Alle studenten
- `GET /api/students/{id}` - Specifieke student
- `POST /api/students` - Nieuwe student
- `PUT /api/students/{id}` - Update student
- `DELETE /api/students/{id}` - Verwijder student

### Exercises
- `POST /api/exercises/session` - Genereer oefensessie
- `POST /api/exercises/{id}/answer` - Beantwoord oefening
- `GET /api/exercises/{id}` - Haal oefening op
- `GET /api/exercises/student/{id}/results` - Alle resultaten

### Teacher Dashboard
- `GET /api/teacher/class/{id}/help-needed` - Wie heeft hulp nodig?
- `GET /api/teacher/class/{id}/progress-status` - Wie zit op schema?
- `GET /api/teacher/class/{id}/week-progress` - Voortgang deze week
- `GET /api/teacher/class/{id}/long-term-trends` - Langetermijntrends
- `GET /api/teacher/student/{id}/interventions` - Interventie suggesties
- `GET /api/teacher/class/{id}/differentiation-groups` - Differentiatie groepen

---

## ✅ Checklist voor Eerste Test

- [ ] Backend dependencies geïnstalleerd
- [ ] Database geseed met oefentemplates
- [ ] Backend server draait (poort 8000)
- [ ] Frontend dependencies geïnstalleerd
- [ ] Frontend server draait (poort 5173)
- [ ] Test data aangemaakt (school, teacher, class, student)
- [ ] API endpoints testbaar via `/docs`
- [ ] Frontend laadt zonder errors
- [ ] Oefeningen kunnen worden gegenereerd
- [ ] Dashboard toont data

---

**Succes met testen! 🚀**

