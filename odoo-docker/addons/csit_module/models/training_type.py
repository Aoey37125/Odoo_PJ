from odoo import models, fields

class CsitTrainingType(models.Model):
    _name = 'csit.training.type'
    _description = 'ประเภทการอบรม'

    name = fields.Char(string='ชื่อประเภทการอบรม', required=True)
    description = fields.Text(string='รายละเอียด')