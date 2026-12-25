"""embeddings from the OpenRouter model

Revision ID: c3a91f64e7d2
Revises: 5b0e7d2f91c4
Create Date: 2026-12-25 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
from pgvector.sqlalchemy import VECTOR


# revision identifiers, used by Alembic.
revision: str = 'c3a91f64e7d2'
down_revision: Union[str, Sequence[str], None] = '5b0e7d2f91c4'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    _change_dimensions(768, 2048)


def downgrade() -> None:
    """Downgrade schema."""
    _change_dimensions(2048, 768)


def _change_dimensions(old: int, new: int) -> None:
    """Vectors of another model cannot be converted: every page has to be ingested again."""
    op.execute('DELETE FROM link_embeddings')
    op.execute("UPDATE links SET status = 'pending' WHERE status = 'ingested'")
    op.alter_column('link_embeddings', 'embedding',
               existing_type=VECTOR(old),
               type_=VECTOR(new),
               existing_nullable=False)
