"""scripted_practice task_type

Adds 'scripted_practice' to the assignments.task_type CHECK constraint
(young-learner delta D3 — the scripted repeat-after task family, flag
PEDAGOGY_ENGINE_SCRIPTED_TASKS). The constraint is NOT flag-conditional:
schema accepts the value regardless of flag state; the flag only gates route
acceptance of the new value (backend/routes/curriculum_admin.py). Explicit ops
only (no model import) — the metadata-bootstrap pattern is for the 0001
baseline alone.

The live constraint name is ``ck_assignments_task_type`` — the 0001 baseline
bootstrapped from Base.metadata under NAMING_CONVENTION
(backend/db/base.py: 'ck_%(table_name)s_%(constraint_name)s'), which prefixes
the model's bare CheckConstraint(name='task_type'). op.create_check_constraint
does not apply that convention (it is an imperative op against a bare table),
so this migration must spell out the prefixed name explicitly to match.

Revision ID: 0004_scripted_practice_task_type
Revises: 0003_learning_events_payload_gin
Create Date: 2026-07-05
"""

from alembic import op

# revision identifiers, used by Alembic.
revision = '0004_scripted_practice_task_type'
down_revision = '0003_learning_events_payload_gin'
branch_labels = None
depends_on = None

_CONSTRAINT_NAME = 'ck_assignments_task_type'
_OLD_CHECK = (
    "task_type in ('information_gap', 'opinion_gap', 'decision_making', "
    "'custom_prompt')"
)
_NEW_CHECK = (
    "task_type in ('information_gap', 'opinion_gap', 'decision_making', "
    "'custom_prompt', 'scripted_practice')"
)


def upgrade() -> None:
    op.drop_constraint(_CONSTRAINT_NAME, 'assignments', type_='check')
    op.create_check_constraint(_CONSTRAINT_NAME, 'assignments', _NEW_CHECK)


def downgrade() -> None:
    op.drop_constraint(_CONSTRAINT_NAME, 'assignments', type_='check')
    op.create_check_constraint(_CONSTRAINT_NAME, 'assignments', _OLD_CHECK)
