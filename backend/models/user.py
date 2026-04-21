import bcrypt
from extensions import db
from datetime import datetime

class User(db.Model):
    __tablename__ = 'users'

    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(50),  nullable=False, unique=True)
    email         = db.Column(db.String(120), nullable=False, unique=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role          = db.Column(db.Enum('student','teacher','admin'), default='student')
    real_name     = db.Column(db.String(50))
    avatar        = db.Column(db.String(255), default='/static/default_avatar.png')
    is_active     = db.Column(db.Boolean, default=True)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at    = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    courses       = db.relationship('Course', backref='teacher', lazy='dynamic',
                                    foreign_keys='Course.teacher_id')
    enrollments   = db.relationship('Enrollment', backref='student', lazy='dynamic',
                                    foreign_keys='Enrollment.student_id')
    submissions   = db.relationship('Submission', backref='student', lazy='dynamic')

    def set_password(self, password: str):
        self.password_hash = bcrypt.hashpw(
            password.encode('utf-8'), bcrypt.gensalt()
        ).decode('utf-8')

    def check_password(self, password: str) -> bool:
        return bcrypt.checkpw(
            password.encode('utf-8'),
            self.password_hash.encode('utf-8')
        )

    def to_dict(self, include_private=False):
        data = {
            'id':         self.id,
            'username':   self.username,
            'role':       self.role,
            'real_name':  self.real_name,
            'avatar':     self.avatar,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
        if include_private:
            data['email'] = self.email
        return data