"""create link_chunks table

Revision ID: c3a91e5d7b20
Revises: ab38da0c02e6
Create Date: 2026-12-24 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import VECTOR
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = 'c3a91e5d7b20'
down_revision: Union[str, Sequence[str], None] = 'ab38da0c02e6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute('CREATE EXTENSION IF NOT EXISTS vector')
    op.create_table(
        'link_chunks',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('link_id', sa.Integer(), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('embedding', VECTOR(768), nullable=False),
        sa.Column(
            'fulltext_tokens',
            postgresql.TSVECTOR(),
            sa.Computed("to_tsvector('english', content)", persisted=True),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(['link_id'], ['links.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_link_chunks_link_id'), 'link_chunks', ['link_id'], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table('link_chunks')
    op.execute('DROP EXTENSION IF EXISTS vector')
    # Without their content, no link is ingested.
    op.execute("UPDATE links SET status = 'pending' WHERE status <> 'pending'")
