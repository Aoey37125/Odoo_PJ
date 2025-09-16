from odoo import models, fields

class BudgetCategory(models.Model):
    _name = 'csit.budget.category'
    _description = 'ประเภทงบประมาณ'

    name = fields.Char(string='ชื่อประเภทงบประมาณ', required=True)
    description = fields.Text(string='รายละเอียด')