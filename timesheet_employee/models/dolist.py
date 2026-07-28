from odoo import fields, models,api, _
from odoo.exceptions import AccessError, UserError

class do_list(models.Model):
    _name="dolist.employee"
    _description="Please list the things you would like to do"
    _rec_name="name"

    project_id=fields.Many2one('project.employee',
                               string='Project',
                               required=True, 
                               tracking=True,
                               domain="[('user_id','in',[uid]), ('stage_id.is_close','=', False)]")
    name=fields.Char(string="Task")
    user_id=fields.Many2one('res.users', string='Create By', default=lambda self: self.env.user, readonly=True)
    tag_ids=fields.Many2many('tag.project', string='Tags')
    deadline=fields.Date(string='Deadline', required=True)
    description=fields.Html()
    priority=fields.Selection([
        ('0','Low'),
        ('1','Medium'),
        ('2','High'),
        ('3','Very High')
    ])
    stage_task=fields.Selection([
        ('0','Propose'),
        ('1','In Progress'),
        ('2','Review'),
        ('3','Done')
    ], default="0")
    deadline_status=fields.Char(
        compute="_compute_field_status",
        store=False
    )
    
    stage_id=fields.Many2one(
        "dolist.time",
        string="Stage",
        group_expand="_read_group_stage_ids",
        ondelete="restrict"
    )
    is_approved=fields.Boolean(
        string='Approved',
        default=False,
        copy=False
    )
    approved_by=fields.Many2one(
        'res.users',
        string='Approved By',
        readonly=True,
        copy=False
    )
    approved_date=fields.Datetime(
        string="Approved Date",
        readonly=True,
        copy=False
    )
    can_edit=fields.Boolean(
        string="Can Edit",
        compute="_compute_can_edit",
        store=False
    )
    show_approve_button=fields.Boolean(
        compute="_compute_button",
        store=False
    )
    show_cancel_button=fields.Boolean(
        compute="_compute_button",
        store=False
    )
    @api.model
    def _read_group_stage_ids(self, stages, domain):
        return self.env["dolist.time"].search([], order="sequence")
    
    @api.depends('deadline')
    def _compute_field_status(self):
        today=fields.Date.today()

        for rec in self:
            if not rec.deadline:
                rec.deadline_status=""
                continue
            days=(rec.deadline - today).days
            if days<0:
                rec.deadline_status='Overdue'
            elif days ==0:
                rec.deadline_status='Today'
            elif days==1:
                rec.deadline_status='Tomorrow'
            elif 2<=days<=6:
                rec.deadline_status=f"In {days} days"
            elif days==7:
                rec.deadline_status="1 Week"
            elif 8<=days<=14:
                rec.deadline_status="Next week"
            elif 15<=days<=30:
                weeks=(days+6)//7
                rec.deadline_status=f"In {weeks} weeks"
            elif 31<=days<=60:
                rec.deadline_status='Next month'
            else:
                years=days//365

                if years==0:
                    months=days//30
                    rec.deadline_status=f"In {months} months"
                elif years==1:
                    rec.deadline_status="Next year"
                else:
                    rec.deadline_status=f"In {years} years"
    
    @api.depends("user_id")
    def _compute_can_edit(self):
        is_director=self.env.user.has_group(
            "timesheet_employee.timesheet_app_director"
        )

        for rec in self:
            if is_director:
                rec.can_edit=rec.user_id==self.env.user
            else:
                rec.can_edit=True
    def _update_stage(self):
        Stage=self.env["dolist.time"]

        today=fields.Date.today()
        stage_propose=Stage.search([("name","=","Propose")],limit=1)
        stage_do_today=Stage.search([("name","=","Today")], limit=1)
        stage_do_tomorrow=Stage.search([("name","=","Tomorrow")],limit=1)
        stage_do_week=Stage.search([("name","=","This Week")],limit=1)
        stage_do_month=Stage.search([("name","=","This Month")], limit=1)
        stage_do_later=Stage.search([("name","=","Later")], limit=1)
        stage_do_done=Stage.search([("name","=",'Done')], limit=1)
        stage_do_overdue=Stage.search([("name","=","Overdue")], limit=1)

        for rec in self:
            if rec.is_approved:
                if rec.stage_task=='3':
                   rec.stage_id=stage_do_done
                   continue
                if not rec.deadline:
                    continue

                days=(rec.deadline- today).days

                if days<0:
                    rec.stage_id=stage_do_overdue
                elif days==0:
                    rec.stage_id=stage_do_today
                elif days==1:
                    rec.stage_id=stage_do_tomorrow
                elif 2<=days<=7:
                    rec.stage_id=stage_do_week
                elif 8<=days<=30:
                    rec.stage_id=stage_do_month
                else:
                    rec.stage_id=stage_do_later
            else:
                if rec.stage_task=='0':
                   rec.stage_id=stage_propose
                   continue
   
    @api.model_create_multi
    def create(self, vals_list):
        is_director=self.env.user.has_group(
            "timesheet_employee.timesheet_app_director"
        )
        if is_director:
            for vals in vals_list:
                vals.update({
                    "is_approved":True,
                    "approved_by":self.env.user.id,
                    "approved_date":fields.Datetime.now(),
                    "stage_task":"1"

                })
        records=super().create(vals_list)
        records._update_stage()
        return records
    
    def write(self, vals):
        is_director=self.env.user.has_group(
            "timesheet_employee.timesheet_app_director"
        )
        if is_director:
            for rec in self:
                if rec.user_id != self.env.user:
                    allowed_fields={
                        "is_approved",
                        "approved_by",
                        "approved_date",
                        "stage_task",
                        "stage_id"
                    }

                    if any(field not in allowed_fields for field in vals):
                        raise AccessError(
                            _("You can only approve or cancel for employee tasks.")
                        )
        if "stage_task" in vals:
            is_director=self.env.user.has_group(
                "timesheet_employee.timesheet_app_director"
            )

            for rec in self:
                approving=vals.get("is_approved", False)
                if is_director and not rec.is_approved and not approving:
                    raise UserError(
                        _("Please Approve this task before chainging its stage")
                    )
                if not is_director:
                    old_stage=rec.stage_task
                    new_stage=vals['stage_task']
                    if (
                        (
                            old_stage=="0"
                            and new_stage=="1"
                        )
                        or
                        (
                            old_stage=="1"
                            and new_stage=="0"
                        )
                    ):
                    
                        raise AccessError(
                            _("Only Director can approve this task")
                        )
                elif is_director:
                    old_stage=rec.stage_task
                    new_stage=vals['stage_task']
                    if(
                        (
                            old_stage=="2"
                            and new_stage=="0"
                        )
                        or
                        (
                            old_stage=="3"
                            and new_stage=="0"
                        )
                    ):
                        raise UserError(
                            _("To Cancel task approval, click the 'Cancel Approval' button")
                        )
        res=super().write(vals)
        if any(field in vals for field in ("deadline","stage_task","is_approved")):
            self._update_stage()

        return res
    
    @api.model
    def cron_update_stage(self):
        self.search([])._update_stage()
    
    def action_approve(self):
        if not self.env.user.has_group(
            "timesheet_employee.timesheet_app_director"
        ):
            raise AccessError(_("Only Director Can Approve"))
        
        for rec in self:
            if rec.is_approved:
                raise UserError(_("Task Already Approve"))
            
            rec.write({
                "is_approved":True,
                "approved_by":self.env.user.id,
                "approved_date":fields.Datetime.now(),
                "stage_task":"1"
            })

            rec._update_stage()
    
    def action_cancel_approve(self):
        if not self.env.user.has_group(
            "timesheet_employee.timesheet_app_director"
        ):
            raise AccessError(_("Only Director can cancel approval"))
        
        for rec in self:
            if not rec.is_approved:
                raise UserError(_("Task Is Not Approved"))
            
            rec.write({
                "is_approved":False,
                "approved_by":self.env.user.id,
                "approved_date":fields.Datetime.now(),
                "stage_task":"0"
            })

            rec._update_stage()

    @api.depends("is_approved","user_id")
    def _compute_button(self):
        is_director=self.env.user.has_group(
            "timesheet_employee.timesheet_app_director"
        )

        for rec in self:
            rec.show_approve_button=False
            rec.show_cancel_button=False

            if not is_director:
                continue
            if rec.user_id ==self.env.user:
                continue

            if rec.is_approved:
                rec.show_cancel_button=True
            else:
                rec.show_approve_button=True