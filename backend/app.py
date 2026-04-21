import os
from flask import Flask
from extensions import db, jwt, cors
from config import config_map

def create_app(config_name=None):
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')

    app = Flask(__name__)
    app.config.from_object(config_map[config_name])

    # 初始化扩展
    db.init_app(app)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": "*"}})

    # 注册蓝图
    from routes.auth        import auth_bp
    from routes.courses     import courses_bp
    from routes.assignments import assignments_bp
    from routes.ai          import ai_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(courses_bp)
    app.register_blueprint(assignments_bp)
    app.register_blueprint(ai_bp)

    # 全局错误处理
    @app.errorhandler(404)
    def not_found(e):
        return {'code': 404, 'msg': '资源不存在'}, 404

    @app.errorhandler(500)
    def server_error(e):
        return {'code': 500, 'msg': '服务器内部错误'}, 500

    # 创建数据表（开发环境）
    with app.app_context():
        db.create_all()

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)