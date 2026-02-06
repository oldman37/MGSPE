"""add_population_count_to_districts

Revision ID: 0ff23b8380e0
Revises: acd45c3f7c7b
Create Date: 2026-02-06 12:42:37.870915

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0ff23b8380e0'
down_revision: Union[str, Sequence[str], None] = 'acd45c3f7c7b'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema - add population_count column to districts table."""
    # Add population_count column (nullable to allow existing records)
    op.add_column('districts', sa.Column('population_count', sa.Integer(), nullable=True))


def downgrade() -> None:
    """Downgrade schema - remove population_count column."""
    op.drop_column('districts', 'population_count')
