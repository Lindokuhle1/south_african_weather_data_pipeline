
from alembic import op
import sqlalchemy as sa


revision = "001_add_ingestion_duration"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "ingestion_logs",
        sa.Column(
            "duration_seconds",
            sa.Numeric(12, 3),
            nullable=True,
        ),
    )


def downgrade():
    op.drop_column(
        "ingestion_logs",
        "duration_seconds",
    )
