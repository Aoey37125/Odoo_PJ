from odoo import models, fields, api

class CsitTraining(models.Model):
    _name = 'csit.training'
    _description = 'ข้อมูลการอบรม/สัมมนา'
    _order = 'date_start desc, name'
    
    name = fields.Char(string='ชื่อการอบรม/สัมมนา', required=True, tracking=True)
    description = fields.Text(string='รายละเอียด', tracking=True)
    
    date_start = fields.Date(string='วันที่เริ่ม', required=True, default=fields.Date.today, tracking=True)
    date_end = fields.Date(string='วันที่สิ้นสุด', tracking=True)
    
    # ฟิลด์แปลงวันที่เป็น พ.ศ.
    date_start_buddhist = fields.Char(string='วันที่เริ่ม (พ.ศ.)', compute='_compute_date_start_buddhist')
    date_end_buddhist = fields.Char(string='วันที่สิ้นสุด (พ.ศ.)', compute='_compute_date_end_buddhist')
    
    location = fields.Char(string='สถานที่จัด', tracking=True)
    organizer = fields.Char(string='หน่วยงานที่จัด', tracking=True)
    
    personnel_id = fields.Many2one(
        'csit.personnel',
        string='บุคลากร',
        required=True,
        ondelete='cascade',
        index=True,
        tracking=True,
    )
    
    training_type_id = fields.Many2one(
        'csit.training.type',
        string='ประเภทการอบรม',
        required=True,
        tracking=True,
        ondelete='restrict',
    )
    
    attachment_ids = fields.Many2many(
        'ir.attachment', 'csit_training_attachment_rel',
        'training_id', 'attachment_id', string='เอกสารแนบ'
    )
    
    @api.onchange('date_end')
    def _onchange_date_end(self):
        if self.date_end and self.date_start and self.date_end < self.date_start:
            return {'warning': {
                'title': 'คำเตือน',
                'message': 'วันที่สิ้นสุดต้องไม่เกิดก่อนวันที่เริ่มต้น'
            }}
    
    _sql_constraints = [
        ('check_date', 'CHECK(date_end >= date_start)', 'วันที่สิ้นสุดต้องไม่เกิดก่อนวันที่เริ่มต้น!')
    ]

    @api.depends('date_start')
    def _compute_date_start_buddhist(self):
        for rec in self:
            if rec.date_start:
                dt = fields.Date.from_string(rec.date_start)
                buddhist_year = dt.year + 543
                rec.date_start_buddhist = dt.strftime(f'%d/%m/{buddhist_year}')
            else:
                rec.date_start_buddhist = False

    @api.depends('date_end')
    def _compute_date_end_buddhist(self):
        for rec in self:
            if rec.date_end:
                dt = fields.Date.from_string(rec.date_end)
                buddhist_year = dt.year + 543
                rec.date_end_buddhist = dt.strftime(f'%d/%m/{buddhist_year}')
            else:
                rec.date_end_buddhist = False