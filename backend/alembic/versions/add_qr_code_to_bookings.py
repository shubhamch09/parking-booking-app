"""add_qr_code_data_to_bookings

Revision ID: add_qr_code
Revises: 58f2afa0fc18, d0eb07a72f65
Create Date: 2026-04-08 19:45:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'add_qr_code'
down_revision: Union[str, Sequence[str], None] = ('58f2afa0fc18', 'd0eb07a72f65')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('bookings', sa.Column('qr_code_data', sa.String(), nullable=True))


def downgrade() -> None:
    op.drop_column('bookings', 'qr_code_data')
