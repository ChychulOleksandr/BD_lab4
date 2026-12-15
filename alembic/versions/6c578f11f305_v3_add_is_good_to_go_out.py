from alembic import op
import sqlalchemy as sa

revision = "003_v3_walk_bool"
down_revision = "002_v2_refactor_aq"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Етап 1: Додаємо колонку як nullable=True без дефолтного значення
    op.add_column("air_quality", sa.Column("is_good_to_go_out", sa.Boolean(), nullable=True))

    # Етап 2: Заповнюємо існуючі записи за формулою
    op.execute("""
        UPDATE air_quality
        SET is_good_to_go_out = CASE
            WHEN air_quality_us_epa_index <= 2
                 AND air_quality_pm2_5 <= 35.0
                 AND air_quality_pm10 <= 50.0
                 AND air_quality_carbon_monoxide <= 4000.0
            THEN TRUE
            ELSE FALSE
        END;
    """)

    # Етап 3: Встановлюємо обмеження NOT NULL (existing_type потрібен для сумісності з MySQL)
    op.alter_column(
        "air_quality",
        "is_good_to_go_out",
        existing_type=sa.Boolean(),
        nullable=False,
    )


def downgrade() -> None:
    op.drop_column("air_quality", "is_good_to_go_out")