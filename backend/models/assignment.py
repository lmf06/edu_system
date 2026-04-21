from extensions import db
from datetime import datetime

class Assignment(db.Model):
    __tablename__ = 'assignments'

    id           = db.Column(db.Integer, primary_key=True)
    course_id    = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    title        = db.Column(db.String(200), nullable=False)
    description  = db.Column(db.Text)
    requirements = db.Column(db.Text)
    due_date     = db.Column(db.DateTime)
    max_score    = db.Column(db.Integer, default=100)
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)

    submissions  = db.relationship('Submission', backref='assignment', lazy='dynamic')

    def to_dict(self):
        return {
            'id':           self.id,
            'course_id':    self.course_id,
            'title':        self.title,
            'description':  self.description,
            'requirements': self.requirements,
            'due_date':     self.due_date.isoformat() if self.due_date else None,
            'max_score':    self.max_score,
            'created_at':   self.created_at.isoformat() if self.created_at else None,
        }

class Submission(db.Model):
    __tablename__ = 'submissions'

    id            = db.Column(db.Integer, primary_key=True)
    assignment_id = db.Column(db.Integer, db.ForeignKey('assignments.id'), nullable=False)
    student_id    = db.Column(db.Integer, db.ForeignKey('users.id'),       nullable=False)
    content       = db.Column(db.Text)
    file_url      = db.Column(db.String(255))
    status        = db.Column(db.Enum('submitted','grading','graded','returned'), default='submitted')
    submitted_at  = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at    = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    grade         = db.relationship('Grade',    backref='submission', uselist=False)
    ai_result     = db.relationship('AIResult', backref='submission', uselist=False)

    __table_args__ = (db.UniqueConstraint('assignment_id', 'student_id'),)

    def to_dict(self):
        return {
            'id':            self.id,
            'assignment_id': self.assignment_id,
            'student_id':    self.student_id,
            'student':       self.student.to_dict() if self.student else None,
            'content':       self.content,
            'file_url':      self.file_url,
            'status':        self.status,
            'grade':         self.grade.to_dict()     if self.grade     else None,
            'ai_result':     self.ai_result.to_dict() if self.ai_result else None,
            'submitted_at':  self.submitted_at.isoformat() if self.submitted_at else None,
        }

class Grade(db.Model):
    __tablename__ = 'grades'

    id            = db.Column(db.Integer, primary_key=True)
    submission_id = db.Column(db.Integer, db.ForeignKey('submissions.id'), nullable=False, unique=True)
    grader_id     = db.Column(db.Integer, db.ForeignKey('users.id'))
    score         = db.Column(db.Integer, nullable=False)
    feedback      = db.Column(db.Text)
    is_ai_graded  = db.Column(db.Boolean, default=False)
    graded_at     = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'score':       self.score,
            'feedback':    self.feedback,
            'is_ai_graded': self.is_ai_graded,
            'graded_at':   self.graded_at.isoformat() if self.graded_at else None,
        }

class AIResult(db.Model):
    __tablename__ = 'ai_results'

    id            = db.Column(db.Integer, primary_key=True)
    submission_id = db.Column(db.Integer, db.ForeignKey('submissions.id'), nullable=False, unique=True)
    ai_score      = db.Column(db.Integer)
    ai_feedback   = db.Column(db.Text)
    suggestions   = db.Column(db.JSON)
    model_version = db.Column(db.String(50))
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'ai_score':    self.ai_score,
            'ai_feedback': self.ai_feedback,
            'suggestions': self.suggestions,
        }