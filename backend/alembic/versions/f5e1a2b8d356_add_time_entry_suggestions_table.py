"""Add time_entry_suggestions table

Revision ID: f5e1a2b8d356
Revises: c6fe3a300940
Create Date: 2025-11-17 21:01:41.878442

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f5e1a2b8d356'
down_revision: Union[str, Sequence[str], None] = 'c6fe3a300940'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        'time_entry_suggestions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('date', sa.String(), nullable=False),
        sa.Column('project_name', sa.String(), nullable=False),
        sa.Column('suggested_hours', sa.Float(), nullable=False),
        sa.Column('meeting_hours', sa.Float(), nullable=False),
        sa.Column('allocation_percent', sa.Float(), nullable=False),
        sa.Column('excel_file_path', sa.String(), nullable=True),
        sa.Column('calculated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_time_entry_suggestions_date'), 'time_entry_suggestions', ['date'], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f('ix_time_entry_suggestions_date'), table_name='time_entry_suggestions')
    op.drop_table('time_entry_suggestions')
