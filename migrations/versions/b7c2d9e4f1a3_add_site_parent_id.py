"""Add parent_id to sites and move the hardcoded site groups into it."""

from alembic import op


revision = "b7c2d9e4f1a3"
down_revision = "af1a17775d45"
branch_labels = None
depends_on = None

# Previously hardcoded in the /api/parent-sites route
SITE_GROUPS = {
    "4 on O": ["343 on B", "146 on M"],
    "6 on N": ["100 on M"],
}


def upgrade():
    op.execute("""
        ALTER TABLE `sites`
          ADD COLUMN `parent_id` int(11) DEFAULT NULL,
          ADD KEY `parent_id` (`parent_id`),
          ADD CONSTRAINT `sites_parent_fk` FOREIGN KEY (`parent_id`) REFERENCES `sites` (`id`)
    """)

    # Sites that don't exist in this database are simply not matched
    for parent, children in SITE_GROUPS.items():
        for child in children:
            op.execute(
                "UPDATE `sites` AS child JOIN `sites` AS parent "
                f"ON parent.name = '{parent}' "
                f"SET child.parent_id = parent.id WHERE child.name = '{child}'"
            )


def downgrade():
    op.execute("""
        ALTER TABLE `sites`
          DROP FOREIGN KEY `sites_parent_fk`,
          DROP KEY `parent_id`,
          DROP COLUMN `parent_id`
    """)
