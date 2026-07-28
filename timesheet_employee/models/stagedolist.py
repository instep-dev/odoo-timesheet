from odoo import fields, models, _
from odoo.exceptions import UserError

class stagelist(models.Model):
    _name="dolist.time"
    _description="Task Timeline"
    _order="sequence,id"
    _rec_name="name"

    name=fields.Char(
        string='Stage',
        required=True
    )
    sequence=fields.Integer(
        string="Sequence",
        default=10
    )
    fold=fields.Boolean(
        string="Folded",
        default=False
    )
    is_default=fields.Boolean(
        string="Default Stage",
        default=False,
        readonly=True
    )

    def write(self, vals):
        if "name" in vals or "sequence" in vals:
            for rec in self:
                if rec.is_default:
                    raise UserError("Default Stage Cannot Be Modified")
        
        return super().write(vals)
    def unlink(self):
        for stage in self:
            if stage.is_default:
                raise UserError('Default Stage Can Not Delete')
        return super().unlink()

