
"""add users and link ownership

Revision ID: 8306265d7f75
Revises:
"""

from datetime import datetime, timezone

from alembic import op
import sqlalchemy as sa


revision = "8306265d7f75"
down_revision = None
branch_labels = None
depends_on = None


LEGACY_USER_ID = "00000000-0000-4000-8000-000000000001"


def upgrade() -> None:
    # 1. Create users table.
    op.create_table(
        "users",
        sa.Column("id", sa.String(36), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("email", sa.String(254), nullable=False),
        sa.Column("password_hash", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )

    # 2. Create the legacy owner.
    op.bulk_insert(
        sa.table(
            "users",
            sa.column("id", sa.String),
            sa.column("name", sa.String),
            sa.column("email", sa.String),
            sa.column("password_hash", sa.String),
            sa.column("created_at", sa.DateTime),
        ),
        [
            {
                "id": LEGACY_USER_ID,
                "name": "Legacy Owner",
                "email": "legacy-owner@internal.invalid",
                "password_hash": "!",
                "created_at": datetime.now(timezone.utc).replace(tzinfo=None),
            }
        ],
    )

    # 3. Add user_id as nullable initially.
    with op.batch_alter_table("links") as batch_op:
        batch_op.add_column(
            sa.Column("user_id", sa.String(36), nullable=True)
        )
        batch_op.create_foreign_key(
            "fk_links_user_id_users",
            "users",
            ["user_id"],
            ["id"],
        )

    # 4. Assign all existing links to the legacy owner.
    op.execute(
        sa.text(
            "UPDATE links SET user_id = :owner_id"
        ).bindparams(owner_id=LEGACY_USER_ID)
    )

    # 5. Enforce non-nullability after backfilling.
    with op.batch_alter_table("links") as batch_op:
        batch_op.alter_column(
            "user_id",
            existing_type=sa.String(36),
            nullable=False,
        )


def downgrade() -> None:
    with op.batch_alter_table("links") as batch_op:
        batch_op.drop_constraint(
            "fk_links_user_id_users",
            type_="foreignkey",
        )
        batch_op.drop_column("user_id")

    op.drop_table("users")
