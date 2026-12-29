"""add pattern alert date range constraint

Revision ID: c3e49c578f90
Revises: 3fd472aef0b7
Create Date: 2026-12-29 23:54:31.844346

"""
from alembic import op

# revision identifiers, used by Alembic.
revision = 'c3e49c578f90'
down_revision = '3fd472aef0b7'
branch_labels = None
depends_on = None


def upgrade():
    op.create_check_constraint(
        "check_alert_window_dates",
        "pattern_alert",
        "window_start <= window_end",
    )


def downgrade():
    op.drop_constraint(
        "check_alert_window_dates",
        "pattern_alert",
        type_="check",
    )