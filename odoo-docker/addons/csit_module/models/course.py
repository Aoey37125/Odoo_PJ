from odoo import models, fields, api
from odoo.exceptions import ValidationError

class Course(models.Model):
    _name = 'csit.course'
    _description = 'รายวิชาที่เปิดสอน'

    name = fields.Char(string="ชื่อวิชา", required=True)
    course_code = fields.Char(string="รหัสวิชา", required=True)

    credits = fields.Integer(
        string="หน่วยกิต",
        required=True
        # อย่าใส่ default=False เพราะ Integer จะกลายเป็น 0
    )

    semester = fields.Selection([
        ('1', 'ภาคเรียนที่ 1'),
        ('2', 'ภาคเรียนที่ 2'),
        ('3', 'ภาคฤดูร้อน')
    ], string="ภาคเรียน")

    academic_year = fields.Char(string="ปีการศึกษา")

    instructor_ids = fields.Many2many(
        'csit.personnel', string="อาจารย์ผู้สอน")

    curriculum_id = fields.Many2one(
        'csit.curriculum.info', string="หลักสูตร")

    description = fields.Text(string="รายละเอียดวิชา")

    teaching_load_ids = fields.One2many(
        'csit.teaching.load', 'course_id', string="ภาระการสอน")

    @api.constrains('credits')
    def _check_positive_credits(self):
        for rec in self:
            if not rec.credits or rec.credits <= 0:
                raise ValidationError("กรุณากรอกหน่วยกิตให้มากกว่า 0")