"""add project order, home sections and before/after highlights

Revision ID: 0003_order_highlights
Revises: 0002_project_category
"""

from alembic import op
import sqlalchemy as sa


revision = "0003_order_highlights"
down_revision = "0002_project_category"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("projects", sa.Column("sort_order", sa.Integer(), nullable=False, server_default="1000"))
    op.add_column("projects", sa.Column("home_section", sa.String(100)))
    op.create_table(
        "project_highlights",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("before_image_url", sa.String(500)),
        sa.Column("before_alt", sa.String(500)),
        sa.Column("after_image_url", sa.String(500)),
        sa.Column("after_alt", sa.String(500)),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
    )


def downgrade() -> None:
    op.drop_table("project_highlights")
    with op.batch_alter_table("projects") as batch:
        batch.drop_column("home_section")
        batch.drop_column("sort_order")
