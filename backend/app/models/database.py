"""
SQLAlchemy Database Models
Phase 2: Data Persistence Layer
"""
import uuid
from datetime import datetime
from decimal import Decimal
from sqlalchemy import (
    Boolean, Column, DateTime, ForeignKey, Integer, 
    Numeric, String, Text, Index
)
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.dialects.postgresql import UUID as PostgreSQL_UUID

# Create declarative base for all models
Base = declarative_base()


def generate_uuid():
    """Generate UUID for primary keys."""
    return str(uuid.uuid4())


class District(Base):
    """
    Municipal District/County Entity
    The core entity for which projections are calculated.
    """
    __tablename__ = "districts"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(255), nullable=False, unique=True, index=True)
    state = Column(String(2), nullable=False, default="MI")  # State abbreviation
    population_count = Column(Integer, nullable=True)  # Current population (can be synced from latest fiscal year)
    total_assessed_property_value = Column(Numeric(precision=15, scale=2), nullable=False)
    current_millage_rate = Column(Numeric(precision=10, scale=4), nullable=False)
    bond_rating = Column(String(10), nullable=True)  # e.g., "AAA", "AA+", etc.
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    fiscal_years = relationship("FiscalYear", back_populates="district", cascade="all, delete-orphan")
    capital_triggers = relationship("CapitalTrigger", back_populates="district", cascade="all, delete-orphan")
    scenarios = relationship("Scenario", back_populates="district", cascade="all, delete-orphan")
    
    @property
    def population(self) -> int:
        """Get population - prioritize stored value, fall back to latest fiscal year."""
        if self.population_count is not None:
            return self.population_count
        if self.fiscal_years:
            latest = max(self.fiscal_years, key=lambda fy: fy.year)
            return latest.population_count
        return 0
    
    @population.setter
    def population(self, value: int):
        """Set population count."""
        self.population_count = value
    
    @property
    def taxable_value(self) -> float:
        """Alias for total_assessed_property_value for API compatibility."""
        return float(self.total_assessed_property_value)
    
    @taxable_value.setter
    def taxable_value(self, value: float):
        """Set total assessed property value."""
        self.total_assessed_property_value = value
    
    def __repr__(self):
        return f"<District(id={self.id}, name={self.name})>"


class FiscalYear(Base):
    """
    Historical and Projected Fiscal Year Data
    Stores revenue, expenses, and population for each year.
    """
    __tablename__ = "fiscal_years"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    district_id = Column(String(36), ForeignKey("districts.id", ondelete="CASCADE"), nullable=False)
    year = Column(Integer, nullable=False)
    
    # Financial data
    population_count = Column(Integer, nullable=False)
    total_revenue = Column(Numeric(precision=15, scale=2), nullable=False)
    total_expenses = Column(Numeric(precision=15, scale=2), nullable=False)
    
    # Optional detailed breakdown
    property_tax_revenue = Column(Numeric(precision=15, scale=2), nullable=True)
    sales_tax_revenue = Column(Numeric(precision=15, scale=2), nullable=True)
    other_revenue = Column(Numeric(precision=15, scale=2), nullable=True)
    
    personnel_expenses = Column(Numeric(precision=15, scale=2), nullable=True)
    operational_expenses = Column(Numeric(precision=15, scale=2), nullable=True)
    capital_expenses = Column(Numeric(precision=15, scale=2), nullable=True)
    
    # Tracking
    is_actual = Column(Boolean, default=True, nullable=False)  # True = historical data, False = projection
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    district = relationship("District", back_populates="fiscal_years")
    
    # Composite index for fast lookup
    __table_args__ = (
        Index('ix_fiscal_years_district_year', 'district_id', 'year', unique=True),
    )
    
    def __repr__(self):
        return f"<FiscalYear(district_id={self.district_id}, year={self.year})>"


class CapitalTrigger(Base):
    """
    Population-Based Capital Investment Triggers
    Defines infrastructure that must be built when population thresholds are crossed.
    """
    __tablename__ = "capital_triggers"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    district_id = Column(String(36), ForeignKey("districts.id", ondelete="CASCADE"), nullable=False)
    
    name = Column(String(255), nullable=False)  # e.g., "New Fire Station - West District"
    description = Column(Text, nullable=True)
    
    # Trigger condition
    trigger_population = Column(Integer, nullable=False)  # Population threshold
    
    # Financial impact
    capital_cost = Column(Numeric(precision=15, scale=2), nullable=False)  # One-time cost
    annual_operating_cost = Column(Numeric(precision=15, scale=2), nullable=False, default=0)  # Ongoing cost per year
    
    # Trigger state
    is_triggered = Column(Boolean, default=False, nullable=False)
    triggered_year = Column(Integer, nullable=True)  # Year when trigger fired
    
    # Priority (for multiple simultaneous triggers)
    priority = Column(Integer, default=1, nullable=False)  # 1=highest
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    district = relationship("District", back_populates="capital_triggers")
    
    # Index for trigger detection queries
    __table_args__ = (
        Index('ix_capital_triggers_district_population', 'district_id', 'trigger_population'),
    )
    
    def __repr__(self):
        return f"<CapitalTrigger(name={self.name}, trigger_pop={self.trigger_population}, triggered={self.is_triggered})>"


class Scenario(Base):
    """
    User-Defined Projection Scenarios
    Stores different assumption sets for "what-if" analysis.
    """
    __tablename__ = "scenarios"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    district_id = Column(String(36), ForeignKey("districts.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(String(255), nullable=False)  # Azure AD object ID
    
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    
    # Projection assumptions
    assumed_pop_growth_rate = Column(Numeric(precision=5, scale=4), nullable=False)  # e.g., 0.0250 = 2.5%
    assumed_inflation_rate = Column(Numeric(precision=5, scale=4), nullable=False)
    assumed_revenue_growth_rate = Column(Numeric(precision=5, scale=4), nullable=False)
    
    # Projection parameters
    start_year = Column(Integer, nullable=False)
    years_to_project = Column(Integer, nullable=False)
    
    # Results summary (cached for performance)
    fiscal_cliff_year = Column(Integer, nullable=True)  # First year with deficit
    required_millage_increase = Column(Numeric(precision=10, scale=4), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    district = relationship("District", back_populates="scenarios")
    
    # Composite index
    __table_args__ = (
        Index('ix_scenarios_user_district', 'user_id', 'district_id'),
    )
    
    def __repr__(self):
        return f"<Scenario(name={self.name}, user={self.user_id})>"


class AuditLog(Base):
    """
    Audit Trail for all data modifications (Phase 2 Security Requirement)
    Tracks who changed what and when.
    """
    __tablename__ = "audit_logs"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(255), nullable=False)  # Azure AD object ID
    action = Column(String(50), nullable=False)  # CREATE, UPDATE, DELETE, IMPORT, EXPORT
    table_name = Column(String(100), nullable=False)
    record_id = Column(String(36), nullable=True)
    
    old_values = Column(Text, nullable=True)  # JSON string of old values
    new_values = Column(Text, nullable=True)  # JSON string of new values
    
    ip_address = Column(String(45), nullable=True)  # IPv6 compatible
    user_agent = Column(String(500), nullable=True)
    
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    def __repr__(self):
        return f"<AuditLog(action={self.action}, table={self.table_name}, user={self.user_id})>"
