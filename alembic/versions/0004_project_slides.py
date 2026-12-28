"""add a slide deck to projects

Revision ID: 0004_project_slides
Revises: 0003_order_highlights
"""

from alembic import op
import sqlalchemy as sa


revision = "0004_project_slides"
down_revision = "0003_order_highlights"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("projects", sa.Column("slides_path", sa.String(500)))


def downgrade() -> None:
    with op.batch_alter_table("projects") as batch:
        batch.drop_column("slides_path")
