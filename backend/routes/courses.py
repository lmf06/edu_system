from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.user import User
from models.course import Course, Enrollment
from utils.decorators import roles_required

courses_bp = Blueprint('courses', __name__, url_prefix='/api/courses')

@courses_bp.route('/', methods=['GET'])
def list_courses():
    """获取已发布课程列表，支持分页和搜索"""
    page     = request.args.get('page',     1,  type=int)
    per_page = request.args.get('per_page', 12, type=int)
    keyword  = request.args.get('keyword',  '')
    category = request.args.get('category', '')

    query = Course.query.filter_by(status='published')
    if keyword:
        query = query.filter(Course.title.ilike(f'%{keyword}%'))
    if category:
        query = query.filter_by(category=category)

    pagination = query.order_by(Course.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    return jsonify({
        'code': 200,
        'data': {
            'items':   [c.to_dict() for c in pagination.items],
            'total':   pagination.total,
            'pages':   pagination.pages,
            'page':    page,
            'per_page': per_page,
        }
    })

@courses_bp.route('/<int:course_id>', methods=['GET'])
def get_course(course_id):
    """获取课程详情"""
    course = Course.query.get_or_404(course_id)
    return jsonify({'code': 200, 'data': course.to_dict()})

@courses_bp.route('/', methods=['POST'])
@jwt_required()
@roles_required('teacher', 'admin')
def create_course():
    """教师创建课程"""
    uid  = int(get_jwt_identity())
    data = request.get_json()
    if not data.get('title'):
        return jsonify({'code': 400, 'msg': '课程标题不能为空'}), 400

    course = Course(
        teacher_id  = uid,
        title       = data['title'],
        description = data.get('description', ''),
        cover_image = data.get('cover_image', ''),
        category    = data.get('category', ''),
        status      = data.get('status', 'draft'),
    )
    db.session.add(course)
    db.session.commit()
    return jsonify({'code': 200, 'msg': '创建成功', 'data': course.to_dict()}), 201

@courses_bp.route('/<int:course_id>', methods=['PUT'])
@jwt_required()
@roles_required('teacher', 'admin')
def update_course(course_id):
    """更新课程"""
    uid    = int(get_jwt_identity())
    course = Course.query.get_or_404(course_id)
    if course.teacher_id != uid:
        return jsonify({'code': 403, 'msg': '无权修改他人课程'}), 403

    data = request.get_json()
    for field in ('title', 'description', 'cover_image', 'category', 'status'):
        if field in data:
            setattr(course, field, data[field])

    db.session.commit()
    return jsonify({'code': 200, 'msg': '更新成功', 'data': course.to_dict()})

@courses_bp.route('/<int:course_id>/enroll', methods=['POST'])
@jwt_required()
@roles_required('student')
def enroll(course_id):
    """学生选课"""
    uid    = int(get_jwt_identity())
    course = Course.query.get_or_404(course_id)
    if course.status != 'published':
        return jsonify({'code': 400, 'msg': '课程未发布'}), 400

    existing = Enrollment.query.filter_by(student_id=uid, course_id=course_id).first()
    if existing:
        return jsonify({'code': 409, 'msg': '已选修该课程'}), 409

    enrollment = Enrollment(student_id=uid, course_id=course_id)
    db.session.add(enrollment)
    db.session.commit()
    return jsonify({'code': 200, 'msg': '选课成功'})

@courses_bp.route('/my', methods=['GET'])
@jwt_required()
def my_courses():
    """学生获取自己选修的课程 / 教师获取自己创建的课程"""
    uid  = int(get_jwt_identity())
    user = User.query.get(uid)

    if user.role == 'student':
        enrollments = Enrollment.query.filter_by(student_id=uid).all()
        courses = [e.course.to_dict() for e in enrollments]
    else:
        courses = [c.to_dict() for c in Course.query.filter_by(teacher_id=uid).all()]

    return jsonify({'code': 200, 'data': courses})