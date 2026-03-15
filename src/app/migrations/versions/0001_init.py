"""Initial schema

Revision ID: 0001_init
Revises:
Create Date: 2026-02-08
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0001_init"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "user_profiles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=120), nullable=True),
        sa.Column("age", sa.Integer(), nullable=True),
        sa.Column("activity_level", sa.String(length=50), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_table(
        "goal_plans",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("calories_target", sa.Float(), nullable=False),
        sa.Column("protein_target_g", sa.Float(), nullable=False),
        sa.Column("carbs_target_g", sa.Float(), nullable=False),
        sa.Column("fat_target_g", sa.Float(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_goal_plans_is_active", "goal_plans", ["is_active"], unique=False)
    op.create_table(
        "meal_entries",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=True),
        sa.Column("meal_label", sa.String(length=30), nullable=True),
        sa.Column("text", sa.Text(), nullable=True),
        sa.Column("image_path", sa.String(length=255), nullable=True),
        sa.Column("status", sa.String(length=30), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_meal_entries_timestamp", "meal_entries", ["timestamp"], unique=False)
    op.create_index("ix_meal_entries_status", "meal_entries", ["status"], unique=False)
    op.create_table(
        "meal_estimates",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("meal_id", sa.Integer(), sa.ForeignKey("meal_entries.id"), nullable=False),
        sa.Column("payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("confidence", sa.String(length=20), nullable=True),
        sa.Column("explanation", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("meal_id"),
    )
    op.create_index("ix_meal_estimates_meal_id", "meal_estimates", ["meal_id"], unique=False)
    op.create_table(
        "meal_revisions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("meal_id", sa.Integer(), sa.ForeignKey("meal_entries.id"), nullable=False),
        sa.Column("payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_meal_revisions_meal_id", "meal_revisions", ["meal_id"], unique=False)
    op.create_table(
        "workout_entries",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=True),
        sa.Column("workout_type", sa.String(length=80), nullable=True),
        sa.Column("duration_minutes", sa.Integer(), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
    )
    op.create_index("ix_workout_entries_timestamp", "workout_entries", ["timestamp"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_workout_entries_timestamp", table_name="workout_entries")
    op.drop_table("workout_entries")
    op.drop_index("ix_meal_revisions_meal_id", table_name="meal_revisions")
    op.drop_table("meal_revisions")
    op.drop_index("ix_meal_estimates_meal_id", table_name="meal_estimates")
    op.drop_table("meal_estimates")
    op.drop_index("ix_meal_entries_status", table_name="meal_entries")
    op.drop_index("ix_meal_entries_timestamp", table_name="meal_entries")
    op.drop_table("meal_entries")
    op.drop_index("ix_goal_plans_is_active", table_name="goal_plans")
    op.drop_table("goal_plans")
    op.drop_table("user_profiles")
