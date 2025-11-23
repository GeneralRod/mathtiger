"""
Translation Service: Multi-taal support voor NT2 leerlingen
"""
from typing import Dict, Optional
from sqlalchemy.orm import Session
from app.models.student import Student


class TranslationService:
    """Service voor vertalingen"""
    
    # Simple translation dictionary (in production, use proper i18n library)
    TRANSLATIONS = {
        "nl": {
            "oefening": "Oefening",
            "antwoord": "Antwoord",
            "correct": "Correct!",
            "fout": "Fout",
            "volgende": "Volgende",
            "klaar": "Klaar"
        },
        "en": {
            "oefening": "Exercise",
            "antwoord": "Answer",
            "correct": "Correct!",
            "fout": "Wrong",
            "volgende": "Next",
            "klaar": "Done"
        },
        "ar": {
            "oefening": "تمرين",
            "antwoord": "إجابة",
            "correct": "صحيح!",
            "fout": "خطأ",
            "volgende": "التالي",
            "klaar": "تم"
        },
        "tr": {
            "oefening": "Egzersiz",
            "antwoord": "Cevap",
            "correct": "Doğru!",
            "fout": "Yanlış",
            "volgende": "Sonraki",
            "klaar": "Tamamlandı"
        }
    }
    
    @staticmethod
    def get_translations(
        taal: str = "nl"
    ) -> Dict:
        """Get translations for a language"""
        return TranslationService.TRANSLATIONS.get(taal, TranslationService.TRANSLATIONS["nl"])
    
    @staticmethod
    def translate_text(
        text: str,
        taal: str = "nl"
    ) -> str:
        """Translate text (simplified - in production use proper translation service)"""
        translations = TranslationService.get_translations(taal)
        return translations.get(text.lower(), text)
    
    @staticmethod
    def get_student_language_preferences(
        db: Session,
        student_id: int
    ) -> Dict:
        """Get language preferences for student"""
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise ValueError(f"Student {student_id} not found")
        
        return {
            "leerling_id": student_id,
            "voorkeur_taal": student.voorkeur_taal or "nl",
            "heeft_taalbarriere": student.heeft_taalbarriere,
            "translations": TranslationService.get_translations(student.voorkeur_taal or "nl")
        }
    
    @staticmethod
    def get_exercise_with_translation(
        db: Session,
        student_id: int,
        exercise_id: int
    ) -> Dict:
        """Get exercise with translated instructions"""
        from app.models.exercise import Exercise
        
        exercise = db.query(Exercise).filter(Exercise.id == exercise_id).first()
        if not exercise:
            raise ValueError(f"Exercise {exercise_id} not found")
        
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise ValueError(f"Student {student_id} not found")
        
        taal = student.voorkeur_taal or "nl"
        translations = TranslationService.get_translations(taal)
        
        return {
            "exercise_id": exercise.id,
            "vraag": exercise.vraag,  # Math questions are usually language-independent
            "correct_antwoord": exercise.correct_antwoord,
            "instructies": {
                "nl": "Los de som op",
                "en": "Solve the problem",
                "ar": "حل المشكلة",
                "tr": "Problemi çöz"
            }.get(taal, "Los de som op"),
            "labels": translations,
            "taal": taal
        }

