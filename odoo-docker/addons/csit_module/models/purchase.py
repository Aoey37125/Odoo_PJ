from odoo import models, fields

class PurchaseRequest(models.Model):
    _name = 'csit.purchase.request'
    _description = 'จัดซื้อ/จัดจ้าง'

    budget_id = fields.Many2one(
        'csit.procurement.budget', 
        string='งบประมาณที่เกี่ยวข้อง',
        ondelete='cascade', 
        required=True
    )
    sub_budget_id = fields.Many2one(
        'csit.sub.budget', 
        string='งบประมาณย่อยที่เกี่ยวข้อง',
        ondelete='cascade', 
        required=True,
        domain="[('budget_id', '=', budget_id)]"
    )

    # ฟิลด์ที่ดึงประเภทงบจากงบประมาณย่อย
    sub_budget_type = fields.Selection(
        related='sub_budget_id.budget_type',
        string='ประเภทงบประมาณย่อย',
        store=True,
        readonly=True
    )

    delivery_slip = fields.Binary(string='อัพโหลดใบส่งของ')
    date = fields.Date(string='วันที่จัดซื้อ', required=True, default=fields.Date.context_today)

    purpose = fields.Char(string='วัตถุประสงค์', required=True)
    company_name = fields.Char(string='ชื่อบริษัท', required=True)
    amount = fields.Float(string='จำนวนเงิน', required=True)