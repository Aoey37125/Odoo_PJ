from odoo import models, fields, api
from odoo.exceptions import ValidationError

class BudgetTransfer(models.Model):
    _name = 'csit.budget.transfer'
    _description = 'การโยกย้ายงบประมาณ'

    budget_id = fields.Many2one(
        'csit.procurement.budget',
        string='งบประมาณหลัก',
        required=True,
        ondelete='restrict'
    )
    from_sub_budget_id = fields.Many2one(
        'csit.sub.budget',
        string='โยกจากงบย่อย',
        required=True,
        ondelete='restrict'
    )
    to_sub_budget_id = fields.Many2one(
        'csit.sub.budget',
        string='โยกไปยังงบย่อย',
        required=True,
        ondelete='restrict'
    )
    amount = fields.Float(string='จำนวนเงินที่โยกย้าย', required=True)
    transfer_date = fields.Date(string='วันที่โยกย้าย', default=fields.Date.context_today)

    @api.model
    def create(self, vals):
        record = super(BudgetTransfer, self).create(vals)

        # ตรวจสอบงบประมาณต้นทาง
        if record.from_sub_budget_id.allocated_budget < record.amount:
            raise ValidationError("งบประมาณต้นทางไม่เพียงพอสำหรับการโยกย้าย")

        # ดำเนินการโยกย้าย
        record.from_sub_budget_id.allocated_budget -= record.amount
        record.to_sub_budget_id.allocated_budget += record.amount

        # อัปเดตข้อมูลงบประมาณที่ใช้ไป/คงเหลือ
        if hasattr(record.from_sub_budget_id, '_compute_used_budget'):
            record.from_sub_budget_id._compute_used_budget()
        if hasattr(record.to_sub_budget_id, '_compute_used_budget'):
            record.to_sub_budget_id._compute_used_budget()

        return record