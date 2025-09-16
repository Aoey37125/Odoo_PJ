from odoo import models, fields

class CurriculumInfo(models.Model):
    _name = 'csit.curriculum.info'

    name = fields.Char(string="ชื่อหลักสูตร", required=True)
    course_ids = fields.One2many('csit.course', 'curriculum_id', string="รายวิชาในหลักสูตร")