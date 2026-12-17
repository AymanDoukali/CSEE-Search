from app.api.auth.auth_dependencies import require_roles
from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy import insert, delete, select
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import List
from app.db.database import get_db
from app.db.models import metier as MetierModel

router = APIRouter(
    prefix="/api/metiers",
    tags=["metiers"],
    dependencies=[Depends(require_roles(["admin"]))]
)

class Metier(BaseModel):
    name: str

class MetierRead(BaseModel):
    name: str
    id: int

@router.get("", response_model=List[MetierRead])
def get_metiers(db: Session = Depends(get_db)):
    stmt = select(MetierModel)
    result = db.execute(stmt)
    return [MetierRead(name=row.name, id=row.id) for row in result]

@router.post("", status_code=status.HTTP_201_CREATED)
def add_metier(metier: Metier, db: Session = Depends(get_db)):
    # Check if metier already exists
    stmt = select(MetierModel).where(MetierModel.c.name == metier.name)
    existing = db.execute(stmt).first()
    if existing:
        raise HTTPException(status_code=400, detail="Metier already exists")
    
    try:
        insert_stmt = insert(MetierModel).values(name=metier.name)
        result = db.execute(insert_stmt)
        db.commit()
        
        # Get the inserted record
        select_stmt = select(MetierModel).where(MetierModel.c.id == result.inserted_primary_key[0])
        new_record = db.execute(select_stmt).first()
        return MetierRead(name=new_record.name, id=new_record.id)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error creating metier: {str(e)}")


@router.delete("/{metier_name}", status_code=status.HTTP_200_OK)
def delete_metier(metier_name: str, db: Session = Depends(get_db)):
    # Check if metier exists
    stmt = select(MetierModel).where(MetierModel.c.name == metier_name)
    result = db.execute(stmt).first()
    if not result:
        raise HTTPException(status_code=404, detail="Metier not found")
    
    # Create response before deletion
    response = MetierRead(name=result.name, id=result.id)
    
    # Delete metier
    del_stmt = delete(MetierModel).where(MetierModel.c.name == metier_name)
    db.execute(del_stmt)
    db.commit()
    return response