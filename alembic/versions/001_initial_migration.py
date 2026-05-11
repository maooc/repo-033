"""initial migration

Revision ID: 001
Revises: 
Create Date: 2024-01-01 00:00:00

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


userrole_enum = postgresql.ENUM('APPLICANT', 'APPROVER', 'SEAL_KEEPER', 'ADMIN', name='userrole')
applicationstatus_enum = postgresql.ENUM('PENDING', 'APPROVED', 'REJECTED', 'USED', 'CANCELLED', name='applicationstatus')
sealstatus_enum = postgresql.ENUM('ACTIVE', 'DISABLED', name='sealstatus')
approvalaction_enum = postgresql.ENUM('APPROVE', 'REJECT', name='approvalaction')


def upgrade():
    userrole_enum.create(op.get_bind(), checkfirst=True)
    applicationstatus_enum.create(op.get_bind(), checkfirst=True)
    sealstatus_enum.create(op.get_bind(), checkfirst=True)
    approvalaction_enum.create(op.get_bind(), checkfirst=True)

    op.create_table('users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('username', sa.String(length=50), nullable=False),
        sa.Column('password_hash', sa.String(length=255), nullable=False),
        sa.Column('real_name', sa.String(length=50), nullable=False),
        sa.Column('role', userrole_enum, nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_users_id'), 'users', ['id'], unique=False)
    op.create_index(op.f('ix_users_username'), 'users', ['username'], unique=True)

    op.create_table('seals',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('seal_type', sa.String(length=50), nullable=False),
        sa.Column('status', sealstatus_enum, nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_seals_id'), 'seals', ['id'], unique=False)

    op.create_table('audit_logs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.Column('action', sa.String(length=100), nullable=False),
        sa.Column('resource', sa.String(length=100), nullable=True),
        sa.Column('resource_id', sa.Integer(), nullable=True),
        sa.Column('details', sa.Text(), nullable=True),
        sa.Column('ip_address', sa.String(length=50), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_audit_logs_id'), 'audit_logs', ['id'], unique=False)

    op.create_table('seal_applications',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('applicant_id', sa.Integer(), nullable=False),
        sa.Column('seal_id', sa.Integer(), nullable=False),
        sa.Column('application_reason', sa.Text(), nullable=False),
        sa.Column('document_name', sa.String(length=255), nullable=True),
        sa.Column('requested_copies', sa.Integer(), nullable=True),
        sa.Column('status', applicationstatus_enum, nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['applicant_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['seal_id'], ['seals.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_seal_applications_id'), 'seal_applications', ['id'], unique=False)

    op.create_table('approval_records',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('application_id', sa.Integer(), nullable=False),
        sa.Column('approver_id', sa.Integer(), nullable=False),
        sa.Column('action', approvalaction_enum, nullable=False),
        sa.Column('comment', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['application_id'], ['seal_applications.id'], ),
        sa.ForeignKeyConstraint(['approver_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_approval_records_id'), 'approval_records', ['id'], unique=False)

    op.create_table('seal_usage_records',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('application_id', sa.Integer(), nullable=False),
        sa.Column('seal_keeper_id', sa.Integer(), nullable=False),
        sa.Column('actual_copies', sa.Integer(), nullable=False),
        sa.Column('file_name', sa.String(length=255), nullable=True),
        sa.Column('file_hash', sa.String(length=255), nullable=True),
        sa.Column('file_size', sa.Integer(), nullable=True),
        sa.Column('uploaded_by', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['application_id'], ['seal_applications.id'], ),
        sa.ForeignKeyConstraint(['seal_keeper_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['uploaded_by'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('application_id')
    )
    op.create_index(op.f('ix_seal_usage_records_id'), 'seal_usage_records', ['id'], unique=False)


def downgrade():
    op.drop_index(op.f('ix_seal_usage_records_id'), table_name='seal_usage_records')
    op.drop_table('seal_usage_records')
    
    op.drop_index(op.f('ix_approval_records_id'), table_name='approval_records')
    op.drop_table('approval_records')
    
    op.drop_index(op.f('ix_seal_applications_id'), table_name='seal_applications')
    op.drop_table('seal_applications')
    
    op.drop_index(op.f('ix_audit_logs_id'), table_name='audit_logs')
    op.drop_table('audit_logs')
    
    op.drop_index(op.f('ix_seals_id'), table_name='seals')
    op.drop_table('seals')
    
    op.drop_index(op.f('ix_users_username'), table_name='users')
    op.drop_index(op.f('ix_users_id'), table_name='users')
    op.drop_table('users')

    userrole_enum.drop(op.get_bind(), checkfirst=True)
    applicationstatus_enum.drop(op.get_bind(), checkfirst=True)
    sealstatus_enum.drop(op.get_bind(), checkfirst=True)
    approvalaction_enum.drop(op.get_bind(), checkfirst=True)
