from odoo import fields, models, tools

class TimesheetTaskReport(models.Model):
    _name="timesheet.task.report"
    _description="Timesheet Task Report"
    _auto=False

    project_id=fields.Many2one(
        "project.employee",
        readonly=True
    )
    task_id=fields.Many2one(
        "dolist.employee",
        readonly=True
    )
    task_id=fields.Many2one(
        "dolist.employee",
        readonly=True
    )
    total_hours=fields.Float(
        readonly=True
    )

    def init(self):
        tools.drop_view_if_exists(self.env.cr, 'timesheet_task_report')
        self.env.cr.execute("""
            CREATE OR REPLACE VIEW timesheet_task_report AS (
                SELECT
                    MIN(id) AS id,
                    project_id,
                    task_id,
                    SUM(time_spent) AS total_hours
                FROM timesheet_employee
                GROUP BY
                    project_id,
                    task_id
            )
        """)