"""postgres initial

Revision ID: 0001_postgres_initial
Revises:
Create Date: 2026-05-15
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0001_postgres_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("user_id", sa.String(26), primary_key=True),
        sa.Column("full_name", sa.String(100), nullable=False, unique=True),
        sa.Column("oidc_id", sa.String(255), nullable=False, unique=True),
        sa.Column("updated_at", sa.DateTime(timezone=True),
                  server_default=sa.text("NOW()"), nullable=False),
    )
    op.create_table(
        "project",
        sa.Column("project_id", sa.String(26), primary_key=True),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("creator_user_id", sa.String(26),
                  sa.ForeignKey("users.user_id"), nullable=False),
        sa.Column("incident_id", sa.String(255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True),
                  server_default=sa.text("NOW()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True),
                  server_default=sa.text("NOW()"), nullable=False),
    )
    op.create_table(
        "sessions",
        sa.Column("session_id", sa.String(26), primary_key=True),
        sa.Column("project_id", sa.String(26),
                  sa.ForeignKey("project.project_id"), nullable=False),
        sa.Column("user_id", sa.String(26),
                  sa.ForeignKey("users.user_id"), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True),
                  server_default=sa.text("NOW()"), nullable=False),
        sa.Column("ended_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_table(
        "transcriptions",
        sa.Column("transcription_id", sa.String(26), primary_key=True),
        sa.Column("project_id", sa.String(26),
                  sa.ForeignKey("project.project_id"), nullable=False),
        sa.Column("session_id", sa.String(26), nullable=False),
        sa.Column("user_id", sa.String(26),
                  sa.ForeignKey("users.user_id"), nullable=False),
        sa.Column("text_output", sa.Text(), nullable=True),
        sa.Column("speaker", sa.String(100), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True),
                  server_default=sa.text("NOW()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True),
                  server_default=sa.text("NOW()"), nullable=False),
        # Full-text search column — maintained by trigger below
        sa.Column("text_output_tsv", postgresql.TSVECTOR, nullable=True),
    )
    op.create_index(
        "ix_transcriptions_text_output_tsv", "transcriptions",
        ["text_output_tsv"], postgresql_using="gin",
    )
    op.create_table(
        "ai_analyses",
        sa.Column("analysis_id", sa.String(26), primary_key=True),
        sa.Column("project_id", sa.String(26),
                  sa.ForeignKey("project.project_id"), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("text_tsv", postgresql.TSVECTOR, nullable=True),
        sa.Column("category_code", sa.String(1), nullable=False),
        sa.Column("span", sa.Text(), nullable=True),
        sa.Column("transcript_span_id", sa.String(26),
                  sa.ForeignKey("transcriptions.transcription_id"), nullable=True),
        sa.Column("transcript_context_start", sa.String(26),
                  sa.ForeignKey("transcriptions.transcription_id"), nullable=False),
        sa.Column("transcript_context_end", sa.String(26),
                  sa.ForeignKey("transcriptions.transcription_id"), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("tag", sa.String(50), nullable=True),
        sa.Column("time_tag_changed", sa.DateTime(timezone=True), nullable=True),
        sa.Column("was_asked", sa.Boolean(), nullable=True),
        sa.Column("asked_at_transcript_id", sa.String(26),
                  sa.ForeignKey("transcriptions.transcription_id"), nullable=True),
        sa.Column("asked_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index(
        "ix_ai_analyses_text_tsv", "ai_analyses",
        ["text_tsv"], postgresql_using="gin",
    )

    # Triggers to maintain tsvector columns automatically
    op.execute("""
        CREATE OR REPLACE FUNCTION transcriptions_tsv_trigger() RETURNS trigger AS $$
        BEGIN
            NEW.text_output_tsv :=
                to_tsvector('english', COALESCE(NEW.text_output, ''));
            RETURN NEW;
        END
        $$ LANGUAGE plpgsql;
    """)
    op.execute("""
        CREATE TRIGGER transcriptions_tsv_update
        BEFORE INSERT OR UPDATE ON transcriptions
        FOR EACH ROW EXECUTE FUNCTION transcriptions_tsv_trigger();
    """)
    op.execute("""
        CREATE OR REPLACE FUNCTION ai_analyses_tsv_trigger() RETURNS trigger AS $$
        BEGIN
            NEW.text_tsv := to_tsvector('english', COALESCE(NEW.text, ''));
            RETURN NEW;
        END
        $$ LANGUAGE plpgsql;
    """)
    op.execute("""
        CREATE TRIGGER ai_analyses_tsv_update
        BEFORE INSERT OR UPDATE ON ai_analyses
        FOR EACH ROW EXECUTE FUNCTION ai_analyses_tsv_trigger();
    """)


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS ai_analyses_tsv_update ON ai_analyses")
    op.execute("DROP TRIGGER IF EXISTS transcriptions_tsv_update ON transcriptions")
    op.execute("DROP FUNCTION IF EXISTS ai_analyses_tsv_trigger")
    op.execute("DROP FUNCTION IF EXISTS transcriptions_tsv_trigger")
    op.drop_table("ai_analyses")
    op.drop_table("transcriptions")
    op.drop_table("sessions")
    op.drop_table("project")
    op.drop_table("users")
