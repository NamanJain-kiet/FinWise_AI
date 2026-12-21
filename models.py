from datetime import date, datetime
from sqlalchemy import Column, Integer, Float, String, Date, DateTime, ForeignKey, UniqueConstraint, Boolean, Text, Enum as SQLEnum
from sqlalchemy.orm import declarative_base, relationship
import enum


Base = declarative_base()


class AccountType(enum.Enum):
    PARENT = "parent"
    CHILD = "child"
    # Standalone adult (18+): full personal finance, no parent–child workflow
    INDIVIDUAL = "individual"


class ApprovalStatus(enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    DENIED = "denied"


class TransactionStatus(enum.Enum):
    COMPLETED = "completed"
    PENDING_APPROVAL = "pending_approval"
    REJECTED = "rejected"


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, nullable=False)
    full_name = Column(String(255), nullable=True)
    # Optional display name for in-app greetings (legal/full name remains full_name).
    nickname = Column(String(64), nullable=True)
    gender = Column(String(20), nullable=True)  # female | male | other (optional)
    password_hash = Column(String(255), nullable=False)
    budget_monthly = Column(Float, nullable=True)
    age = Column(Integer, nullable=True)
    account_type = Column(SQLEnum(AccountType), nullable=False, default=AccountType.PARENT)
    role = Column(String(20), nullable=False, default="user")  # user | parent | admin
    is_active = Column(Boolean, nullable=False, default=True)
    last_login_at = Column(DateTime, nullable=True)
    parent_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # For child accounts
    two_factor_enabled = Column(Boolean, default=False)
    two_factor_secret = Column(String(255), nullable=True)
    # Login step-2 (email OTP) — hashed, time-limited
    login_otp_hash = Column(String(255), nullable=True)
    login_otp_expires_at = Column(DateTime, nullable=True)
    login_otp_attempts = Column(Integer, nullable=False, default=0)
    # UPI VPA link verification OTP (hashed)
    upi_link_otp_hash = Column(String(255), nullable=True)
    upi_link_otp_expires_at = Column(DateTime, nullable=True)
    upi_link_otp_attempts = Column(Integer, nullable=False, default=0)
    # UPI mobile link verification OTP (hashed)
    upi_mobile_otp_hash = Column(String(255), nullable=True)
    upi_mobile_otp_expires_at = Column(DateTime, nullable=True)
    upi_mobile_otp_attempts = Column(Integer, nullable=False, default=0)
    preferred_currency = Column(String(10), default="INR")
    theme_mode = Column(String(10), default="light")  # light/dark
    language = Column(String(10), default="en")
    profile_picture = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    # Linked UPI (stored encrypted + masked display; verify flag after simulated OTP)
    upi_id_encrypted = Column(Text, nullable=True)
    upi_id_masked = Column(String(120), nullable=True)
    upi_verified = Column(Boolean, default=False, nullable=False)
    # UPI-linked mobile (encrypted); verified via SMS OTP through Twilio/MSG91/etc.
    upi_mobile_encrypted = Column(Text, nullable=True)
    upi_mobile_masked = Column(String(32), nullable=True)
    upi_mobile_verified = Column(Boolean, default=False, nullable=False)
    # Simulated app UPI PIN (4-digit) — hashed; optional until user sets it
    upi_pin_hash = Column(String(255), nullable=True)

    # Relationships
    transactions = relationship("Transaction", back_populates="user", cascade="all, delete-orphan", foreign_keys="Transaction.user_id")
    categories = relationship("Category", back_populates="user", cascade="all, delete-orphan")
    bank_accounts = relationship("BankAccount", back_populates="user", cascade="all, delete-orphan")
    children = relationship("User", backref="parent", remote_side=[id], foreign_keys=[parent_id])
    approval_requests = relationship("ApprovalRequest", back_populates="child_user", foreign_keys="ApprovalRequest.child_id")
    parent_approvals = relationship("ApprovalRequest", back_populates="parent_user", foreign_keys="ApprovalRequest.parent_id")
    audit_logs = relationship("AuditLog", back_populates="user", cascade="all, delete-orphan")
    sessions = relationship("UserSession", back_populates="user", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")
    saving_goals = relationship("SavingGoal", back_populates="user", cascade="all, delete-orphan")

    @property
    def is_2fa_enabled(self) -> bool:
        return bool(self.two_factor_enabled)

    @property
    def totp_secret(self) -> str | None:
        return self.two_factor_secret


class Category(Base):
    __tablename__ = "categories"
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    type = Column(String(20), nullable=False)  # 'income' or 'expense'
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    user = relationship("User", back_populates="categories")
    transactions = relationship("Transaction", back_populates="category", cascade="all, delete-orphan")
    __table_args__ = (UniqueConstraint("user_id", "name", name="uq_user_category"),)


class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True)
    date = Column(Date, nullable=False, default=date.today)
    amount = Column(Float, nullable=False)
    description = Column(String(255), nullable=True)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(SQLEnum(TransactionStatus), default=TransactionStatus.COMPLETED)
    
    # Location and merchant tracking
    location_lat = Column(Float, nullable=True)
    location_lng = Column(Float, nullable=True)
    location_address = Column(String(500), nullable=True)
    merchant_name = Column(String(255), nullable=True)
    transaction_time = Column(DateTime, default=datetime.utcnow)
    
    # Currency conversion
    original_currency = Column(String(10), default="INR")
    original_amount = Column(Float, nullable=True)
    # Manual vs UPI tracking (backward compatible: payment_method defaults to manual)
    payment_method = Column(String(20), nullable=False, default="manual")  # manual | upi
    upi_id = Column(String(120), nullable=True)  # masked payee UPI for this txn
    receiver_name = Column(String(255), nullable=True)
    upi_payment_status = Column(String(20), nullable=True)  # success | failed | pending (UPI settlement)
    bank_account_id = Column(Integer, ForeignKey("bank_accounts.id"), nullable=True)
    upi_txn_reference = Column(String(64), nullable=True)
    counterparty_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    # Relationships
    category = relationship("Category", back_populates="transactions")
    user = relationship("User", back_populates="transactions", foreign_keys=[user_id])
    bank_account = relationship("BankAccount", foreign_keys=[bank_account_id])
    approval_request = relationship("ApprovalRequest", back_populates="transaction", uselist=False)


class BankAccount(Base):
    __tablename__ = "bank_accounts"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    bank_name = Column(String(255), nullable=False)
    account_number_encrypted = Column(Text, nullable=False)  # Encrypted account number
    account_number_masked = Column(String(50), nullable=False)  # Display: ****3241
    account_type = Column(String(50), nullable=True)  # savings/checking/credit
    balance = Column(Float, default=0.0)
    currency = Column(String(10), default="INR")
    is_active = Column(Boolean, default=True)
    last_synced = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    ifsc_code = Column(String(20), nullable=True)
    account_holder_name = Column(String(255), nullable=True)
    spft_upi_vpa = Column(String(120), nullable=True)
    is_primary = Column(Boolean, default=False, nullable=False)
    link_verified = Column(Boolean, default=True, nullable=False)
    # Mobile registered with this bank for UPI (optional; encrypted at rest, masked in UI)
    linked_mobile_encrypted = Column(Text, nullable=True)
    linked_mobile_masked = Column(String(32), nullable=True)

    user = relationship("User", back_populates="bank_accounts")


class ApprovalRequest(Base):
    __tablename__ = "approval_requests"
    id = Column(Integer, primary_key=True)
    transaction_id = Column(Integer, ForeignKey("transactions.id"), nullable=True)
    child_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    parent_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    amount = Column(Float, nullable=False)
    description = Column(String(500), nullable=True)
    status = Column(SQLEnum(ApprovalStatus), default=ApprovalStatus.PENDING)
    requested_at = Column(DateTime, default=datetime.utcnow)
    responded_at = Column(DateTime, nullable=True)
    parent_notes = Column(Text, nullable=True)
    # JSON blob for UPI extras (payee UPI, note, category_id, deep link) when approval completes execution
    metadata_json = Column(Text, nullable=True)
    
    transaction = relationship("Transaction", back_populates="approval_request")
    child_user = relationship("User", back_populates="approval_requests", foreign_keys=[child_id])
    parent_user = relationship("User", back_populates="parent_approvals", foreign_keys=[parent_id])


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    action = Column(String(100), nullable=False)  # login, transaction_create, approval_request, etc.
    resource_type = Column(String(50), nullable=True)  # transaction, bank_account, etc.
    resource_id = Column(Integer, nullable=True)
    details = Column(Text, nullable=True)
    ip_address = Column(String(50), nullable=True)
    user_agent = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="audit_logs")


class ChildLocationPing(Base):
    """Last client-reported browser location permission for a child account (parent activity view)."""

    __tablename__ = "child_location_pings"

    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    # on = geolocation succeeded; denied = permission denied / off; unavailable = timeout etc.
    status = Column(String(20), nullable=False, default="unknown")
    updated_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    user = relationship("User", backref="location_ping", uselist=False)


class UserSession(Base):
    __tablename__ = "user_sessions"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    session_token = Column(String(255), unique=True, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    ip_address = Column(String(50), nullable=True)
    user_agent = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="sessions")


class ExchangeRate(Base):
    __tablename__ = "exchange_rates"
    id = Column(Integer, primary_key=True)
    base_currency = Column(String(10), nullable=False)
    target_currency = Column(String(10), nullable=False)
    rate = Column(Float, nullable=False)
    fetched_at = Column(DateTime, default=datetime.utcnow)
    __table_args__ = (UniqueConstraint("base_currency", "target_currency", name="uq_currency_pair"),)


class Notification(Base):
    """In-app notifications (UPI, approvals, etc.)."""
    __tablename__ = "notifications"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(200), nullable=False)
    body = Column(Text, nullable=True)
    category = Column(String(50), nullable=True)  # upi, approval, system
    is_read = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="notifications")


class SavingGoal(Base):
    """Monthly (or custom range) saving target — progress = net income minus expenses in period."""
    __tablename__ = "saving_goals"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    target_amount = Column(Float, nullable=False)
    saved_amount = Column(Float, nullable=False, default=0.0)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    status = Column(String(20), nullable=False, default="active")  # active | completed | cancelled
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="saving_goals")
