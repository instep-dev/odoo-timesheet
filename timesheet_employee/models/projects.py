from odoo import fields, models, _

class Project(models.Model):
    _name="project.employee"
    _description='Project'
    _rec_name='name'
    _inherit=['mail.thread','mail.activity.mixin']

    
    name=fields.Char(
        string='Project Name',
        required=True,
        tracking=True
    )

    priority=fields.Selection([
        ('0', 'Low'),
        ('1','Medium'),
        ('2','High'),
        ('3','Very High')
    ])
    user_id=fields.Many2many('res.users', string='Worked By', tracking=True, required=True)
    company=fields.Char(
        string='Company'
    )
    contact=fields.Char('Email')
    date_start=fields.Date('Start Date')
    date_end=fields.Date('End Date')
    stage_id=fields.Many2one('project.stage', 
                              string='Stage',
                              tracking=True, 
                              group_expand="_read_group_stage_ids", 
                              default=lambda self: self.env['project.stage'].search([], order='sequence',limit=1))
    
    description=fields.Html()
    tag_ids=fields.Many2many('tag.project', string='Tags')
    timesheet_ids=fields.One2many('timesheet.employee','project_id', string='Timesheet')
    def _read_group_stage_ids(self,stages, domain):
        return self.env['project.stage'].search([],order='sequence')