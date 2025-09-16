from odoo import models, fields, api

class AssignmentOrder(models.Model):
    _name = 'csit.assignment.order'
    _description = 'คำสั่ง/งานที่ได้รับมอบหมาย'

    name = fields.Char(string='ชื่อคำสั่ง', required=True)
    order_type = fields.Selection([
        ('faculty', 'คำสั่งคณะ'),
        ('university', 'คำสั่งมหาวิทยาลัย'),
    ], string='ประเภทคำสั่ง', required=True)
    
    date = fields.Date(string='วันที่คำสั่ง', required=True)
    date_buddhist = fields.Char(string='วันที่คำสั่ง (พ.ศ.)', compute='_compute_date_buddhist', store=False)

    description = fields.Text(string='รายละเอียด')
    file_attachment = fields.Binary(string='ไฟล์แนบ')
    
    personnel_id = fields.Many2one(
        'csit.personnel',
        string='บุคลากร',
        required=True,
        ondelete='cascade'
    )

    @api.depends('date')
    def _compute_date_buddhist(self):
        for rec in self:
            if rec.date:
                dt = fields.Date.from_string(rec.date)
                buddhist_year = dt.year + 543
                rec.date_buddhist = dt.strftime(f'%d/%m/{buddhist_year}')
            else:
                rec.date_buddhist = False