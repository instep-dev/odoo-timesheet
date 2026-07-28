from odoo import fields, models, api, _
from odoo.exceptions import ValidationError

class Requirement(models.Model):
    _name="requirement.business.analyst"
    _description="Define Requirement Business"
    _rec_name="description"
    _inherit=["mail.thread","mail.activity.mixin"]

    description=fields.Char(string='Title', tracking=True, required=True)
    project_id=fields.Many2one("project.employee",
                               string="Project",
                               domain="[('user_id', 'in',[uid]), ('stage_id.is_close','=',False)]",
                               tracking=True,
                               required=True)
    record_date=fields.Date(string='Received Date',tracking=True, required=True)
    user_id=fields.Many2one('res.users',string="Create By", default=lambda self: self.env.user, readonly=True)
    member_meeting=fields.Html(
        'Member',
        required=True
    )
    requirement=fields.Html(
        string='Business Requirement',
        tracking=True,
        required=True
    )

    @api.constrains('record_date')
    def _check_record_date(self):
        today=fields.Date.today()
        for record in self:
            if record.record_date and record.record_date >today:
                raise ValidationError(
                    _('The date must not be later than today')
                )