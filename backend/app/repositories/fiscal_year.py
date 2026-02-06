"""
Repository for FiscalYear model operations.
"""
from typing import List, Optional, Union, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import select, and_
from uuid import UUID

from app.models.database import FiscalYear
from app.repositories.base import BaseRepository


class FiscalYearRepository(BaseRepository[FiscalYear]):
    """Repository for FiscalYear CRUD operations."""
    
    def __init__(self, db: Session):
        super().__init__(FiscalYear, db)
    
    def get_by_district_and_year(
        self, 
        district_id: Union[str, UUID], 
        year: int
    ) -> Optional[FiscalYear]:
        """
        Get a specific fiscal year for a district.
        
        Args:
            district_id: District UUID (as string or UUID object)
            year: Fiscal year (e.g., 2024)
            
        Returns:
            FiscalYear instance or None if not found
        """
        district_id_str = str(district_id)
        stmt = select(FiscalYear).where(
            and_(
                FiscalYear.district_id == district_id_str,
                FiscalYear.year == year
            )
        )
        result = self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    def get_by_district(
        self, 
        district_id: Union[str, UUID],
        historical_only: bool = False,
        projected_only: bool = False
    ) -> List[FiscalYear]:
        """
        Get all fiscal years for a district.
        
        Args:
            district_id: District UUID (as string or UUID object)
            historical_only: Only return historical (is_actual=True) years
            projected_only: Only return projected (is_actual=False) years
            
        Returns:
            List of fiscal years ordered by year
        """
        district_id_str = str(district_id)
        stmt = select(FiscalYear).where(FiscalYear.district_id == district_id_str)
        
        if historical_only:
            stmt = stmt.where(FiscalYear.is_actual == True)
        elif projected_only:
            stmt = stmt.where(FiscalYear.is_actual == False)
        
        stmt = stmt.order_by(FiscalYear.year)
        result = self.db.execute(stmt)
        return list(result.scalars().all())
    
    def get_latest_historical(self, district_id: Union[str, UUID]) -> Optional[FiscalYear]:
        """
        Get the most recent historical year for a district.
        
        Args:
            district_id: District UUID (as string or UUID object)
            
        Returns:
            Latest historical FiscalYear or None
        """
        district_id_str = str(district_id)
        stmt = select(FiscalYear).where(
            and_(
                FiscalYear.district_id == district_id_str,
                FiscalYear.is_actual == True
            )
        ).order_by(FiscalYear.year.desc())
        result = self.db.execute(stmt)
        return result.scalars().first()
    
    def get_latest_year(self, district_id: Union[str, UUID]) -> Optional[FiscalYear]:
        """
        Get the latest fiscal year (highest year number) for a district.
        Alias for get_latest_historical for compatibility.
        
        Args:
            district_id: District UUID (as string or UUID object)
            
        Returns:
            Latest FiscalYear or None
        """
        district_id_str = str(district_id)
        stmt = select(FiscalYear).where(
            FiscalYear.district_id == district_id_str
        ).order_by(FiscalYear.year.desc())
        result = self.db.execute(stmt)
        return result.scalars().first()
    
    def upsert(self, data: Dict[str, Any]) -> FiscalYear:
        """
        Insert or update a fiscal year record.
        If a record exists for the same district_id and year, update it.
        Otherwise, create a new record.
        
        Args:
            data: Dictionary of field values (must include district_id and year)
            
        Returns:
            FiscalYear instance (created or updated)
        """
        district_id = data.get('district_id')
        year = data.get('year')
        
        if not district_id or not year:
            raise ValueError("district_id and year are required for upsert")
        
        # Try to find existing record
        existing = self.get_by_district_and_year(district_id, year)
        
        if existing:
            # Update existing record
            for field, value in data.items():
                if hasattr(existing, field) and field not in ['id', 'created_at']:
                    setattr(existing, field, value)
            self.db.commit()
            self.db.refresh(existing)
            return existing
        else:
            # Create new record
            return self.create(data)
    
    def delete_projections(self, district_id: Union[str, UUID]) -> int:
        """
        Delete all projected fiscal years for a district.
        Useful when recalculating projections.
        
        Args:
            district_id: District UUID (as string or UUID object)
            
        Returns:
            Number of deleted records
        """
        from sqlalchemy import delete
        district_id_str = str(district_id)
        stmt = delete(FiscalYear).where(
            and_(
                FiscalYear.district_id == district_id_str,
                FiscalYear.is_actual == False
            )
        )
        result = self.db.execute(stmt)
        self.db.commit()
        return result.rowcount
