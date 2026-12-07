"""Initial tables

Revision ID: 0001
Revises:
Create Date: 2026-12-07 14:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '0001'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table('users',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('google_sub', sa.String(), nullable=False),
        sa.Column('email', sa.String(), nullable=False),
        sa.Column('display_name', sa.String(), nullable=False),
        sa.Column('avatar_url', sa.String(), nullable=True),
        sa.Column('xp', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('level', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('google_sub')
    )

    op.create_table('countries',
        sa.Column('cca3', sa.String(length=3), nullable=False),
        sa.Column('cca2', sa.String(length=2), nullable=False),
        sa.Column('name_en', sa.String(), nullable=False),
        sa.Column('name_es', sa.String(), nullable=False),
        sa.Column('capital_en', sa.String(), nullable=True),
        sa.Column('region', sa.String(), nullable=False),
        sa.Column('subregion', sa.String(), nullable=True),
        sa.Column('population', sa.Integer(), nullable=False),
        sa.Column('tier', sa.Integer(), nullable=False),
        sa.Column('flag_png', sa.String(), nullable=False),
        sa.PrimaryKeyConstraint('cca3')
    )

    op.create_table('duels',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('invite_code', sa.String(length=6), nullable=False),
        sa.Column('creator_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('opponent_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('mode', sa.String(), nullable=False),
        sa.Column('questions', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('status', sa.String(), nullable=False),
        sa.Column('winner_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['creator_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['opponent_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['winner_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('invite_code')
    )

    op.create_table('games',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('mode', sa.String(), nullable=False),
        sa.Column('tier', sa.Integer(), nullable=True),
        sa.Column('questions', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('answers', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('status', sa.String(), nullable=False),
        sa.Column('score', sa.Integer(), nullable=True),
        sa.Column('correct_count', sa.Integer(), nullable=True),
        sa.Column('total_ms', sa.Integer(), nullable=True),
        sa.Column('daily_date', sa.Date(), nullable=True),
        sa.Column('duel_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('rewards', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('rewards_status', sa.String(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('finished_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['duel_id'], ['duels.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id', 'daily_date', name='uq_user_daily_date')
    )
    op.create_index('ix_games_score', 'games', ['score'], unique=False)
    op.create_index('ix_games_user_finished', 'games', ['user_id', 'finished_at'], unique=False)

def downgrade():
    op.drop_index('ix_games_user_finished', table_name='games')
    op.drop_index('ix_games_score', table_name='games')
    op.drop_table('games')
    op.drop_table('duels')
    op.drop_table('countries')
    op.drop_table('users')
