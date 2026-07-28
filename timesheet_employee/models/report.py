from odoo import fields, api,models, tools

class TimesheetReport(models.Model):
    _name="timesheet.report"
    _description="Timesheet Report"
    _auto=False
    _rec_name="project_id"

    project_id=fields.Many2one(
        'project.employee',
        string='Project',
        readonly=True
    )

    task_count=fields.Integer(
        string='Total Task',
        readonly=True
    )
    total_hours=fields.Float(
        string='Total Hours',
        readonly=True
    )
    user_id=fields.Many2one('res.users', string='By', default=lambda self:self.env.user, readonly=True)
    history_ids=fields.One2many(
        'timesheet.employee',
        compute='_compute_history',
        string='History'

    )
    task_report_ids = fields.One2many(
    'timesheet.task.report',
    compute='_compute_task_report',
    string='Task Report'
    )
    def _compute_task_report(self):
        Report = self.env['timesheet.task.report']
        for rec in self:
            rec.task_report_ids = Report.search([
                ('project_id', '=', rec.project_id.id)
            ])
    def _compute_history(self):
        Timesheet=self.env['timesheet.employee']
        for rec in self:
            rec.history_ids=Timesheet.search([
                ('project_id','=',rec.project_id.id)
            ])
    def init(self):
        tools.drop_view_if_exists(self.env.cr,self._table)
        self.env.cr.execute(f"""
                    CREATE OR REPLACE VIEW {self._table} AS(
                                SELECT
                                    MIN(t.id) AS id,
                                    t.project_id as project_id,
                                    t.user_id,
                                    COUNT(DISTINCT task_id) as task_count,
                                    SUM(t.time_spent) as total_hours
                                FROM timesheet_employee t
                                GROUP BY t.project_id, t.user_id
                            )
                            """)