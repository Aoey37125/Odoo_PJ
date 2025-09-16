from odoo import models, fields, api
from datetime import datetime

class ProcurementBudget(models.Model):
    _name = 'csit.procurement.budget'
    _description = 'งบประมาณจัดซื้อพัสดุ'
    
    name = fields.Char(string='ชื่อโครงการ', required=True)
    fiscal_year = fields.Char(string='ปีงบประมาณ', compute='_compute_fiscal_year', store=True)
    start_date = fields.Date(string='วันที่เริ่มต้น', required=True)
    end_date = fields.Date(string='วันที่สิ้นสุด', compute='_compute_end_date', store=True)
    curriculum = fields.Selection([
        ('cs', 'วิทยาการคอมพิวเตอร์ (CS)'),
        ('it', 'เทคโนโลยีสารสนเทศ (IT)'),
        ('cs&it', 'วิทยาการคอมพิวเตอร์และเทคโนโลยีสารสนเทศ (CS&IT)'),
    ], string='หลักสูตร', required=True)

    total_budget = fields.Float(string='งบประมาณที่ได้รับ', required=True)
    used_budget = fields.Float(string='งบที่ใช้ไป', compute='_compute_used_budget', store=True)
    remaining_budget = fields.Float(string='งบคงเหลือ', compute='_compute_used_budget', store=True)

    sub_budget_ids = fields.One2many('csit.sub.budget', 'budget_id', string='งบประมาณย่อย')
    purchase_ids = fields.One2many('csit.purchase.request', 'budget_id', string='รายการจัดซื้อ')

    @api.depends('start_date')
    def _compute_fiscal_year(self):
        for record in self:
            if record.start_date:
                start_year = record.start_date.year
                fiscal_year = start_year + 543  # แปลงเป็นปี พ.ศ.
                if record.start_date.month >= 10:
                    fiscal_year += 1
                record.fiscal_year = f"{fiscal_year} (ต.ค. {fiscal_year - 1} - ก.ย. {fiscal_year})"
            else:
                record.fiscal_year = "ไม่ระบุปีงบประมาณ"

    @api.depends('start_date')
    def _compute_end_date(self):
        for record in self:
            if record.start_date:
                start_year = record.start_date.year
                end_year = start_year + 1 if record.start_date.month >= 10 else start_year
                record.end_date = datetime(end_year, 9, 30).date()
            else:
                record.end_date = False

    @api.depends('total_budget', 'sub_budget_ids.used_budget')
    def _compute_used_budget(self):
        for record in self:
            # คำนวณงบที่ใช้ไปจากงบประมาณย่อยทั้งหมด
            total_sub_budget_used = sum(record.sub_budget_ids.mapped('used_budget')) if record.sub_budget_ids else 0.0
            
            # รวมยอดงบที่ใช้ไป
            record.used_budget = total_sub_budget_used
            
            # คำนวณงบคงเหลือ
            record.remaining_budget = max(record.total_budget - record.used_budget, 0.0) if record.total_budget else 0.0