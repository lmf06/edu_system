from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.user import User
from models.assignment import Assignment, Submission, Grade
from models.course import Course
from utils.decorators import roles_required

assignments_bp = Blueprint('assignments', __name__, url_prefix='/api/assignments')

@assignments_bp.route('/course/<int:course_id>', methods=['GET'])
@jwt_required()
def list_by_course(course_id):
    """获取课程下的所有作业"""
    assignments = Assignment.query.filter_by(course_id=course_id).all()
    return jsonify({'code': 200, 'data': [a.to_dict() for a in assignments]})

@assignments_bp.route('/', methods=['POST'])
@jwt_required()
@roles_required('teacher', 'admin')
def create_assignment():
    """教师布置作业"""
    data   = request.get_json()
    course = Course.query.get_or_404(data.get('course_id'))

    assignment = Assignment(
        course_id    = course.id,
        title        = data['title'],
        description  = data.get('description', ''),
        requirements = data.get('requirements', ''),
        due_date     = data.get('due_date'),
        max_score    = data.get('max_score', 100),
    )
    db.session.add(assignment)
    db.session.commit()
    return jsonify({'code': 200, 'msg': '作业布置成功', 'data': assignment.to_dict()}), 201

@assignments_bp.route('/<int:assignment_id>/submit', methods=['POST'])
@jwt_required()
@roles_required('student')
def submit(assignment_id):
    """学生提交作业"""
    uid        = int(get_jwt_identity())
    assignment = Assignment.query.get_or_404(assignment_id)
    data       = request.get_json()

    existing = Submission.query.filter_by(
        assignment_id=assignment_id, student_id=uid
    ).first()
    if existing and existing.status == 'graded':
        return jsonify({'code': 400, 'msg': '作业已批改，不可重新提交'}), 400

    if existing:
        existing.content  = data.get('content', '')
        existing.file_url = data.get('file_url', '')
        existing.status   = 'submitted'
        db.session.commit()
        return jsonify({'code': 200, 'msg': '重新提交成功', 'data': existing.to_dict()})

    submission = Submission(
        assignment_id = assignment_id,
        student_id    = uid,
        content       = data.get('content', ''),
        file_url      = data.get('file_url', ''),
    )
    db.session.add(submission)
    db.session.commit()
    return jsonify({'code': 200, 'msg': '提交成功', 'data': submission.to_dict()}), 201

@assignments_bp.route('/submissions/<int:submission_id>/grade', methods=['POST'])
@jwt_required()
@roles_required('teacher', 'admin')
def grade_submission(submission_id):
    """教师批改作业"""
    uid        = int(get_jwt_identity())
    submission = Submission.query.get_or_404(submission_id)
    data       = request.get_json()

    if submission.grade:
        submission.grade.score    = data['score']
        submission.grade.feedback = data.get('feedback', '')
        submission.grade.grader_id = uid
    else:
        grade = Grade(
            submission_id = submission_id,
            grader_id     = uid,
            score         = data['score'],
            feedback      = data.get('feedback', ''),
            is_ai_graded  = data.get('is_ai_graded', False),
        )
        db.session.add(grade)

    submission.status = 'graded'
    db.session.commit()
    return jsonify({'code': 200, 'msg': '批改成功'})

@assignments_bp.route('/submissions/mine', methods=['GET'])
@jwt_required()
@roles_required('student')
def my_submissions():
    """学生查看自己的所有提交记录"""
    uid = int(get_jwt_identity())
    subs = Submission.query.filter_by(student_id=uid).all()
    return jsonify({'code': 200, 'data': [s.to_dict() for s in subs]})