"""Baseline captured from the existing development MariaDB schema."""

from alembic import context, op
from sqlalchemy import inspect


revision = "af1a17775d45"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    if not context.is_offline_mode():
        inspector = inspect(op.get_bind())
        existing = set(inspector.get_table_names()) - {"alembic_version"}
        existing.update(inspector.get_view_names())
        if existing:
            raise RuntimeError(
                "The baseline requires an empty database. Compare an existing "
                "schema against the baseline before stamping it."
            )

    op.execute("""
        CREATE TABLE `users` (
          `id` int(11) NOT NULL AUTO_INCREMENT,
          `name` varchar(50) DEFAULT NULL,
          `surname` varchar(50) DEFAULT NULL,
          `email` varchar(50) DEFAULT NULL,
          `password` varchar(200) DEFAULT NULL,
          `role` varchar(20) NOT NULL DEFAULT 'client',
          `is_active` tinyint(1) DEFAULT 1,
          `created_at` datetime DEFAULT current_timestamp(),
          PRIMARY KEY (`id`),
          UNIQUE KEY `email` (`email`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci
    """)
    op.execute("""
        CREATE TABLE `sites` (
          `id` int(11) NOT NULL AUTO_INCREMENT,
          `name` varchar(50) DEFAULT NULL,
          `street` varchar(50) DEFAULT NULL,
          `suburb` varchar(50) DEFAULT NULL,
          `running_cost` decimal(10,2) NOT NULL DEFAULT 0.00,
          PRIMARY KEY (`id`),
          UNIQUE KEY `name` (`name`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci
    """)
    op.execute("""
        CREATE TABLE `products` (
          `id` int(11) NOT NULL AUTO_INCREMENT,
          `name` varchar(50) DEFAULT NULL,
          `selling_price` decimal(5,2) DEFAULT NULL,
          `cost_price` decimal(5,2) DEFAULT NULL,
          PRIMARY KEY (`id`),
          UNIQUE KEY `name` (`name`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci
    """)
    op.execute("""
        CREATE TABLE `services` (
          `id` int(11) NOT NULL AUTO_INCREMENT,
          `site_id` int(11) DEFAULT NULL,
          `unit_number` varchar(25) DEFAULT NULL,
          `onu_make` varchar(50) DEFAULT NULL,
          `onu_model` varchar(50) DEFAULT NULL,
          `onu_serial` varchar(50) DEFAULT NULL,
          `onu_number` varchar(20) DEFAULT NULL,
          `gpon_serial` varchar(50) DEFAULT NULL,
          `status` varchar(20) DEFAULT NULL,
          `light_level` varchar(10) DEFAULT NULL,
          `pppoe_un` varchar(20) DEFAULT NULL,
          `pppoe_pw` varchar(20) DEFAULT NULL,
          `ssid_24ghz` varchar(50) DEFAULT NULL,
          `password_24ghz` varchar(50) DEFAULT NULL,
          `ssid_5ghz` varchar(50) DEFAULT NULL,
          `password_5ghz` varchar(50) DEFAULT NULL,
          `customer_fullname` varchar(100) DEFAULT NULL,
          `contact_number` varchar(50) DEFAULT NULL,
          `email` varchar(100) DEFAULT NULL,
          `debit_order_status` varchar(50) DEFAULT NULL,
          `fluent_living` tinyint(1) DEFAULT NULL,
          `product_id` int(11) DEFAULT NULL,
          `activation_date` date DEFAULT NULL,
          `comments` varchar(255) DEFAULT NULL,
          PRIMARY KEY (`id`),
          KEY `product_id` (`product_id`),
          KEY `site_id` (`site_id`),
          CONSTRAINT `services_ibfk_1` FOREIGN KEY (`product_id`) REFERENCES `products` (`id`),
          CONSTRAINT `services_ibfk_2` FOREIGN KEY (`site_id`) REFERENCES `sites` (`id`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci
    """)
    op.execute("""
        CREATE TABLE `client_site_access` (
          `user_id` int(11) NOT NULL,
          `site_id` int(11) NOT NULL,
          PRIMARY KEY (`user_id`,`site_id`),
          KEY `site_id` (`site_id`),
          CONSTRAINT `client_site_access_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`),
          CONSTRAINT `client_site_access_ibfk_2` FOREIGN KEY (`site_id`) REFERENCES `sites` (`id`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci
    """)
    op.execute("""
        CREATE TABLE `bulk_emails` (
          `id` int(11) NOT NULL AUTO_INCREMENT,
          `site_id` int(11) NOT NULL,
          `subject` varchar(255) NOT NULL,
          `body` text NOT NULL,
          `sent_by` int(11) DEFAULT NULL,
          `sent_at` timestamp NULL DEFAULT current_timestamp(),
          PRIMARY KEY (`id`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci
    """)
    op.execute("""
        CREATE TABLE `user_logs` (
          `id` int(11) NOT NULL AUTO_INCREMENT,
          `user_id` varchar(150) NOT NULL,
          `action` varchar(255) NOT NULL,
          `target_table` varchar(100) DEFAULT NULL,
          `target_id` int(11) DEFAULT NULL,
          `ip_address` varchar(45) DEFAULT NULL,
          `user_agent` text DEFAULT NULL,
          `timestamp` datetime DEFAULT current_timestamp(),
          `details` text DEFAULT NULL,
          PRIMARY KEY (`id`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci
    """)


def downgrade():
    raise RuntimeError("The initial schema cannot be downgraded automatically.")
