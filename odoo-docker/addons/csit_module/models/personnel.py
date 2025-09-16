from odoo import models, fields, api

class Personnel(models.Model):
    _name = 'csit.personnel'
    _description = 'บุคลากร CSIT'

    name = fields.Char(string='ชื่อ', required=True)
    english_name = fields.Char(string='ชื่อภาษาอังกฤษ') 
    position = fields.Char(string='ตำแหน่ง')
    image = fields.Image(string="รูปภาพ", max_width=1024, max_height=1024) 
    active = fields.Boolean(string='เปิดใช้งาน', default=True)
    
    education = fields.Text(string='คุณวุฒิ')
    teaching_experience = fields.Text(string='ประสบการณ์สอน')
    research_field = fields.Text(string='สาขาวิจัย')
    journal_publications = fields.Text(string='ผลงานตีพิมพ์ในวารสาร')
    international_journals = fields.Text(string="ผลงานตีพิมพ์ในวารสารนานาชาติ")
    international_conferences = fields.Text(string='ผลงานในการประชุมวิชาการระดับนานาชาติ')
    national_conferences = fields.Text(string='ผลงานในการประชุมวิชาการระดับชาติ')

    training_ids = fields.One2many('csit.training', 'personnel_id', string='ประวัติการอบรม')

    assignment_order_ids = fields.One2many('csit.assignment.order', 'personnel_id', string='คำสั่ง/งานที่ได้รับมอบหมาย')

    teaching_load_ids = fields.One2many('csit.teaching.load', 'personnel_id', string="ภาระการสอน") 
    teaching_load_count = fields.Integer(string='จำนวนภาระการสอน', compute='_compute_teaching_load_count') 

    @api.depends('teaching_load_ids')
    def _compute_teaching_load_count(self):
        for record in self:
            record.teaching_load_count = len(record.teaching_load_ids)