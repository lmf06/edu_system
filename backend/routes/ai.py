import json
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from anthropic import Anthropic
from extensions import db
from models.assignment import Submission, Grade, AIResult
from models.user import User

ai_bp = Blueprint('ai', __name__, url_prefix='/api/ai')

def get_ai_client():
    return Anthropic(api_key=current_app.config['AI_API_KEY'])

@ai_bp.route('/grade/<int:submission_id>', methods=['POST'])
@jwt_required()
def ai_grade(submission_id):
    """
    AI 自动批改作业
    支持教师触发或系统自动触发
    """
    submission = Submission.query.get_or_404(submission_id)
    assignment = submission.assignment

    prompt = f"""你是一位专业教师助手，请对以下学生作业进行评分和点评。

【作业题目】{assignment.title}
【作业要求】{assignment.requirements or assignment.description}
【满分】{assignment.max_score}分
【学生作答】
{submission.content}

请严格按照以下JSON格式输出（不要有多余文字）：
{{
  "score": <整数分数>,
  "feedback": "<总体评语，100字左右>",
  "suggestions": [
    "<改进建议1>",
    "<改进建议2>",
    "<改进建议3>"
  ],
  "highlights": "<优点>",
  "weaknesses": "<不足>"
}}"""

    try:
        client   = get_ai_client()
        response = client.messages.create(
            model      = current_app.config['AI_MODEL'],
            max_tokens = current_app.config['AI_MAX_TOKENS'],
            messages   = [{"role": "user", "content": prompt}]
        )
        raw = response.content[0].text
        # 安全解析 JSON
        result = json.loads(raw)

        # 写入 ai_results 表
        if submission.ai_result:
            ai_r              = submission.ai_result
            ai_r.ai_score     = result.get('score', 0)
            ai_r.ai_feedback  = result.get('feedback', '')
            ai_r.suggestions  = result.get('suggestions', [])
        else:
            ai_r = AIResult(
                submission_id = submission_id,
                ai_score      = result.get('score', 0),
                ai_feedback   = result.get('feedback', ''),
                suggestions   = result.get('suggestions', []),
                model_version = current_app.config['AI_MODEL'],
            )
            db.session.add(ai_r)

        # 同时写入 grades 表（标记为 AI 批改）
        if not submission.grade:
            grade = Grade(
                submission_id = submission_id,
                score         = result.get('score', 0),
                feedback      = result.get('feedback', ''),
                is_ai_graded  = True,
            )
            db.session.add(grade)
            submission.status = 'graded'

        db.session.commit()
        return jsonify({'code': 200, 'msg': 'AI批改完成', 'data': result})

    except json.JSONDecodeError:
        return jsonify({'code': 500, 'msg': 'AI返回格式异常，请重试'}), 500
    except Exception as e:
        current_app.logger.error(f'AI批改失败: {e}')
        return jsonify({'code': 500, 'msg': f'AI服务异常: {str(e)}'}), 500

@ai_bp.route('/chat', methods=['POST'])
@jwt_required()
def ai_chat():
    """AI 问答助手（多轮对话）"""
    from models.user import User
    uid  = int(get_jwt_identity())
    data = request.get_json()

    messages     = data.get('messages', [])
    context_type = data.get('context_type', 'general')
    context_id   = data.get('context_id')

    system_prompt = (
        "你是一个智能教学助手，专门帮助学生解答课程相关问题。"
        "回答要准确、简洁、有条理。"
        "如果问题涉及具体作业或课程内容，给出有针对性的指导。"
        "不要直接给出答案，要引导学生思考。"
    )

    try:
        client   = get_ai_client()
        response = client.messages.create(
            model      = current_app.config['AI_MODEL'],
            max_tokens = 800,
            system     = system_prompt,
            messages   = messages,
        )
        answer = response.content[0].text

        # 记录对话日志
        from models.assignment import AIResult
        from sqlalchemy import text
        db.session.execute(text(
            "INSERT INTO ai_chat_logs (user_id, question, answer, context_type, context_id) "
            "VALUES (:uid, :q, :a, :ct, :cid)"
        ), {
            'uid': uid,
            'q':   messages[-1]['content'] if messages else '',
            'a':   answer,
            'ct':  context_type,
            'cid': context_id,
        })
        db.session.commit()

        return jsonify({'code': 200, 'data': {'answer': answer}})

    except Exception as e:
        current_app.logger.error(f'AI问答失败: {e}')
        return jsonify({'code': 500, 'msg': f'AI服务异常: {str(e)}'}), 500

@ai_bp.route('/recommend/<int:user_id>', methods=['GET'])
@jwt_required()
def recommend_courses(user_id):
    """基于学习历史的课程推荐（简化版协同过滤）"""
    from models.course import Course, Enrollment
    uid = int(get_jwt_identity())

    # 获取用户已选课程的分类
    enrolled = db.session.query(Course.category).join(
        Enrollment, Enrollment.course_id == Course.id
    ).filter(Enrollment.student_id == uid).all()

    categories = list({r[0] for r in enrolled if r[0]})

    # 推荐同分类未选的课程
    enrolled_ids = [
        e.course_id for e in Enrollment.query.filter_by(student_id=uid).all()
    ]
    recommended = Course.query.filter(
        Course.status == 'published',
        Course.category.in_(categories),
        ~Course.id.in_(enrolled_ids)
    ).limit(6).all()

    return jsonify({'code': 200, 'data': [c.to_dict() for c in recommended]})