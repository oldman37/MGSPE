"""add_state_column_to_districts

Revision ID: acd45c3f7c7b
Revises: 37122b7b44ad
Create Date: 2026-02-05 14:05:53.239375

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'acd45c3f7c7b'
down_revision: Union[str, Sequence[str], None] = '37122b7b44ad'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Add state column to districts table with default value
    op.add_column('districts', sa.Column('state', sa.String(length=2), nullable=False, server_default='MI'))


def downgrade() -> None:
    """Downgrade schema."""
    # Remove state column from districts table
    op.drop_column('districts', 'state')
