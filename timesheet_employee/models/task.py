from odoo import fields, models, _

class Task(models.Model):
    _name="task.employee"
    _description='Task'

    name=fields.Char(
        string='Task',
        required=True
    )
    project_id=fields.Many2one(
        'project.employee',
        string='Project'
    )