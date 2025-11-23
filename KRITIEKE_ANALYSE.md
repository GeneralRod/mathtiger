# Kritieke Analyse: Huidige Implementatie vs. Visie

## ✅ Wat WEL voldoet aan de visie:

### 1. Core Fundament
- ✅ **2D Diagnostiek (Snelheid + Juistheid)**: Volledig geïmplementeerd in `diagnostic_engine.py`
- ✅ **6 Toestanden (Groen, Geel, Blauw, Oranje, Paars, Rood)**: Correct geïmplementeerd
- ✅ **Persoonlijke Doeltijden**: Geïmplementeerd met aanpassingen voor special needs
- ✅ **Rekenmuur Visualisatie**: Basis structuur aanwezig

### 2. Teacher Dashboard
- ✅ **View 1: Wie Heeft Hulp Nodig?**: Volledig werkend
- ✅ **View 2: Wie Zit Op Schema?**: Volledig werkend
- ✅ **View 3: Voortgang Deze Week**: Volledig werkend
- ⚠️ **View 4: Langetermijntrend**: **ONTBREEKT** (alleen week view)

### 3. Motivatie Systeem
- ✅ **Basis structuur**: Drie lagen aanwezig
- ✅ **Rekenmuur progressie**: Geïmplementeerd
- ✅ **Diploma systeem**: Basis aanwezig

### 4. Special Needs
- ✅ **Flags voor dyscalculie, werkgeheugen, motorisch, taal**: Aanwezig
- ✅ **Aanpassingen in exercise generator**: Basis aanwezig

### 5. Retention Protocol
- ✅ **Spaced repetition**: Geïmplementeerd in `retention_service.py`

---

## ❌ Wat NIET voldoet (KRITIEK):

### 1. **VOORKENIS-VERIFICATIE WORDT NIET ACTIEF GEBRUIKT** 🔴
**Probleem**: `check_prerequisites()` bestaat maar wordt NIET aangeroepen in `exercise_generator.py`

**Impact**: Kinderen kunnen doorgaan naar moeilijkere stof zonder basis te beheersen

**Oplossing**: 
- Blokkeer vooruitgang in `_select_next_exercise_type()` als prerequisites niet geautomatiseerd zijn
- Toon duidelijke melding: "Je moet eerst tafels van 5 beheersen voordat je tafels van 6 kunt doen"

### 2. **GROEPSDIFFERENTIATIE-GENERATOR ONTBREEKT** 🔴
**Probleem**: Geen automatische groepsindeling op basis van diagnostische statussen

**Impact**: Leerkracht moet handmatig alle leerlingen indelen → tijdrovend

**Oplossing**:
- Implementeer `generate_differentiation_groups()` in `teacher_dashboard.py`
- Groepeer automatisch op basis van:
  - Diagnostische status (Groen/Geel/Blauw/Oranje/Paars/Rood)
  - Huidige oefening type
  - Voortgang percentage

### 3. **ADAPTIEVE SESSIE-LENGTE ONTBREEKT** 🔴
**Probleem**: Geen dynamische aanbevelingen voor sessie-lengte en frequentie

**Impact**: Alle leerlingen krijgen dezelfde sessie-lengte, ongeacht hun profiel

**Oplossing**:
- Implementeer `calculate_optimal_session()` in `exercise_generator.py`
- Advies op basis van:
  - Werkgeheugen issues → 3-5 minuten, 5-6x per week
  - Gemiddeld → 10 minuten, 3-4x per week
  - Sterk → 10 minuten, 2x per week

### 4. **LANGETERMIJNTREND VIEW ONTBREEKT** 🔴
**Probleem**: Alleen week view, geen jaaroverzicht met "rekenstapel"

**Impact**: Leerkracht ziet geen holistisch beeld van voortgang over het jaar

**Oplossing**:
- Implementeer `get_long_term_trends()` endpoint
- Visualiseer per fase (Fase 1a, 1b, 2, 3) met voortgang per maand
- Toon: "Splitsen tot 10: Oktober 40% → December 75% → Juni 92%"

### 5. **GETALBEGRIP NIET VOLLEDIG GEÏNTEGREERD** 🟡
**Probleem**: Getalbegrip assessments bestaan maar worden niet automatisch in oefensessies geïntegreerd

**Impact**: Getalbegrip wordt apart gemeten, niet parallel aan automatisering

**Oplossing**:
- Integreer getalbegrip vragen automatisch tussen automatisering oefeningen
- Bijvoorbeeld: Na 5 automatisering oefeningen → 1 getalbegrip vraag (blokjes, aantal-lijn)

### 6. **FOUT-ANALYSE IS BASIS** 🟡
**Probleem**: `analyze_error_pattern()` bestaat maar is niet volledig geïmplementeerd

**Impact**: Fouten worden niet diep genoeg geanalyseerd (werkgeheugen, strategie, careless, retention)

**Oplossing**:
- Uitbreiden met:
  - Transitie-fouten detectie (werkgeheugen)
  - Strategie-herkenning (gebruikt kind efficiënte strategie?)
  - Careless error detectie (typos, aandacht-lapse)
  - Retention loss detectie (had het goed, nu niet meer)

### 7. **ML DIAGNOSTIEK IS PLACEHOLDER** 🟡
**Probleem**: `ml_diagnostics.py` gebruikt alleen rule-based logica, geen echte ML

**Impact**: Geen echte patroonherkenning op basis van training data

**Oplossing**:
- Implementeer echte ML model (scikit-learn of TensorFlow)
- Train op historische data (als beschikbaar)
- Of gebruik pre-trained model voor dyscalculie detectie

### 8. **REKENMETHODE-KOPPELING IS BASIS** 🟡
**Probleem**: Structuur bestaat maar automatische doelen mapping werkt niet

**Impact**: Leerkracht moet handmatig doelen instellen

**Oplossing**:
- Implementeer `method_mappers.py` met volledige mapping voor:
  - Pluspunt groep 4 → Automatiseringsdoelen
  - Wereld in Getallen groep 5 → Automatiseringsdoelen
  - etc.

### 9. **LTI INTEGRATIE IS PLACEHOLDER** 🟡
**Probleem**: `lti.py` heeft alleen structuur, geen werkende implementatie

**Impact**: Geen integratie met Moodle/Canvas/Smartschool

**Oplossing**:
- Implementeer volledige LTI 1.3 flow:
  - Launch request handling
  - JWT token validatie
  - Grade passback
  - Deep linking

### 10. **OUDER DASHBOARD IS BASIS** 🟡
**Probleem**: Basis structuur maar niet volledig uitgewerkt

**Impact**: Ouders krijgen niet alle informatie en tips

**Oplossing**:
- Uitbreiden met:
  - Concrete tips voor thuis oefenen
  - Communicatie met leerkracht
  - Automatische notificaties bij milestones

---

## 🎯 Prioriteit Volgorde:

### Fase 1: KRITIEK (Nu implementeren)
1. ✅ Voorkennis-verificatie actief maken
2. ✅ Groepsdifferentiatie-generator
3. ✅ Adaptieve sessie-lengte
4. ✅ Langetermijntrend view

### Fase 2: BELANGRIJK (Binnenkort)
5. ✅ Getalbegrip parallel monitoring
6. ✅ Fout-analyse uitbreiden
7. ✅ Ouder dashboard volledig

### Fase 3: NICE TO HAVE (Later)
8. ✅ ML Diagnostiek (echte ML)
9. ✅ Rekenmethode-koppeling volledig
10. ✅ LTI integratie werkend

---

## 📊 Score: 60% van visie geïmplementeerd

**Wat goed is**: Core fundament, 2D diagnostiek, basis dashboard, retention protocol

**Wat ontbreekt**: Voorkennis-verificatie (KRITIEK), groepsdifferentiatie (KRITIEK), adaptieve sessies (KRITIEK), langetermijn trends (KRITIEK)

**Conclusie**: De basis is solide, maar de "intelligente" features die het platform onderscheiden ontbreken nog grotendeels.

