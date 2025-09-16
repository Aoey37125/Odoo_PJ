from odoo import models, fields

class TeachingLoad(models.Model):
    _name = 'csit.teaching.load'
    _description = 'ภาระการสอน'

    course_id = fields.Many2one(
        'csit.course',
        string="รายวิชา",
        required=True,
        ondelete='cascade'
    )  # เชื่อมโยงกับรายวิชา

    personnel_id = fields.Many2one(
        'csit.personnel',
        string="บุคลากร",
        ondelete='cascade'
    )  # เชื่อมโยงกับบุคลากร

    semester = fields.Selection([
        ('1', 'ภาคเรียนที่ 1'),
        ('2', 'ภาคเรียนที่ 2'),
        ('3', 'ภาคเรียนที่ 3 (ภาคฤดูร้อน)'),
    ], string="ภาคเรียน", required=True)

    # Related fields for displaying in the view
    course_code = fields.Char(
        string="รหัสวิชา",
        related='course_id.course_code',
        store=True
    )
    course_name = fields.Char(
        string="ชื่อรายวิชา",
        related='course_id.name',
        store=True
    )