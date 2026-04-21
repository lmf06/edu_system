from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token, create_refresh_token,
    jwt_required, get_jwt_identity
)
from extensions import db
from models.user import User

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@auth_bp.route('/register', methods=['POST'])
def register():
    """用户注册"""
    data = request.get_json()
    required = ['username', 'email', 'password', 'role']
    if not all(k in data for k in required):
        return jsonify({'code': 400, 'msg': '缺少必填字段'}), 400

    if data['role'] not in ('student', 'teacher'):
        return jsonify({'code': 400, 'msg': '角色只能为 student 或 teacher'}), 400

    if User.query.filter_by(username=data['username']).first():
        return jsonify({'code': 409, 'msg': '用户名已存在'}), 409
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'code': 409, 'msg': '邮箱已注册'}), 409

    user = User(
        username=data['username'],
        email=data['email'],
        role=data['role'],
        real_name=data.get('real_name', ''),
    )
    user.set_password(data['password'])
    db.session.add(user)
    db.session.commit()

    access_token  = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))

    return jsonify({
        'code': 200, 'msg': '注册成功',
        'data': {
            'user':          user.to_dict(include_private=True),
            'access_token':  access_token,
            'refresh_token': refresh_token,
        }
    }), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    """用户登录"""
    data = request.get_json()
    user = User.query.filter(
        (User.username == data.get('username')) |
        (User.email    == data.get('username'))
    ).first()

    if not user or not user.check_password(data.get('password', '')):
        return jsonify({'code': 401, 'msg': '用户名或密码错误'}), 401
    if not user.is_active:
        return jsonify({'code': 403, 'msg': '账号已被禁用'}), 403

    access_token  = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))

    return jsonify({
        'code': 200, 'msg': '登录成功',
        'data': {
            'user':          user.to_dict(include_private=True),
            'access_token':  access_token,
            'refresh_token': refresh_token,
        }
    })

@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """刷新 Access Token"""
    uid = get_jwt_identity()
    new_token = create_access_token(identity=uid)
    return jsonify({'code': 200, 'data': {'access_token': new_token}})

@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def profile():
    """获取当前用户信息"""
    uid  = int(get_jwt_identity())
    user = User.query.get_or_404(uid)
    return jsonify({'code': 200, 'data': user.to_dict(include_private=True)})

@auth_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    """更新个人信息"""
    uid  = int(get_jwt_identity())
    user = User.query.get_or_404(uid)
    data = request.get_json()

    if 'real_name' in data:
        user.real_name = data['real_name']
    if 'avatar' in data:
        user.avatar = data['avatar']
    if 'password' in data and data.get('old_password'):
        if not user.check_password(data['old_password']):
            return jsonify({'code': 400, 'msg': '旧密码错误'}), 400
        user.set_password(data['password'])

    db.session.commit()
    return jsonify({'code': 200, 'msg': '更新成功', 'data': user.to_dict(include_private=True)})