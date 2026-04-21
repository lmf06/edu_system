from extensions import db
from datetime import datetime

class Course(db.Model):
    __tablename__ = 'courses'

    id          = db.Column(db.Integer, primary_key=True)
    teacher_id  = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title       = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    cover_image = db.Column(db.String(255))
    category    = db.Column(db.String(50))
    status      = db.Column(db.Enum('draft','published','archived'), default='draft')
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at  = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    enrollments = db.relationship('Enrollment',  backref='course',  lazy='dynamic')
    assignments = db.relationship('Assignment',  backref='course',  lazy='dynamic')

    def to_dict(self):
        return {
            'id':          self.id,
            'teacher_id':  self.teacher_id,
            'teacher':     self.teacher.to_dict() if self.teacher else None,
            'title':       self.title,
            'description': self.description,
            'cover_image': self.cover_image,
            'category':    self.category,
            'status':      self.status,
            'student_count': self.enrollments.count(),
            'created_at':  self.created_at.isoformat() if self.created_at else None,
        }

class Enrollment(db.Model):
    __tablename__ = 'enrollments'

    id          = db.Column(db.Integer, primary_key=True)
    student_id  = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    course_id   = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    enrolled_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (db.UniqueConstraint('student_id', 'course_id'),)