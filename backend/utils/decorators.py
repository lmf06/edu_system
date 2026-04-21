from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt_identity
from models.user import User

def roles_required(*roles):
    """
    RBAC 角色权限控制装饰器
    用法：@roles_required('teacher', 'admin')
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            uid  = int(get_jwt_identity())
            user = User.query.get(uid)
            if not user:
                return jsonify({'code': 401, 'msg': '用户不存在'}), 401
            if user.role not in roles:
                return jsonify({
                    'code': 403,
                    'msg':  f'权限不足，需要角色：{", ".join(roles)}'
                }), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator