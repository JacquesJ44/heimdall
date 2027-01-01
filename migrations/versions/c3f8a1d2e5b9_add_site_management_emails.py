"""Add management_emails to sites for bulk email copies."""

from alembic import op


revision = "c3f8a1d2e5b9"
down_revision = "b7c2d9e4f1a3"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("ALTER TABLE `sites` ADD COLUMN `management_emails` text DEFAULT NULL")


def downgrade():
    op.execute("ALTER TABLE `sites` DROP COLUMN `management_emails`")
