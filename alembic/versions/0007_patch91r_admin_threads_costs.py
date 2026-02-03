"""patch91r: core agents in admin, thread rename, file delete, costs

Revision ID: 0007_patch91r
Revises: 0006_patch85_intent_and_message_agent
Create Date: 2026-02-02
"""
from alembic import op
import sqlalchemy as sa

revision = '0007_patch91r'
down_revision = '0006_patch85_intent_and_message_agent'
branch_labels = None
depends_on = None


def upgrade():
    # agents.is_system
    with op.batch_alter_table('agents') as batch:
        batch.add_column(sa.Column('is_system', sa.Boolean(), nullable=False, server_default=sa.text('false')))

    # messages.user_id + user_name
    with op.batch_alter_table('messages') as batch:
        batch.add_column(sa.Column('user_id', sa.String(), nullable=True))
        batch.add_column(sa.Column('user_name', sa.String(), nullable=True))

    # files.deleted_at
    with op.batch_alter_table('files') as batch:
        batch.add_column(sa.Column('deleted_at', sa.BigInteger(), nullable=True))
        batch.create_index('ix_files_deleted_at', ['deleted_at'])

    # cost_events
    op.create_table(
        'cost_events',
        sa.Column('id', sa.String(), primary_key=True),
        sa.Column('org_slug', sa.String(), nullable=False, index=True),
        sa.Column('thread_id', sa.String(), nullable=True, index=True),
        sa.Column('message_id', sa.String(), nullable=True, index=True),
        sa.Column('agent_id', sa.String(), nullable=True, index=True),
        sa.Column('model', sa.String(), nullable=True),
        sa.Column('prompt_tokens', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('completion_tokens', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('total_tokens', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('cost_usd', sa.String(), nullable=True),
        sa.Column('created_at', sa.BigInteger(), nullable=False),
    )
    op.create_index('ix_cost_events_org_slug', 'cost_events', ['org_slug'])
    op.create_index('ix_cost_events_created_at', 'cost_events', ['created_at'])


def downgrade():
    op.drop_index('ix_cost_events_created_at', table_name='cost_events')
    op.drop_index('ix_cost_events_org_slug', table_name='cost_events')
    op.drop_table('cost_events')

    with op.batch_alter_table('files') as batch:
        batch.drop_index('ix_files_deleted_at')
        batch.drop_column('deleted_at')

    with op.batch_alter_table('messages') as batch:
        batch.drop_column('user_name')
        batch.drop_column('user_id')

    with op.batch_alter_table('agents') as batch:
        batch.drop_column('is_system')
