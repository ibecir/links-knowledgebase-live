"""create link_embeddings table

Revision ID: 5b0e7d2f91c4
Revises: ab38da0c02e6
Create Date: 2026-12-24 16:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
from pgvector.sqlalchemy import VECTOR
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = '5b0e7d2f91c4'
down_revision: Union[str, Sequence[str], None] = 'ab38da0c02e6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute('CREATE EXTENSION IF NOT EXISTS vector')
    op.create_table('link_embeddings',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('link_id', sa.Integer(), nullable=False),
    sa.Column('content', sa.Text(), nullable=False),
    sa.Column('embedding', VECTOR(768), nullable=False),
    sa.Column('fulltext_tokens', postgresql.TSVECTOR(), sa.Computed("to_tsvector('english', content)", persisted=True), nullable=False),
    sa.ForeignKeyConstraint(['link_id'], ['links.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_link_embeddings_link_id'), 'link_embeddings', ['link_id'], unique=False)


def downgrade() -> None:
    """Downgrade schema. The vector extension stays: something else may use it."""
    op.drop_index(op.f('ix_link_embeddings_link_id'), table_name='link_embeddings')
    op.drop_table('link_embeddings')
    op.execute("UPDATE links SET status = 'pending'")  # no content is stored any more
