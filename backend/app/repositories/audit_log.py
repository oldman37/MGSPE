"""
Repository for AuditLog model operations.
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import select, and_
from datetime import datetime
from uuid import UUID

from app.models.database import AuditLog
from app.repositories.base import BaseRepository


class AuditLogRepository(BaseRepository[AuditLog]):
    """Repository for AuditLog CRUD operations."""
    
    def __init__(self, db: Session):
        super().__init__(AuditLog, db)
    
    def log_action(
        self,
        user_id: str,
        action: str,
        table_name: str,
        record_id: Optional[UUID] = None,
        old_values: Optional[str] = None,
        new_values: Optional[str] = None
    ) -> AuditLog:
        """
        Create a new audit log entry.
        
        Args:
            user_id: User identifier (email or ID)
            action: Action performed (CREATE, UPDATE, DELETE, etc.)
            table_name: Name of the affected table
            record_id: UUID of the affected record
            old_values: JSON string of old field values
            new_values: JSON string of new field values
            
        Returns:
            Created AuditLog instance
        """
        log_data = {
            "user_id": user_id,
            "action": action,
            "table_name": table_name,
            "record_id": record_id,
            "old_values": old_values,
            "new_values": new_values
        }
        return self.create(log_data)
    
    def get_by_table(
        self, 
        table_name: str,
        limit: int = 100
    ) -> List[AuditLog]:
        """
        Get audit logs for a specific table.
        
        Args:
            table_name: Name of the table
            limit: Maximum number of logs to return
            
        Returns:
            List of audit logs ordered by timestamp (newest first)
        """
        stmt = select(AuditLog).where(
            AuditLog.table_name == table_name
        ).order_by(AuditLog.timestamp.desc()).limit(limit)
        result = self.db.execute(stmt)
        return list(result.scalars().all())
    
    def get_by_record(
        self, 
        table_name: str,
        record_id: UUID
    ) -> List[AuditLog]:
        """
        Get audit logs for a specific record.
        
        Args:
            table_name: Name of the table
            record_id: UUID of the record
            
        Returns:
            List of audit logs ordered by timestamp (newest first)
        """
        stmt = select(AuditLog).where(
            and_(
                AuditLog.table_name == table_name,
                AuditLog.record_id == record_id
            )
        ).order_by(AuditLog.timestamp.desc())
        result = self.db.execute(stmt)
        return list(result.scalars().all())
    
    def get_by_user(
        self, 
        user_id: str,
        limit: int = 100
    ) -> List[AuditLog]:
        """
        Get audit logs for a specific user.
        
        Args:
            user_id: User identifier
            limit: Maximum number of logs to return
            
        Returns:
            List of audit logs ordered by timestamp (newest first)
        """
        stmt = select(AuditLog).where(
            AuditLog.user_id == user_id
        ).order_by(AuditLog.timestamp.desc()).limit(limit)
        result = self.db.execute(stmt)
        return list(result.scalars().all())
    
    def get_recent(
        self,
        hours: int = 24,
        limit: int = 100
    ) -> List[AuditLog]:
        """
        Get recent audit logs within a time window.
        
        Args:
            hours: Number of hours to look back
            limit: Maximum number of logs to return
            
        Returns:
            List of audit logs ordered by timestamp (newest first)
        """
        from datetime import timedelta
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        stmt = select(AuditLog).where(
            AuditLog.timestamp >= cutoff
        ).order_by(AuditLog.timestamp.desc()).limit(limit)
        result = self.db.execute(stmt)
        return list(result.scalars().all())
