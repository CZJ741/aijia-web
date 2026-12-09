# backend/app.py
import os
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from config import Config
from models.database import db
import models  # 导入全部数据模型以保证 create_all 生效


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # 显式配置 CORS：允许所有来源、所有方法、所有自定义头
    CORS(app, resources={
        r"/*": {
            "origins": "*",
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH", "HEAD"],
            "allow_headers": ["Content-Type", "X-User-Id", "X-Client", "Authorization", "X-Requested-With", "Accept"],
            "expose_headers": ["Content-Type", "X-User-Id"],
            "supports_credentials": False,
            "max_age": 86400
        }
    })

    # 统一 OPTIONS 预检处理，确保所有路由都响应 204
    @app.after_request
    def after_request(resp):
        # 错误响应也补上 CORS 头（兜底）
        if 'Access-Control-Allow-Origin' not in resp.headers:
            resp.headers['Access-Control-Allow-Origin'] = '*'
        if 'Access-Control-Allow-Headers' not in resp.headers:
            resp.headers['Access-Control-Allow-Headers'] = 'Content-Type, X-User-Id, X-Client, Authorization, X-Requested-With, Accept'
        if 'Access-Control-Allow-Methods' not in resp.headers:
            resp.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS, PATCH, HEAD'
        return resp

    # 根路径返回提示页面
    @app.route('/')
    def index():
        html_content = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>服务提示</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100vh;
            margin: 0;
            background-color: #f7f8fa;
            color: #333;
        }
        .container {
            text-align: center;
            padding: 30px 20px;
            background: #fff;
            border-radius: 8px;
            box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
            max-width: 90%;
            width: 500px;
        }
        p {
            font-size: 16px;
            line-height: 1.6;
            margin: 0;
            color: #666;
        }
    </style>
</head>
<body>
    <div class="container">
        <p>本域名仅用于微信小程序[爱宝]后台 API 接口服务，不提供面向公众的网页内容。</p>
    </div>
</body>
</html>"""
        return html_content, 200, {'Content-Type': 'text/html; charset=utf-8'}

    @app.route('/ping')
    def ping():
        return jsonify(code=0, msg='pong')

    # 静态文件访问：上传的图片 /uploads/<filename>
    @app.route('/api/uploads/<path:filename>')
    @app.route('/uploads/<path:filename>')
    def uploaded_file(filename):
        upload_folder = app.config.get('UPLOAD_FOLDER', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads'))
        return send_from_directory(upload_folder, filename)

    # 移动端独立网页会员开通收银台
    @app.route('/pay')
    def pay_page():
        static_folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static')
        return send_from_directory(static_folder, 'pay.html')


    # 初始化数据库
    db.init_app(app)

    # 自动检查并补充缺失的字段/表，保证老数据库升级后结构完整
    #
    # 说明：项目未接入 Alembic，改用「启动时幂等补齐」的方式做轻量迁移。
    # 这里显式调用 db.create_all()，确保模型新增的表（如 membership_orders）
    # 在老库上也会被自动创建，避免 "Unknown column / Table doesn't exist" 类报错。
    with app.app_context():
        try:
            db.create_all()
        except Exception as e:
            app.logger.warning(f"db.create_all() 失败（不影响启动）: {e}")

        try:
            from sqlalchemy import text

            # 需要补齐的列：(表名, 列名, 建列 SQL)
            required_columns = [
                ('notices', 'images',
                 "ALTER TABLE notices ADD COLUMN images TEXT COMMENT '照片列表(JSON数组)' AFTER weight"),
                ('notices', 'publisher_role',
                 "ALTER TABLE notices ADD COLUMN publisher_role VARCHAR(20) DEFAULT '本人' COMMENT '发布人身份' AFTER user_id"),
                ('notices', 'age',
                 "ALTER TABLE notices ADD COLUMN age INT DEFAULT 0 COMMENT '年龄' AFTER gender"),
                ('notices', 'housing_location',
                 "ALTER TABLE notices ADD COLUMN housing_location VARCHAR(20) DEFAULT '本地' COMMENT '住房位置' AFTER age"),
                ('notices', 'work_city',
                 "ALTER TABLE notices ADD COLUMN work_city VARCHAR(50) DEFAULT '' COMMENT '工作城市' AFTER housing_location"),
                ('notices', 'view_count',
                 "ALTER TABLE notices ADD COLUMN view_count INT DEFAULT 0 COMMENT '公开浏览量' AFTER source"),
                ('notices', 'social_account',
                 "ALTER TABLE notices ADD COLUMN social_account VARCHAR(100) DEFAULT '' COMMENT '社交账号' AFTER age"),
                ('notices', 'education',
                 "ALTER TABLE notices ADD COLUMN education VARCHAR(20) DEFAULT '' COMMENT '学历' AFTER income"),
                ('pending_notices', 'education',
                 "ALTER TABLE pending_notices ADD COLUMN education VARCHAR(20) DEFAULT '' COMMENT '学历' AFTER income"),
                ('pending_notices', 'work_city',
                 "ALTER TABLE pending_notices ADD COLUMN work_city VARCHAR(50) DEFAULT '' COMMENT '工作城市' AFTER housing_location"),
                # 以下为会员订单表历史缺失字段（2026-09-15 补充）
                ('membership_orders', 'order_no',
                 "ALTER TABLE membership_orders ADD COLUMN order_no VARCHAR(32) NULL COMMENT '商户订单号' AFTER id"),
                ('membership_orders', 'transaction_id',
                 "ALTER TABLE membership_orders ADD COLUMN transaction_id VARCHAR(64) NULL COMMENT '微信支付交易单号' AFTER order_no"),
                # 实名认证字段补齐
                ('users', 'is_verified',
                 "ALTER TABLE users ADD COLUMN is_verified TINYINT(1) DEFAULT 0 COMMENT '是否实名认证(0=未认证,1=已认证)'"),
                ('users', 'id_card_name',
                 "ALTER TABLE users ADD COLUMN id_card_name VARCHAR(20) DEFAULT '' COMMENT '真实姓名'"),
                ('users', 'id_card_no_masked',
                 "ALTER TABLE users ADD COLUMN id_card_no_masked VARCHAR(30) DEFAULT '' COMMENT '脱敏身份证号'"),
                ('users', 'id_card_no_hash',
                 "ALTER TABLE users ADD COLUMN id_card_no_hash VARCHAR(64) DEFAULT '' COMMENT '身份证SHA256防重'"),
                ('users', 'verified_at',
                 "ALTER TABLE users ADD COLUMN verified_at DATETIME NULL COMMENT '认证时间'"),
                # 用户端登录 Token 版本号（退出登录/强制下线时自增）
                ('users', 'token_version',
                 "ALTER TABLE users ADD COLUMN token_version INT NOT NULL DEFAULT 1 COMMENT '登录令牌版本号'"),
                # 登录密码哈希（H5 手机号 + 密码登录）
                ('users', 'password_hash',
                 "ALTER TABLE users ADD COLUMN password_hash VARCHAR(255) NOT NULL DEFAULT '' COMMENT '登录密码哈希'"),
                # 卡片展示样式（2026-12-03 新增：letter 信笺 / ticket 票券，默认 ticket）
                ('notices', 'card_style',
                 "ALTER TABLE notices ADD COLUMN card_style VARCHAR(20) DEFAULT 'ticket' COMMENT '卡片样式(letter/ticket)' AFTER remark"),
            ]


            with db.engine.begin() as conn:
                for table, column, ddl in required_columns:
                    # 表不存在时跳过（create_all 已负责建表）
                    if not conn.execute(text("SHOW TABLES LIKE :t"), {'t': table}).fetchone():
                        continue
                    exists = conn.execute(
                        text("SHOW COLUMNS FROM `%s` LIKE :c" % table), {'c': column}
                    ).fetchone()
                    if not exists:
                        conn.execute(text(ddl))
                        app.logger.info(f"自动迁移: {table}.{column} 已补齐")

                # 房产城市改为自由文本：放宽列宽并更新注释（幂等）
                for table in ('notices', 'pending_notices'):
                    if not conn.execute(text("SHOW TABLES LIKE :t"), {'t': table}).fetchone():
                        continue
                    col = conn.execute(
                        text("SHOW COLUMNS FROM `%s` LIKE 'housing_location'" % table)
                    ).fetchone()
                    if col and 'varchar(50)' not in str(col[1]).lower():
                        conn.execute(text(
                            "ALTER TABLE `%s` MODIFY COLUMN housing_location "
                            "VARCHAR(50) DEFAULT '' COMMENT '房产城市(自由文本)'" % table
                        ))
                        app.logger.info(f"自动迁移: {table}.housing_location 已放宽为自由文本")

                # order_no 的唯一索引单独补齐（ADD COLUMN 时不带 UNIQUE，便于老数据为空值）
                if conn.execute(text("SHOW TABLES LIKE 'membership_orders'")).fetchone():
                    idx = conn.execute(text("SHOW INDEX FROM membership_orders WHERE Key_name = 'uk_order_no'")).fetchone()
                    if not idx:
                        conn.execute(text("ALTER TABLE membership_orders ADD UNIQUE KEY uk_order_no (order_no)"))
                        app.logger.info("自动迁移: membership_orders.uk_order_no 唯一索引已补齐")
        except Exception as e:
            # 若表未创建或连接异常，不阻断启动
            app.logger.warning(f"自动迁移检查失败（不阻断启动）: {e}")


    # 注册蓝图

    from routes.auth import auth_bp
    from routes.notice import notice_bp
    from routes.user import user_bp
    from routes.membership import membership_bp
    from routes.admin import admin_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(notice_bp, url_prefix='/api/notice')
    app.register_blueprint(user_bp, url_prefix='/api/user')
    app.register_blueprint(membership_bp, url_prefix='/api/membership')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)
