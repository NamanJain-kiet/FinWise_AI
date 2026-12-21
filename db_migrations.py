"""
Lightweight SQLite migrations for FinWise_AI (add columns when missing).
PostgreSQL/other URLs skip automatic ALTER; use Alembic in production.
"""

from sqlalchemy import text, inspect


def _sqlite_columns(inspector, table: str) -> set:
    return {col["name"] for col in inspector.get_columns(table)}


def run_schema_migrations(engine) -> None:
    """Apply additive schema changes for existing databases."""
    try:
        if engine.dialect.name != "sqlite":
            return
    except Exception:
        return

    with engine.begin() as conn:
        def add_column(table: str, coldef: str):
            inspector = inspect(engine)
            if not inspector.has_table(table):
                return
            cols = _sqlite_columns(inspector, table)
            colname = coldef.split()[0].strip('"')
            if colname in cols:
                return
            conn.execute(text(f'ALTER TABLE "{table}" ADD COLUMN {coldef}'))

        # users
        add_column("users", "upi_id_encrypted TEXT")
        add_column("users", "upi_id_masked VARCHAR(120)")
        add_column("users", "upi_verified BOOLEAN DEFAULT 0")
        add_column("users", "upi_mobile_encrypted TEXT")
        add_column("users", "upi_mobile_masked VARCHAR(32)")
        add_column("users", "upi_mobile_verified BOOLEAN DEFAULT 0")
        add_column("users", "login_otp_hash VARCHAR(255)")
        add_column("users", "login_otp_expires_at DATETIME")
        add_column("users", "login_otp_attempts INTEGER DEFAULT 0")
        add_column("users", "upi_link_otp_hash VARCHAR(255)")
        add_column("users", "upi_link_otp_expires_at DATETIME")
        add_column("users", "upi_link_otp_attempts INTEGER DEFAULT 0")
        add_column("users", "upi_mobile_otp_hash VARCHAR(255)")
        add_column("users", "upi_mobile_otp_expires_at DATETIME")
        add_column("users", "upi_mobile_otp_attempts INTEGER DEFAULT 0")
        add_column("users", "gender VARCHAR(20)")
        add_column("users", "upi_pin_hash VARCHAR(255)")
        add_column("users", "nickname VARCHAR(64)")
        add_column("users", "role VARCHAR(20) DEFAULT 'user'")
        add_column("users", "is_active BOOLEAN DEFAULT 1")
        add_column("users", "last_login_at DATETIME")
        add_column("users", "profile_picture VARCHAR(500)")

        # transactions
        add_column("transactions", "bank_account_id INTEGER")
        add_column("transactions", "upi_txn_reference VARCHAR(64)")
        add_column("transactions", "counterparty_user_id INTEGER")

        # bank_accounts (multi-bank + SPFT VPA)
        add_column("bank_accounts", "ifsc_code VARCHAR(20)")
        add_column("bank_accounts", "account_holder_name VARCHAR(255)")
        add_column("bank_accounts", "spft_upi_vpa VARCHAR(120)")
        add_column("bank_accounts", "is_primary BOOLEAN DEFAULT 0")
        add_column("bank_accounts", "link_verified BOOLEAN DEFAULT 1")
        add_column("bank_accounts", "linked_mobile_encrypted TEXT")
        add_column("bank_accounts", "linked_mobile_masked VARCHAR(32)")

        add_column("transactions", "payment_method VARCHAR(20) DEFAULT 'manual'")
        add_column("transactions", "upi_id VARCHAR(120)")
        add_column("transactions", "receiver_name VARCHAR(255)")
        add_column("transactions", "upi_payment_status VARCHAR(20)")

        # approval_requests
        add_column("approval_requests", "metadata_json TEXT")

        if not inspect(engine).has_table("notifications"):
            conn.execute(
                text(
                    """
                    CREATE TABLE notifications (
                        id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL,
                        title VARCHAR(200) NOT NULL,
                        body TEXT,
                        category VARCHAR(50),
                        is_read BOOLEAN DEFAULT 0 NOT NULL,
                        created_at DATETIME,
                        FOREIGN KEY(user_id) REFERENCES users (id)
                    )
                    """
                )
            )

        if not inspect(engine).has_table("saving_goals"):
            conn.execute(
                text(
                    """
                    CREATE TABLE saving_goals (
                        id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL,
                        target_amount FLOAT NOT NULL,
                        saved_amount FLOAT DEFAULT 0 NOT NULL,
                        start_date DATE NOT NULL,
                        end_date DATE NOT NULL,
                        status VARCHAR(20) NOT NULL,
                        created_at DATETIME,
                        FOREIGN KEY(user_id) REFERENCES users (id)
                    )
                    """
                )
            )

        if not inspect(engine).has_table("child_location_pings"):
            conn.execute(
                text(
                    """
                    CREATE TABLE child_location_pings (
                        user_id INTEGER NOT NULL PRIMARY KEY,
                        status VARCHAR(20) NOT NULL DEFAULT 'unknown',
                        updated_at DATETIME NOT NULL,
                        FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
                    )
                    """
                )
            )
