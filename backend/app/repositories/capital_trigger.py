"""
Repository for CapitalTrigger model operations.
"""
from typing import List, Optional, Union
from sqlalchemy.orm import Session
from sqlalchemy import select, and_
from uuid import UUID

from app.models.database import CapitalTrigger
from app.repositories.base import BaseRepository


class CapitalTriggerRepository(BaseRepository[CapitalTrigger]):
    """Repository for CapitalTrigger CRUD operations."""
    
    def __init__(self, db: Session):
        super().__init__(CapitalTrigger, db)
    
    def get_by_district(
        self, 
        district_id: Union[str, UUID],
        pending_only: bool = False
    ) -> List[CapitalTrigger]:
        """
        Get all capital triggers for a district.
        
        Args:
            district_id: District UUID (as string or UUID object)
            pending_only: Only return triggers that haven't fired yet
            
        Returns:
            List of capital triggers ordered by threshold
        """
        # Convert UUID to string for comparison
        district_id_str = str(district_id)
        
        stmt = select(CapitalTrigger).where(
            CapitalTrigger.district_id == district_id_str
        )
        
        if pending_only:
            stmt = stmt.where(CapitalTrigger.is_triggered == False)
        
        stmt = stmt.order_by(CapitalTrigger.trigger_population)
        result = self.db.execute(stmt)
        return list(result.scalars().all())
    
    def get_pending_below_population(
        self, 
        district_id: Union[str, UUID],
        population: int
    ) -> List[CapitalTrigger]:
        """
        Get all pending triggers with thresholds at or below a population.
        Used to check which triggers should fire in a given projection year.
        
        Args:
            district_id: District UUID (as string or UUID object)
            population: Current or projected population
            
        Returns:
            List of triggers that should fire
        """
        # Convert UUID to string for comparison
        district_id_str = str(district_id)
        
        stmt = select(CapitalTrigger).where(
            and_(
                CapitalTrigger.district_id == district_id_str,
                CapitalTrigger.trigger_population <= population,
                CapitalTrigger.is_triggered == False
            )
        ).order_by(CapitalTrigger.trigger_population)
        result = self.db.execute(stmt)
        return list(result.scalars().all())
    
    def mark_triggered(
        self, 
        id: UUID, 
        year: int
    ) -> Optional[CapitalTrigger]:
        """
        Mark a trigger as having fired in a specific year.
        
        Args:
            id: Trigger UUID
            year: Year the trigger fired
            
        Returns:
            Updated trigger or None if not found
        """
        return self.update(id, {"is_triggered": True, "triggered_year": year})
    
    def reset_trigger(self, id: UUID) -> Optional[CapitalTrigger]:
        """
        Reset a trigger to unfired state.
        
        Args:
            id: Trigger UUID
            
        Returns:
            Updated trigger or None if not found
        """
        return self.update(id, {"is_triggered": False, "triggered_year": None})
    
    def get_pending_triggers(self, district_id: Union[str, UUID]) -> List[CapitalTrigger]:
        """
        Get all pending (unfired) triggers for a district.
        Alias for get_by_district with pending_only=True for compatibility.
        
        Args:
            district_id: District UUID (as string or UUID object)
            
        Returns:
            List of pending capital triggers
        """
        return self.get_by_district(district_id, pending_only=True)
    
    def reset_all_for_district(self, district_id: Union[str, UUID]) -> int:
        """
        Reset all triggers for a district to unfired state.
        Useful when recalculating projections.
        
        Args:
            district_id: District UUID (as string or UUID object)
            
        Returns:
            Number of triggers reset
        """
        from sqlalchemy import update
        
        # Convert UUID to string for comparison
        district_id_str = str(district_id)
        
        stmt = update(CapitalTrigger).where(
            CapitalTrigger.district_id == district_id_str
        ).values(is_triggered=False, triggered_year=None)
        result = self.db.execute(stmt)
        self.db.commit()
        return result.rowcount
