from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
revision="0001_initial"; down_revision=None; branch_labels=None; depends_on=None
def upgrade():
    ps=sa.Enum("draft","active","paused","completed","archived",name="projectstatus")
    js=sa.Enum("queued","running","completed","failed","cancelled",name="jobstatus")
    aps=sa.Enum("pending","approved","rejected","revision_requested",name="approvalstatus")
    op.create_table("projects",
        sa.Column("id",postgresql.UUID(as_uuid=True),primary_key=True),sa.Column("name",sa.String(200),nullable=False),
        sa.Column("description",sa.Text()),sa.Column("visual_style",sa.String(40),nullable=False),
        sa.Column("target_duration",sa.Integer(),nullable=False),sa.Column("status",ps,nullable=False),
        sa.Column("created_at",sa.DateTime(timezone=True),nullable=False),sa.Column("updated_at",sa.DateTime(timezone=True),nullable=False))
    op.create_table("books",sa.Column("id",postgresql.UUID(as_uuid=True),primary_key=True),
        sa.Column("project_id",postgresql.UUID(as_uuid=True),sa.ForeignKey("projects.id",ondelete="CASCADE"),nullable=False),
        sa.Column("filename",sa.String(255),nullable=False),sa.Column("file_path",sa.Text(),nullable=False),
        sa.Column("file_format",sa.String(20),nullable=False),sa.Column("file_size",sa.Integer(),nullable=False),
        sa.Column("processing_status",sa.String(30),nullable=False),sa.Column("uploaded_at",sa.DateTime(timezone=True),nullable=False))
    op.create_table("jobs",sa.Column("id",postgresql.UUID(as_uuid=True),primary_key=True),
        sa.Column("project_id",postgresql.UUID(as_uuid=True),sa.ForeignKey("projects.id",ondelete="CASCADE"),nullable=False),
        sa.Column("celery_task_id",sa.String(100)),sa.Column("job_type",sa.String(60),nullable=False),
        sa.Column("status",js,nullable=False),sa.Column("progress",sa.Integer(),nullable=False),
        sa.Column("error_message",sa.Text()),sa.Column("created_at",sa.DateTime(timezone=True),nullable=False),
        sa.Column("updated_at",sa.DateTime(timezone=True),nullable=False))
    op.create_index("ix_jobs_status","jobs",["status"]); op.create_index("ix_jobs_celery_task_id","jobs",["celery_task_id"])
    op.create_table("task_logs",sa.Column("id",postgresql.UUID(as_uuid=True),primary_key=True),
        sa.Column("job_id",postgresql.UUID(as_uuid=True),sa.ForeignKey("jobs.id",ondelete="CASCADE"),nullable=False),
        sa.Column("level",sa.String(20),nullable=False),sa.Column("message",sa.Text(),nullable=False),
        sa.Column("metadata",sa.JSON(),nullable=False),sa.Column("created_at",sa.DateTime(timezone=True),nullable=False))
    op.create_index("ix_task_logs_job_id","task_logs",["job_id"])
    op.create_table("approvals",sa.Column("id",postgresql.UUID(as_uuid=True),primary_key=True),
        sa.Column("project_id",postgresql.UUID(as_uuid=True),sa.ForeignKey("projects.id",ondelete="CASCADE"),nullable=False),
        sa.Column("approval_type",sa.String(60),nullable=False),sa.Column("status",aps,nullable=False),
        sa.Column("feedback",sa.Text()),sa.Column("created_at",sa.DateTime(timezone=True),nullable=False),
        sa.Column("reviewed_at",sa.DateTime(timezone=True)))
def downgrade():
    op.drop_table("approvals"); op.drop_index("ix_task_logs_job_id",table_name="task_logs"); op.drop_table("task_logs")
    op.drop_index("ix_jobs_celery_task_id",table_name="jobs"); op.drop_index("ix_jobs_status",table_name="jobs")
    op.drop_table("jobs"); op.drop_table("books"); op.drop_table("projects")
    bind=op.get_bind()
    for name in ["approvalstatus","jobstatus","projectstatus"]: sa.Enum(name=name).drop(bind,checkfirst=True)
