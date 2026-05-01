"""Initial migration - create transactions table

Revision ID: 001
Revises: 
Create Date: 2026-05-01 10:00:00

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
import uuid

# revision identifiers
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create transactions table with all necessary indexes."""
    
    # Create event_type enum
    op.execute("""
        CREATE TYPE eventtype AS ENUM (
            'normal', 'void', 'discount', 'line_void', 
            'manual_discount', 'no_sale'
        )
    """)
    
    # Create transaction_status enum
    op.execute("""
        CREATE TYPE transactionstatus AS ENUM (
            'pending', 'processed', 'completed', 'failed'
        )
    """)
    
    # Create transactions table
    op.create_table(
        'transactions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column('transaction_id', sa.String(255), nullable=False, unique=True),
        sa.Column('store_id', sa.String(100), nullable=False),
        sa.Column('register_id', sa.String(100), nullable=True),
        sa.Column('terminal_id', sa.String(100), nullable=False),
        sa.Column('timestamp', sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column('event_type', sa.Enum('normal', 'void', 'discount', 'line_void', 'manual_discount', 'no_sale', name='eventtype'), nullable=False),
        sa.Column('status', sa.Enum('pending', 'processed', 'completed', 'failed', name='transactionstatus'), nullable=False),
        sa.Column('metadata', postgresql.JSONB, nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.func.now(), onupdate=sa.func.now())
    )
    
    # Create indexes
    op.create_index('ix_transactions_id', 'transactions', ['id'])
    op.create_index('ix_transactions_transaction_id', 'transactions', ['transaction_id'])
    op.create_index('ix_transactions_store_id', 'transactions', ['store_id'])
    op.create_index('ix_transactions_register_id', 'transactions', ['register_id'])
    op.create_index('ix_transactions_timestamp', 'transactions', ['timestamp'])
    op.create_index('ix_transactions_status', 'transactions', ['status'])
    op.create_index('ix_transactions_created_at', 'transactions', ['created_at'])
    
    # Composite indexes for common queries
    op.create_index('idx_store_timestamp', 'transactions', ['store_id', 'timestamp'])
    op.create_index('idx_register_timestamp', 'transactions', ['register_id', 'timestamp'])
    op.create_index('idx_status_timestamp', 'transactions', ['status', 'timestamp'])


def downgrade() -> None:
    """Drop transactions table and enums."""
    
    # Drop indexes
    op.drop_index('idx_status_timestamp', 'transactions')
    op.drop_index('idx_register_timestamp', 'transactions')
    op.drop_index('idx_store_timestamp', 'transactions')
    op.drop_index('ix_transactions_created_at', 'transactions')
    op.drop_index('ix_transactions_status', 'transactions')
    op.drop_index('ix_transactions_timestamp', 'transactions')
    op.drop_index('ix_transactions_register_id', 'transactions')
    op.drop_index('ix_transactions_store_id', 'transactions')
    op.drop_index('ix_transactions_transaction_id', 'transactions')
    op.drop_index('ix_transactions_id', 'transactions')
    
    # Drop table
    op.drop_table('transactions')
    
    # Drop enums
    op.execute('DROP TYPE transactionstatus')
    op.execute('DROP TYPE eventtype')
