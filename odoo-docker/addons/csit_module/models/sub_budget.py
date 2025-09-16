from odoo import models, fields, api

class SubBudget(models.Model):
    _name = 'csit.sub.budget'
    _description = 'งบประมาณย่อย'

    budget_id = fields.Many2one(
        'csit.procurement.budget', 
        string='งบประมาณหลัก', 
        required=True,
        ondelete='cascade'
    )
    parent_sub_budget_id = fields.Many2one(
        'csit.sub.budget',
        string='งบประมาณย่อยหลัก',
        domain="[('category_id.name', '=', 'งบรายจ่ายอื่น')]",
        ondelete='cascade',
        help='ใช้สำหรับกรณีแบ่งงบย่อยจากงบรายจ่ายอื่น'
    )
    child_sub_budget_ids = fields.One2many(
        'csit.sub.budget',
        'parent_sub_budget_id',
        string='งบประมาณย่อยที่แบ่งออกมา'
    )
    budget_type = fields.Selection([
        ('flexible', 'งบจัดซื้อทั่วไป'),
        ('fixed', 'งบลงทุน'),
    ], string='ประเภทงบประมาณ', required=True, default='flexible')

    category_id = fields.Many2one(
        'csit.budget.category',
        string='ประเภทงบประมาณ',
        required=True,
        help='เลือกประเภทงบประมาณที่เกี่ยวข้อง'
    )

    allocated_budget = fields.Float(string='งบที่จัดสรร', required=True)
    used_budget = fields.Float(string='งบที่ใช้ไป', compute='_compute_used_budget', store=True)
    remaining_budget = fields.Float(string='งบคงเหลือ', compute='_compute_used_budget', store=True)

    transfer_ids = fields.One2many(
        'csit.budget.transfer',
        'from_sub_budget_id',
        string='การโยกย้ายงบประมาณ'
    )

    @api.depends(
        'allocated_budget',
        'transfer_ids.amount',
        'child_sub_budget_ids.used_budget'
    )
    def _compute_used_budget(self):
        for record in self:
            # คำนวณงบที่ใช้ไปจากการโยกย้าย
            total_transfer_used = sum(record.transfer_ids.mapped('amount')) if record.transfer_ids else 0.0
            
            # คำนวณงบที่ใช้ไปจากงบย่อยที่แบ่งออกมา
            child_used_budget = sum(record.child_sub_budget_ids.mapped('used_budget')) if record.child_sub_budget_ids else 0.0
            
            # รวมงบที่ใช้ไปทั้งหมด
            record.used_budget = total_transfer_used + child_used_budget
            
            # คำนวณงบคงเหลือ
            record.remaining_budget = (
                record.allocated_budget - record.used_budget
                if record.allocated_budget else 0.0
            )
