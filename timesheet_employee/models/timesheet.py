from odoo import fields, models,api, _
from odoo.exceptions import ValidationError, AccessError

class Timesheet(models.Model):
    _name='timesheet.employee'
    _description='For input timesheet employee data'
    _rec_name="attendance_date"
    _inherit=["mail.thread","mail.activity.mixin"]
    attendance_date=fields.Date(string='Date',
                                tracking=True)
    project_id=fields.Many2one('project.employee',
                               string='Project',
                               required=True,
                               tracking=True,
                               domain="[('user_id', 'in', [uid]), ('stage_id.is_close', '=',False)]")
    task_id=fields.Many2one('dolist.employee',
                            string='Task',
                            required=True,
                            domain="[('project_id','=',project_id),('user_id','=',uid),('is_approved','=', True)]")
    description=fields.Html('Description')
    time_spent=fields.Float(string='Hours',
                            tracking=True,
                            )
    user_id=fields.Many2one('res.users', string='Create By', default=lambda self: self.env.user, readonly=True)
    can_edit=fields.Boolean(
        compute="_compute_can_edit",
        store=False
    )

    @api.depends('user_id')
    def _compute_can_edit(self):
        is_director=self.env.user.has_group(
            "timesheet_employee.timesheet_app_director"
        )

        for rec in self:
            if is_director:
                rec.can_edit=rec.user_id==self.env.user
            else:
                rec.can_edit=True
    @api.constrains('time_spent')
    def _check_time_spent(self):
        for record in self:
            if record.time_spent >12:
                raise ValidationError(
                    _("The Time spent must not more than 12 hours.")
                )
    @api.constrains('attendance_date')
    def _check_attendance_date(self):
        today=fields.Date.today()
        for record in self:
            if record.attendance_date and record.attendance_date >today:
                raise ValidationError(
                    _("The date must not be later than today")
                )
    @api.onchange('attendance_date')
    def _onchange_attendance_date(self):
        today=fields.Date.today()

        if self.attendance_date and self.attendance_date > today:
            self.attendance_date=False

            return {
                'warning':{
                    'title':_('Warning'),
                    'message':_('The date must not be later than today')
                }
            }
    @api.onchange('project_id')
    def _onchange_task(self):
        self.task_id=False

    def write(self, vals):
        is_director=self.env.user.has_group(
            "timesheet_employee.timesheet_app_director"
        )

        if is_director:
            for rec in self:
                if rec.user_id !=self.env.user:
                    raise AccessError(
                        _("You cannot edit another employee`s timesheet.")
                    )
        return super().write(vals)