from odoo import models, fields, api
from datetime import datetime
from pytz import utc

class Classroom(models.Model):
    _name = 'csit.classroom'
    _description = 'ห้องเรียน'
    
    name = fields.Char(string='เลขห้อง', required=True)
    room_type = fields.Selection([
        ('lecture', 'ห้องบรรยาย'),
        ('lab', 'ห้องปฏิบัติการ'),
        ('meeting', 'ห้องประชุม'),
        ('project_test', 'ห้องสอบโครงงาน')],
        string='ประเภทห้อง',
        required=True
    )
    capacity = fields.Integer(string='จำนวนที่นั่ง')
    computer_count = fields.Integer(string='จำนวนคอมพิวเตอร์')
    active = fields.Boolean(string='เปิดใช้งาน', default=True)
    
    # ลิสต์อุปกรณ์ในห้องเรียน
    equipment_ids = fields.One2many(
        'csit.classroom.equipment',
        'classroom_id',
        string='อุปกรณ์ในห้องเรียน'
    )
    
    current_status = fields.Selection([
        ('available', 'ว่าง'),
        ('in_use', 'กำลังใช้งาน'),
        ('maintenance', 'ปิดซ่อมบำรุง'),
        ('out_of_service', 'งดใช้งาน')],
        string='สถานะปัจจุบัน',
        default='available',
        required=True,
        store=True
    )
    
    schedule_ids = fields.One2many(
        'csit.classroom.schedule', 
        'classroom_id', 
        string='ตารางการใช้ห้อง'
    )
    booking_ids = fields.One2many(
        'csit.classroom.booking', 
        'classroom_id', 
        string='การจองห้อง'
    )

    @api.depends('schedule_ids.start_datetime', 'schedule_ids.end_datetime', 
                 'booking_ids.start_datetime', 'booking_ids.end_datetime', 'booking_ids.state')
    def _compute_current_status(self):
        now = datetime.now()
        for room in self:
            if not room.active:
                room.current_status = 'out_of_service'
                continue
            
            in_schedule = any(
                schedule.start_datetime <= now <= schedule.end_datetime
                for schedule in room.schedule_ids
            )
            
            in_booking = any(
                booking.start_datetime <= now <= booking.end_datetime and booking.state == 'approved'
                for booking in room.booking_ids
            )
            
            if in_schedule or in_booking:
                room.current_status = 'in_use'
            else:
                room.current_status = 'available'

    def action_set_available(self):
        self.write({'current_status': 'available'})

    def action_set_in_use(self):
        self.write({'current_status': 'in_use'})

    def action_set_maintenance(self):
        self.write({'current_status': 'maintenance'})

    def action_set_out_of_service(self):
        self.write({'current_status': 'out_of_service'})


class ClassroomEquipment(models.Model):
    _name = 'csit.classroom.equipment'
    _description = 'อุปกรณ์ในห้องเรียน'

    classroom_id = fields.Many2one(
        'csit.classroom',
        string='ห้องเรียน',
        required=True
    )
    name = fields.Char(string='ชื่ออุปกรณ์', required=True)
    quantity = fields.Integer(string='จำนวน', default=1, required=True)
    description = fields.Text(string='รายละเอียดเพิ่มเติม')  # เพิ่มฟิลด์สำหรับรายละเอียด
    status = fields.Selection([
        ('available', 'พร้อมใช้งาน'),
        ('in_use', 'กำลังใช้งาน'),
        ('maintenance', 'อยู่ระหว่างซ่อมบำรุง'),
        ('out_of_service', 'งดใช้งาน')],
        string='สถานะ',
        default='available'
    )


class ClassroomSchedule(models.Model):
    _name = 'csit.classroom.schedule'
    _description = 'ตารางการใช้ห้องเรียน'
    
    classroom_id = fields.Many2one(
        'csit.classroom',
        string='ห้องเรียน',
        required=True
    )
    course_id = fields.Many2one(
        'csit.course',
        string='วิชา'
    )
    start_datetime = fields.Datetime(string='เวลาเริ่ม', required=True)
    end_datetime = fields.Datetime(string='เวลาสิ้นสุด', required=True)
    day_of_week = fields.Selection([
        ('0', 'จันทร์'),
        ('1', 'อังคาร'),
        ('2', 'พุธ'),
        ('3', 'พฤหัสบดี'),
        ('4', 'ศุกร์'),
        ('5', 'เสาร์'),
        ('6', 'อาทิตย์')],
        string='วันในสัปดาห์',
        compute='_compute_day_of_week',
        store=True
    )
    
    name = fields.Char(
        string='รายละเอียด',
        compute='_compute_name',
        store=True
    )

    @api.depends('classroom_id.name', 'course_id.name', 'start_datetime', 'end_datetime')
    def _compute_name(self):
        for record in self:
            if record.classroom_id and record.course_id and record.start_datetime and record.end_datetime:
                record.name = f"{record.classroom_id.name} - {record.course_id.name} ({record.start_datetime.strftime('%d/%m/%Y %H:%M')} - {record.end_datetime.strftime('%H:%M')})"
            else:
                record.name = "ไม่สมบูรณ์"

    @api.depends('start_datetime')
    def _compute_day_of_week(self):
        for rec in self:
            if rec.start_datetime:
                rec.day_of_week = str(rec.start_datetime.weekday())
            else:
                rec.day_of_week = False


class ClassroomBooking(models.Model):
    _name = 'csit.classroom.booking'
    _description = 'การจองห้องเรียน'
    
    classroom_id = fields.Many2one(
        'csit.classroom',
        string='ห้องเรียน',
        required=True
    )
    booker_id = fields.Many2one(
        'res.users',
        string='ผู้จอง',
        default=lambda self: self.env.user
    )
    start_datetime = fields.Datetime(string='เวลาเริ่ม', required=True)
    end_datetime = fields.Datetime(string='เวลาสิ้นสุด', required=True)
    purpose = fields.Text(string='วัตถุประสงค์', required=True)
    state = fields.Selection([
        ('draft', 'ร่าง'),
        ('requested', 'รออนุมัติ'),
        ('approved', 'อนุมัติแล้ว'),
        ('rejected', 'ปฏิเสธ'),
        ('canceled', 'ยกเลิก')],
        string='สถานะ',
        default='draft'
    )
    
    def action_request(self):
        self.write({'state': 'requested'})
    
    def action_approve(self):
        if self.classroom_id.current_status in ['in_use', 'maintenance', 'out_of_service']:
            raise ValueError("ไม่สามารถอนุมัติการจองได้ เนื่องจากห้องไม่พร้อมใช้งาน")
        self.write({'state': 'approved'})
    
    def action_reject(self):
        self.write({'state': 'rejected'})
    
    def action_cancel(self):
        self.write({'state': 'canceled'})
    
    def action_reset(self):
        self.write({'state': 'draft'})