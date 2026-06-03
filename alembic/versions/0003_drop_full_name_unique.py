"""drop unique constraint on users.full_name

Revision ID: 0003_drop_full_name_unique
Revises: 0002_clear_stale_oidc_users
Create Date: 2026-05-22

full_name was mistakenly marked unique in the initial migration.
Multiple users can share the same display name (e.g. "Abel Alcala"),
so the constraint must be dropped.
"""
from alembic import op

revision = "0003_drop_full_name_unique"
down_revision = "0002_clear_stale_oidc_users"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_constraint("users_full_name_key", "users", type_="unique")


def downgrade() -> None:
    op.create_unique_constraint("users_full_name_key", "users", ["full_name"])
