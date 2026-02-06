"""
Repository for Scenario model operations.
"""
from typing import List, Optional, Union
from sqlalchemy.orm import Session
from sqlalchemy import select, and_
from uuid import UUID

from app.models.database import Scenario
from app.repositories.base import BaseRepository


class ScenarioRepository(BaseRepository[Scenario]):
    """Repository for Scenario CRUD operations."""
    
    def __init__(self, db: Session):
        super().__init__(Scenario, db)
    
    def get_by_district(
        self, 
        district_id: Union[str, UUID]
    ) -> List[Scenario]:
        """
        Get all scenarios for a district.
        
        Args:
            district_id: District UUID (as string or UUID object)
            
        Returns:
            List of scenarios ordered by name
        """
        district_id_str = str(district_id)
        stmt = select(Scenario).where(Scenario.district_id == district_id_str)
        stmt = stmt.order_by(Scenario.name)
        result = self.db.execute(stmt)
        return list(result.scalars().all())
    
    def get_by_name(
        self, 
        district_id: Union[str, UUID], 
        name: str
    ) -> Optional[Scenario]:
        """
        Get a scenario by district and name.
        
        Args:
            district_id: District UUID (as string or UUID object)
            name: Scenario name
            
        Returns:
            Scenario instance or None if not found
        """
        district_id_str = str(district_id)
        stmt = select(Scenario).where(
            and_(
                Scenario.district_id == district_id_str,
                Scenario.name == name
            )
        )
        result = self.db.execute(stmt)
        return result.scalar_one_or_none()
