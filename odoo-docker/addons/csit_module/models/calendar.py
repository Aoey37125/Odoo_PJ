from odoo import models, fields, api
from datetime import datetime

class CSITCalendar(models.Model):
    _name = 'csit.calendar'
    _description = 'CSIT Calendar'

    name = fields.Char(string='กิจกรรม', required=True)
    calendar_type = fields.Selection([
        ('academic', 'ปฏิทินการศึกษา'),
        ('project', 'ปฏิทินโครงงาน')
    ], string='ประเภทปฏิทิน', required=True)

    academic_year = fields.Char(string='ปีการศึกษา', required=True)
    start_date = fields.Date(string='วันที่เริ่มต้น', required=True)
    end_date = fields.Date(string='วันที่สิ้นสุด', required=True)
    description = fields.Text(string='รายละเอียดเพิ่มเติม')

    start_date_buddhist = fields.Char(string='วันที่เริ่มต้น (พ.ศ.)', compute='_compute_start_date_buddhist')
    end_date_buddhist = fields.Char(string='วันที่สิ้นสุด (พ.ศ.)', compute='_compute_end_date_buddhist')

    @api.depends('start_date')
    def _compute_start_date_buddhist(self):
        for rec in self:
            if rec.start_date:
                dt = fields.Date.from_string(rec.start_date)
                buddhist_year = dt.year + 543
                rec.start_date_buddhist = dt.strftime(f'%d/%m/{buddhist_year}')
            else:
                rec.start_date_buddhist = False

    @api.depends('end_date')
    def _compute_end_date_buddhist(self):
        for rec in self:
            if rec.end_date:
                dt = fields.Date.from_string(rec.end_date)
                buddhist_year = dt.year + 543
                rec.end_date_buddhist = dt.strftime(f'%d/%m/{buddhist_year}')
            else:
                rec.end_date_buddhist = False