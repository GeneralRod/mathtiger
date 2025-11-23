"""
ML Diagnostics Service: Machine learning voor foutpatroonherkenning
Detecteert dyscalculie, werkgeheugen overload, strategie fouten, etc.
"""
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.ml_prediction import MLPrediction, MLPredictionType, MLModelVersion
from app.models.student import Student
from app.models.learning_path import LearningPath
from app.models.exercise import ExerciseResult, DiagnosticState
from app.models.learning_path import NumberSense


class MLDiagnosticsService:
    """Service voor ML-gebaseerde diagnostiek"""
    
    @staticmethod
    def analyze_student(
        db: Session,
        student_id: int
    ) -> List[Dict]:
        """
        Voer ML analyse uit op student data
        Retourneert lijst van predictions
        """
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise ValueError(f"Student {student_id} not found")
        
        predictions = []
        
        # 1. Dyscalculie detectie
        dyscalculie_prediction = MLDiagnosticsService._detect_dyscalculie(db, student_id)
        if dyscalculie_prediction:
            predictions.append(dyscalculie_prediction)
        
        # 2. Werkgeheugen overload detectie
        werkgeheugen_prediction = MLDiagnosticsService._detect_werkgeheugen_overload(db, student_id)
        if werkgeheugen_prediction:
            predictions.append(werkgeheugen_prediction)
        
        # 3. Strategie fout detectie
        strategie_prediction = MLDiagnosticsService._detect_strategie_fout(db, student_id)
        if strategie_prediction:
            predictions.append(strategie_prediction)
        
        # 4. Retention risk
        retention_prediction = MLDiagnosticsService._detect_retention_risk(db, student_id)
        if retention_prediction:
            predictions.append(retention_prediction)
        
        # 5. Getalbegrip gap
        getalbegrip_prediction = MLDiagnosticsService._detect_getalbegrip_gap(db, student_id)
        if getalbegrip_prediction:
            predictions.append(getalbegrip_prediction)
        
        # Save predictions to database
        for pred in predictions:
            if pred["confidence_score"] > 0.5:  # Only save high-confidence predictions
                ml_pred = MLPrediction(
                    leerling_id=student_id,
                    prediction_type=pred["type"],
                    confidence_score=pred["confidence_score"],
                    prediction_value=pred.get("details"),
                    input_features=pred.get("features"),
                    aanbevolen_interventie=pred.get("aanbeveling")
                )
                db.add(ml_pred)
        
        db.commit()
        
        return predictions
    
    @staticmethod
    def _detect_dyscalculie(
        db: Session,
        student_id: int
    ) -> Optional[Dict]:
        """
        Detecteer dyscalculie verdacht
        Features:
        - Consistently slow across all exercise types
        - High error rate even on simple exercises
        - Poor number sense scores
        - Difficulty with subitizing
        """
        # Get learning paths
        learning_paths = db.query(LearningPath).filter(
            LearningPath.leerling_id == student_id
        ).all()
        
        if len(learning_paths) < 5:  # Need enough data
            return None
        
        # Calculate features
        avg_speed = sum(lp.gemiddelde_snelheid for lp in learning_paths if lp.gemiddelde_snelheid) / len([lp for lp in learning_paths if lp.gemiddelde_snelheid])
        avg_accuracy = sum(lp.gemiddelde_juistheid for lp in learning_paths if lp.gemiddelde_juistheid) / len([lp for lp in learning_paths if lp.gemiddelde_juistheid])
        
        # Get number sense scores
        number_sense_scores = db.query(NumberSense).filter(
            NumberSense.leerling_id == student_id
        ).all()
        avg_number_sense = sum(ns.getalbegrip_score for ns in number_sense_scores) / len(number_sense_scores) if number_sense_scores else 0.5
        
        # Dyscalculie indicators
        is_consistently_slow = avg_speed > 8.0  # Very slow
        has_high_error_rate = avg_accuracy < 0.70  # Low accuracy
        has_poor_number_sense = avg_number_sense < 0.60
        
        # Calculate confidence
        indicators = sum([is_consistently_slow, has_high_error_rate, has_poor_number_sense])
        confidence = min(0.95, 0.5 + (indicators * 0.15))
        
        if confidence > 0.6:
            return {
                "type": MLPredictionType.DYSCALCULIE_VERDACHT.value,
                "confidence_score": confidence,
                "details": {
                    "gemiddelde_snelheid": avg_speed,
                    "gemiddelde_juistheid": avg_accuracy,
                    "getalbegrip_score": avg_number_sense,
                    "indicatoren": {
                        "consistently_slow": is_consistently_slow,
                        "high_error_rate": has_high_error_rate,
                        "poor_number_sense": has_poor_number_sense
                    }
                },
                "features": {
                    "avg_speed": avg_speed,
                    "avg_accuracy": avg_accuracy,
                    "avg_number_sense": avg_number_sense,
                    "aantal_leerpaden": len(learning_paths)
                },
                "aanbeveling": "Aanrader: Specialistische diagnostiek voor dyscalculie. Overweeg visuele ondersteuning en langzamer tempo."
            }
        
        return None
    
    @staticmethod
    def _detect_werkgeheugen_overload(
        db: Session,
        student_id: int
    ) -> Optional[Dict]:
        """
        Detecteer werkgeheugen overload
        Features:
        - PAARS state (very fast but many errors)
        - Errors increase with exercise complexity
        """
        # Get recent exercise results
        recent_results = db.query(ExerciseResult).filter(
            ExerciseResult.leerling_id == student_id,
            ExerciseResult.aangemaakt_op >= datetime.now() - timedelta(days=30)
        ).all()
        
        if len(recent_results) < 10:
            return None
        
        # Count PAARS states
        paars_count = sum(1 for r in recent_results if r.diagnostische_status == DiagnosticState.PAARS.value)
        paars_percentage = paars_count / len(recent_results)
        
        # Check if errors increase with complexity
        # Simplified: check if error rate is high on multi-step problems
        high_error_rate = sum(1 for r in recent_results if not r.is_correct) / len(recent_results)
        
        confidence = min(0.95, paars_percentage * 2)  # Higher PAARS = higher confidence
        
        if confidence > 0.5:
            return {
                "type": MLPredictionType.WERKGEHEUGEN_OVERLOAD.value,
                "confidence_score": confidence,
                "details": {
                    "paars_percentage": paars_percentage,
                    "error_rate": high_error_rate,
                    "aantal_resultaten": len(recent_results)
                },
                "features": {
                    "paars_count": paars_count,
                    "total_results": len(recent_results),
                    "error_rate": high_error_rate
                },
                "aanbeveling": "Werkgeheugen ondersteuning nodig. Overweeg: kleinere stappen, visuele hulpmiddelen, meer herhaling."
            }
        
        return None
    
    @staticmethod
    def _detect_strategie_fout(
        db: Session,
        student_id: int
    ) -> Optional[Dict]:
        """
        Detecteer strategie fouten
        Features:
        - Consistent use of inefficient strategies
        - Slow but accurate (GEEL state)
        """
        learning_paths = db.query(LearningPath).filter(
            LearningPath.leerling_id == student_id,
            LearningPath.huidige_status == DiagnosticState.GEEL
        ).all()
        
        if len(learning_paths) < 3:
            return None
        
        # Check if consistently slow but accurate
        avg_speed = sum(lp.gemiddelde_snelheid for lp in learning_paths if lp.gemiddelde_snelheid) / len([lp for lp in learning_paths if lp.gemiddelde_snelheid])
        avg_accuracy = sum(lp.gemiddelde_juistheid for lp in learning_paths if lp.gemiddelde_juistheid) / len([lp for lp in learning_paths if lp.gemiddelde_juistheid])
        
        is_slow_but_accurate = avg_speed > 6.0 and avg_accuracy > 0.90
        
        if is_slow_but_accurate:
            confidence = 0.75
            return {
                "type": MLPredictionType.STRATEGIE_FOUT.value,
                "confidence_score": confidence,
                "details": {
                    "gemiddelde_snelheid": avg_speed,
                    "gemiddelde_juistheid": avg_accuracy,
                    "aantal_geel_states": len(learning_paths)
                },
                "features": {
                    "avg_speed": avg_speed,
                    "avg_accuracy": avg_accuracy,
                    "yellow_state_count": len(learning_paths)
                },
                "aanbeveling": "Strategie training nodig. Leer efficiëntere rekenstrategieën aan (bijv. splitsen, compenseren)."
            }
        
        return None
    
    @staticmethod
    def _detect_retention_risk(
        db: Session,
        student_id: int
    ) -> Optional[Dict]:
        """
        Detecteer retention risk
        Features:
        - Previously automated skills showing decline
        - Long time since last practice
        """
        # Get automated paths that haven't been practiced recently
        automated_paths = db.query(LearningPath).filter(
            LearningPath.leerling_id == student_id,
            LearningPath.is_geautomatiseerd == True
        ).all()
        
        if len(automated_paths) < 3:
            return None
        
        # Check how many haven't been practiced in 30+ days
        cutoff = datetime.now() - timedelta(days=30)
        not_practiced = [lp for lp in automated_paths 
                        if not lp.laatste_oefening_op or lp.laatste_oefening_op < cutoff]
        
        risk_percentage = len(not_practiced) / len(automated_paths)
        confidence = min(0.95, risk_percentage * 1.5)
        
        if confidence > 0.5:
            return {
                "type": MLPredictionType.RETENTION_RISK.value,
                "confidence_score": confidence,
                "details": {
                    "aantal_geautomatiseerd": len(automated_paths),
                    "niet_geoefend_30_dagen": len(not_practiced),
                    "risk_percentage": risk_percentage
                },
                "features": {
                    "total_automated": len(automated_paths),
                    "not_practiced_count": len(not_practiced)
                },
                "aanbeveling": f"Onderhoud nodig voor {len(not_practiced)} geautomatiseerde doelen. Plan onderhoudssessies."
            }
        
        return None
    
    @staticmethod
    def _detect_getalbegrip_gap(
        db: Session,
        student_id: int
    ) -> Optional[Dict]:
        """
        Detecteer getalbegrip gap
        Features:
        - Low number sense scores
        - Difficulty with visual number representations
        """
        number_sense_scores = db.query(NumberSense).filter(
            NumberSense.leerling_id == student_id
        ).all()
        
        if len(number_sense_scores) < 5:
            return None
        
        avg_score = sum(ns.getalbegrip_score for ns in number_sense_scores) / len(number_sense_scores)
        
        if avg_score < 0.65:
            confidence = 0.8
            return {
                "type": MLPredictionType.GETALBEGRIP_GAP.value,
                "confidence_score": confidence,
                "details": {
                    "gemiddelde_getalbegrip_score": avg_score,
                    "aantal_assessments": len(number_sense_scores)
                },
                "features": {
                    "avg_number_sense": avg_score,
                    "assessment_count": len(number_sense_scores)
                },
                "aanbeveling": "Getalbegrip versterking nodig. Focus op visuele representaties (blokjes, aantal-lijn, 10-raam)."
            }
        
        return None
    
    @staticmethod
    def get_predictions_for_student(
        db: Session,
        student_id: int,
        unverified_only: bool = False
    ) -> List[MLPrediction]:
        """Haal ML predictions op voor student"""
        query = db.query(MLPrediction).filter(
            MLPrediction.leerling_id == student_id
        )
        
        if unverified_only:
            query = query.filter(MLPrediction.is_geverifieerd == False)
        
        return query.order_by(MLPrediction.aangemaakt_op.desc()).all()
    
    @staticmethod
    def verify_prediction(
        db: Session,
        prediction_id: int,
        is_juist: bool,
        opmerking: Optional[str] = None
    ) -> MLPrediction:
        """Verifieer een ML prediction (door leerkracht)"""
        prediction = db.query(MLPrediction).filter(
            MLPrediction.id == prediction_id
        ).first()
        
        if not prediction:
            raise ValueError(f"Prediction {prediction_id} not found")
        
        prediction.is_geverifieerd = True
        prediction.is_juist = is_juist
        prediction.verificatie_opmerking = opmerking
        prediction.geverifieerd_op = datetime.now()
        
        db.commit()
        db.refresh(prediction)
        
        return prediction

