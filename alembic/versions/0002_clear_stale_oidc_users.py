"""clear stale oidc users

Revision ID: 0002_clear_stale_oidc_users
Revises: 0001_postgres_initial
Create Date: 2026-05-21

OIDC UIDs and Firebase UIDs are different formats. Any existing user rows
will have wrong oidc_id values after the auth switch, so we clear all user
data to start fresh. FK-ordered deletes avoid constraint violations.
"""
from alembic import op

revision = "0002_clear_stale_oidc_users"
down_revision = "0001_postgres_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Delete in FK dependency order (children first)
    op.execute("DELETE FROM ai_analyses")
    op.execute("DELETE FROM transcriptions")
    op.execute("DELETE FROM sessions")
    op.execute("DELETE FROM project")
    op.execute("DELETE FROM users")


def downgrade() -> None:
    pass  # data loss — cannot be reversed
