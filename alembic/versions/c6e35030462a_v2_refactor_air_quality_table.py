from alembic import op
import sqlalchemy as sa

revision = "002_v2_refactor_aq"
down_revision = "001_v1_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1. Створюємо нову таблицю air_quality
    op.create_table(
        "air_quality",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("weather_id", sa.Integer(), nullable=False),
        sa.Column("air_quality_carbon_monoxide", sa.Float(), nullable=False),
        sa.Column("air_quality_ozone", sa.Float(), nullable=False),
        sa.Column("air_quality_nitrogen_dioxide", sa.Float(), nullable=False),
        sa.Column("air_quality_sulphur_dioxide", sa.Float(), nullable=False),
        sa.Column("air_quality_pm2_5", sa.Float(), nullable=False),
        sa.Column("air_quality_pm10", sa.Float(), nullable=False),
        sa.Column("air_quality_us_epa_index", sa.Integer(), nullable=False),
        sa.Column("air_quality_gb_defra_index", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["weather_id"], ["weather_records.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("weather_id"),
    )

    # 2. Переносимо всі існуючі дані без втрат
    op.execute("""
        INSERT INTO air_quality (
            weather_id, air_quality_carbon_monoxide, air_quality_ozone,
            air_quality_nitrogen_dioxide, air_quality_sulphur_dioxide,
            air_quality_pm2_5, air_quality_pm10,
            air_quality_us_epa_index, air_quality_gb_defra_index
        )
        SELECT
            id, air_quality_carbon_monoxide, air_quality_ozone,
            air_quality_nitrogen_dioxide, air_quality_sulphur_dioxide,
            air_quality_pm2_5, air_quality_pm10,
            air_quality_us_epa_index, air_quality_gb_defra_index
        FROM weather_records;
    """)

    # 3. Видаляємо перенесені колонки зі старої таблиці
    for col in [
        "air_quality_carbon_monoxide",
        "air_quality_ozone",
        "air_quality_nitrogen_dioxide",
        "air_quality_sulphur_dioxide",
        "air_quality_pm2_5",
        "air_quality_pm10",
        "air_quality_us_epa_index",
        "air_quality_gb_defra_index",
    ]:
        op.drop_column("weather_records", col)


def downgrade() -> None:
    op.add_column("weather_records", sa.Column("air_quality_carbon_monoxide", sa.Float(), nullable=True))
    op.add_column("weather_records", sa.Column("air_quality_ozone", sa.Float(), nullable=True))
    op.add_column("weather_records", sa.Column("air_quality_nitrogen_dioxide", sa.Float(), nullable=True))
    op.add_column("weather_records", sa.Column("air_quality_sulphur_dioxide", sa.Float(), nullable=True))
    op.add_column("weather_records", sa.Column("air_quality_pm2_5", sa.Float(), nullable=True))
    op.add_column("weather_records", sa.Column("air_quality_pm10", sa.Float(), nullable=True))
    op.add_column("weather_records", sa.Column("air_quality_us_epa_index", sa.Integer(), nullable=True))
    op.add_column("weather_records", sa.Column("air_quality_gb_defra_index", sa.Integer(), nullable=True))

    dialect = op.get_bind().dialect.name
    if dialect == "mysql":
        op.execute("""
            UPDATE weather_records w
            JOIN air_quality a ON a.weather_id = w.id
            SET w.air_quality_carbon_monoxide = a.air_quality_carbon_monoxide,
                w.air_quality_ozone = a.air_quality_ozone,
                w.air_quality_nitrogen_dioxide = a.air_quality_nitrogen_dioxide,
                w.air_quality_sulphur_dioxide = a.air_quality_sulphur_dioxide,
                w.air_quality_pm2_5 = a.air_quality_pm2_5,
                w.air_quality_pm10 = a.air_quality_pm10,
                w.air_quality_us_epa_index = a.air_quality_us_epa_index,
                w.air_quality_gb_defra_index = a.air_quality_gb_defra_index;
        """)
    else:
        op.execute("""
            UPDATE weather_records w
            SET air_quality_carbon_monoxide = a.air_quality_carbon_monoxide,
                air_quality_ozone = a.air_quality_ozone,
                air_quality_nitrogen_dioxide = a.air_quality_nitrogen_dioxide,
                air_quality_sulphur_dioxide = a.air_quality_sulphur_dioxide,
                air_quality_pm2_5 = a.air_quality_pm2_5,
                air_quality_pm10 = a.air_quality_pm10,
                air_quality_us_epa_index = a.air_quality_us_epa_index,
                air_quality_gb_defra_index = a.air_quality_gb_defra_index
            FROM air_quality a
            WHERE a.weather_id = w.id;
        """)

    op.drop_table("air_quality")