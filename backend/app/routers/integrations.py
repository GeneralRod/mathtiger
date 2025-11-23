from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from app.database import get_db
from app.models.integration import Integration, MethodMapping, SyncLog
from app.integrations.lti import LTI13Service
from app.integrations.method_mappers import MethodMapperService
from app.integrations.admin_systems import AdminSystemService

router = APIRouter()


class IntegrationCreate(BaseModel):
    integration_type: str
    provider: Optional[str] = None
    naam: str
    school_id: Optional[int] = None
    klas_id: Optional[int] = None
    config: Optional[dict] = None


class StudentSyncRequest(BaseModel):
    students_data: List[dict]


@router.post("/integrations")
def create_integration(
    integration: IntegrationCreate,
    db: Session = Depends(get_db)
):
    """Create a new integration"""
    new_integration = Integration(
        integration_type=integration.integration_type,
        provider=integration.provider,
        naam=integration.naam,
        school_id=integration.school_id,
        klas_id=integration.klas_id,
        config=integration.config
    )
    
    db.add(new_integration)
    db.commit()
    db.refresh(new_integration)
    
    return {
        "id": new_integration.id,
        "naam": new_integration.naam,
        "type": new_integration.integration_type,
        "provider": new_integration.provider
    }


@router.get("/integrations")
def list_integrations(
    school_id: Optional[int] = None,
    klas_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """List integrations"""
    query = db.query(Integration).filter(Integration.is_actief == True)
    
    if school_id:
        query = query.filter(Integration.school_id == school_id)
    if klas_id:
        query = query.filter(Integration.klas_id == klas_id)
    
    integrations = query.all()
    
    return {
        "integrations": [
            {
                "id": i.id,
                "naam": i.naam,
                "type": i.integration_type,
                "provider": i.provider,
                "is_actief": i.is_actief
            }
            for i in integrations
        ]
    }


@router.post("/integrations/{integration_id}/lti/launch")
def lti_launch(
    integration_id: int,
    user_id: str,
    user_name: str,
    db: Session = Depends(get_db)
):
    """Generate LTI 1.3 launch URL"""
    integration = db.query(Integration).filter(
        Integration.id == integration_id,
        Integration.integration_type == "lms"
    ).first()
    
    if not integration:
        raise HTTPException(status_code=404, detail="Integration not found")
    
    launch = LTI13Service.generate_launch_url(
        platform_url=integration.lti_platform_url or "",
        client_id=integration.lti_client_id or "",
        deployment_id=integration.lti_deployment_id or "",
        user_id=user_id,
        user_name=user_name
    )
    
    return launch


@router.post("/integrations/{integration_id}/method-mappings")
def create_method_mapping(
    integration_id: int,
    methode_naam: str,
    methode_doel_id: str,
    oefening_template_id: int,
    groep: Optional[int] = None,
    blok: Optional[int] = None,
    les: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """Create a method mapping"""
    mapping = MethodMapperService.create_mapping(
        db,
        integration_id,
        methode_naam,
        methode_doel_id,
        oefening_template_id,
        groep,
        blok,
        les
    )
    
    return {
        "id": mapping.id,
        "methode_naam": mapping.methode_naam,
        "oefening_template_id": mapping.oefening_template_id
    }


@router.get("/integrations/{integration_id}/method-mappings")
def get_method_mappings(
    integration_id: int,
    methode_naam: Optional[str] = None,
    groep: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """Get method mappings"""
    if methode_naam:
        mappings = MethodMapperService.get_mappings_for_method(db, methode_naam, groep)
    else:
        mappings = db.query(MethodMapping).filter(
            MethodMapping.integration_id == integration_id
        ).all()
    
    return {
        "mappings": [
            {
                "id": m.id,
                "methode_naam": m.methode_naam,
                "methode_doel_id": m.methode_doel_id,
                "oefening_template_id": m.oefening_template_id,
                "groep": m.groep
            }
            for m in mappings
        ]
    }


@router.post("/integrations/{integration_id}/sync/students")
def sync_students(
    integration_id: int,
    request: StudentSyncRequest,
    db: Session = Depends(get_db)
):
    """Sync students from admin system"""
    result = AdminSystemService.sync_students_from_admin_system(
        db,
        integration_id,
        request.students_data
    )
    
    return result


@router.post("/integrations/{integration_id}/export/progress")
def export_progress(
    integration_id: int,
    student_ids: Optional[List[int]] = None,
    db: Session = Depends(get_db)
):
    """Export progress to admin system"""
    result = AdminSystemService.export_progress_to_admin_system(
        db,
        integration_id,
        student_ids
    )
    
    return result


@router.get("/integrations/{integration_id}/sync-logs")
def get_sync_logs(
    integration_id: int,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get sync logs for integration"""
    logs = db.query(SyncLog).filter(
        SyncLog.integration_id == integration_id
    ).order_by(SyncLog.aangemaakt_op.desc()).limit(limit).all()
    
    return {
        "logs": [
            {
                "id": log.id,
                "sync_type": log.sync_type,
                "status": log.status,
                "aantal_items": log.aantal_items,
                "aantal_success": log.aantal_success,
                "aantal_errors": log.aantal_errors,
                "aangemaakt_op": log.aangemaakt_op.isoformat()
            }
            for log in logs
        ]
    }

