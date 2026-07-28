from odoo import fields, models, _

class projectstage(models.Model):
    _name="project.stage"
    _description="Project Stage"
    _order="sequence, id"

    name=fields.Char(string='Stage', required=True)
    sequence=fields.Integer(string='Sequence', default=10)
    fold=fields.Boolean(string='Show')
    is_close=fields.Boolean('Close')