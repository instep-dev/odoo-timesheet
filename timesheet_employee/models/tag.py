from odoo import fields, models,_

class tagproject(models.Model):
    _name="tag.project"
    _description="Tag Proyek"
    _rec_name='name'

    name=fields.Char(string='Tag',  required=True)
    color=fields.Char(string="Color")