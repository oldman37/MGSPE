"""
Repository for District model operations.
"""
from typing import List, Optional
from sqlalchemy.orm import Session, joinedload
from uuid import UUID

from app.models.database import District
from app.repositories.base import BaseRepository


class DistrictRepository(BaseRepository[District]):
    """Repository for District CRUD operations."""
    
    def __init__(self, db: Session):
        super().__init__(District, db)
    
    def get_by_name(self, name: str) -> Optional[District]:
        """
        Get a district by name.
        
        Args:
            name: District name
            
        Returns:
            District instance or None if not found
        """
        from sqlalchemy import select
        stmt = select(District).where(District.name == name).options(joinedload(District.fiscal_years))
        result = self.db.execute(stmt)
        return result.unique().scalar_one_or_none()
    
    def get_by_id(self, id) -> Optional[District]:
        """
        Get a district by ID (supports both string and UUID).
        
        Args:
            id: District ID (string or UUID)
            
        Returns:
            District instance or None if not found
        """
        from sqlalchemy import select
        id_str = str(id)
        stmt = select(District).where(District.id == id_str).options(joinedload(District.fiscal_years))
        result = self.db.execute(stmt)
        return result.unique().scalar_one_or_none()
    
    def list_all(self) -> List[District]:
        """
        Get all districts (alias for get_all for compatibility).
        
        Returns:
            List of all districts
        """
        return self.get_all()
    
    def get_all(self) -> List[District]:
        """
        Get all districts with fiscal years eagerly loaded for population calculation.
        
        Returns:
            List of all districts
        """
        from sqlalchemy import select
        stmt = select(District).options(joinedload(District.fiscal_years)).order_by(District.name)
        result = self.db.execute(stmt)
        return list(result.unique().scalars().all())
