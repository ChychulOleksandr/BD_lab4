from alembic import op
import sqlalchemy as sa

revision = "001_v1_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "weather_records",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("country", sa.String(length=100), nullable=False),
        sa.Column("location_name", sa.String(length=150), nullable=False),
        sa.Column("wind_degree", sa.Integer(), nullable=False),
        sa.Column("wind_kph", sa.Float(), nullable=False),
        sa.Column(
            "wind_direction",
            sa.Enum(
                "N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
                "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW",
                name="wind_direction_enum",
            ),
            nullable=False,
        ),
        sa.Column("last_updated", sa.Date(), nullable=False),
        sa.Column("sunrise", sa.Time(), nullable=False),
        sa.Column("air_quality_carbon_monoxide", sa.Float(), nullable=False),
        sa.Column("air_quality_ozone", sa.Float(), nullable=False),
        sa.Column("air_quality_nitrogen_dioxide", sa.Float(), nullable=False),
        sa.Column("air_quality_sulphur_dioxide", sa.Float(), nullable=False),
        sa.Column("air_quality_pm2_5", sa.Float(), nullable=False),
        sa.Column("air_quality_pm10", sa.Float(), nullable=False),
        sa.Column("air_quality_us_epa_index", sa.Integer(), nullable=False),
        sa.Column("air_quality_gb_defra_index", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_weather_records_country", "weather_records", ["country"])
    op.create_index("ix_weather_records_last_updated", "weather_records", ["last_updated"])


def downgrade() -> None:
    op.drop_index("ix_weather_records_last_updated", table_name="weather_records")
    op.drop_index("ix_weather_records_country", table_name="weather_records")
    op.drop_table("weather_records")