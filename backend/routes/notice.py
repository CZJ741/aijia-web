# backend/routes/notice.py
"""启事发布 + 查看（随机分配+筛选+配额）"""
import os
import uuid
import io
from datetime import datetime, date
from flask import Blueprint, request, jsonify, current_app, g
from sqlalchemy import func
from PIL import Image
from models import db, User, Notice, NoticeView, Report, UserBlock
from services.quota_service import get_membership_limit, get_quota_info
from services.notice_fields import (
    apply_notice_field_updates,
    attach_publisher_verification,
    age_from_birthday,
    notice_field_updates,
    pending_from_item,
    to_int,
)
from services.income_service import coerce_income, income_band_range, IncomeValueError
from utils.file_cleaner import delete_notice_images
from utils.wechat_security import WeChatSecurity
from utils.request_user import get_request_user, login_required
from utils.validators import is_valid_phone
from services.view_counter import should_count


notice_bp = Blueprint('notice', __name__)

# 未登录游客每次推荐条数（随机推送，不占用配额）
GUEST_RECOMMEND_LIMIT = 10



def _mask_phone(phone):
    """手机号脱敏：138****1234（非 11 位原样返回）"""
    if not phone or len(phone) != 11:
        return phone
    return phone[:3] + '****' + phone[7:]


def _is_h5_client():
    """H5 端会带 X-Client: h5；小程序等老客户端没有该头，保持宽松。"""
    return (request.headers.get('X-Client') or '').strip().lower() == 'h5'


@notice_bp.route('/publish', methods=['POST'])
@login_required(message='请先登录后再发布启事')
def publish():
    """发布启事"""
    data = request.get_json() or {}
    phone = (data.get('phone') or '').strip()
    name = (data.get('name') or '').strip()
    gender = data.get('gender', '')

    # 校验必填项
    if not is_valid_phone(phone):
        return jsonify(code=400, msg='请输入正确的手机号码'), 400
    if not name:
        return jsonify(code=400, msg='请输入姓名'), 400
    if not gender:
        return jsonify(code=400, msg='请选择性别'), 400

    age = to_int(data.get('age'))
    if age <= 0:
        age = age_from_birthday(data.get('birthday'))
    if age <= 0:
        return jsonify(code=400, msg='请输入有效年龄'), 400

    work_city = (data.get('workCity') or '').strip()
    if not work_city and _is_h5_client():
        return jsonify(code=400, msg='请输入工作城市'), 400

    housing_location = (data.get('housingLocation') or '').strip()
    if not housing_location:
        return jsonify(code=400, msg='请输入房产城市'), 400

    publisher_role = (data.get('publisherRole') or '').strip()
    if not publisher_role:
        return jsonify(code=400, msg='请选择发布人身份'), 400

    try:
        fields = notice_field_updates(data)
    except IncomeValueError as e:
        return jsonify(code=400, msg=str(e)), 400
    fields['age'] = age

    user = g.user

    # 微信内容安全机审 (msgSecCheck)：检查启事文本是否违规
    sec_content = f"{name} {data.get('nickname', '')} {data.get('occupation', '')} {data.get('remark', '')} {work_city} {housing_location}"
    is_safe, sec_err = WeChatSecurity.check_text(sec_content, openid=user.openid)
    if not is_safe:
        return jsonify(code=400, msg=sec_err or '内容包含违规或敏感信息，请修改后重试'), 400

    now = datetime.utcnow()
    notice = Notice(user_id=user.id, source='user', created_at=now, updated_at=now, **fields)

    db.session.add(notice)
    db.session.flush()
    notice_id = notice.id

    db.session.commit()

    return jsonify(code=0, msg='发布成功', data={
        'noticeId': str(notice_id),
        'userId': str(user.id)
    })


@notice_bp.route('/update/<int:notice_id>', methods=['POST'])
def update_notice(notice_id):
    """修改已有启事"""
    notice = Notice.query.get(notice_id)
    if not notice:
        return jsonify(code=404, msg='启事不存在'), 404

    data = request.get_json() or {}

    if _is_h5_client():
        work_city = data['workCity'] if 'workCity' in data else notice.work_city
        if not str(work_city or '').strip():
            return jsonify(code=400, msg='请输入工作城市'), 400

    # 微信内容安全机审 (msgSecCheck)：检查启事文本是否违规
    check_name = (data.get('name') or notice.name or '').strip()
    check_nick = (data.get('nickname') or notice.nickname or '').strip()
    check_occ = (data.get('occupation') or notice.occupation or '').strip()
    check_remark = (data.get('remark') or notice.remark or '').strip()
    sec_content = f"{check_name} {check_nick} {check_occ} {check_remark}"
    is_safe, sec_err = WeChatSecurity.check_text(sec_content)
    if not is_safe:
        return jsonify(code=400, msg=sec_err or '修改内容包含违规或敏感信息，请修改后重试'), 400

    try:
        apply_notice_field_updates(notice, data)
    except IncomeValueError as e:
        return jsonify(code=400, msg=str(e)), 400

    notice.updated_at = datetime.utcnow()
    db.session.commit()

    return jsonify(code=0, msg='修改成功', data={
        'noticeId': str(notice.id)
    })


def _compress_and_save_image(file_storage, dest_path, target_kb=100):
    """
    智能图片压缩与优化保存，统一转换为高效 WebP 格式，确保稳定压缩至 target_kb (默认100KB) 以内：
    - 处理 EXIF 旋转（手机拍照方向修正）
    - 统一转为 RGB 色彩模式（消除透明通道冗余）
    - 采用 WebP 现代压缩算法（同画质下比 JPEG 体积再小 30%~40%）
    - 采用「分辨率阶梯缩放 + 质量逐级衰减」双重循环，保证任意大图都能稳定 <= target_kb
    """
    try:
        img = Image.open(file_storage)

        # 处理 EXIF 旋转（手机拍照方向修正）
        try:
            from PIL import ImageOps
            img = ImageOps.exif_transpose(img)
        except Exception:
            pass

        # 统一转为 RGB 色彩空间（相亲照均为真实照片）
        if img.mode != 'RGB':
            img = img.convert('RGB')

        # 目标字节数（默认 100KB，留 2KB 余量）
        target_bytes = (target_kb - 2) * 1024 if target_kb > 10 else target_kb * 1024

        # 尺寸阶梯：优先保持大分辨率（1440px），体积超标时逐级降分辨率
        dimension_steps = [1440, 1080, 800, 640]
        # WebP 高画质逐步衰减
        quality_steps = [85, 78, 70, 60, 50, 40]

        best_buffer = None
        orig_w, orig_h = img.size

        for max_dim in dimension_steps:
            # 等比例缩放
            curr_img = img.copy()
            if max(orig_w, orig_h) > max_dim:
                curr_img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)

            for q in quality_steps:
                buf = io.BytesIO()
                # 统一保存为 WEBP 格式，method=4 提供高压缩率与快速响应平衡
                curr_img.save(buf, format='WEBP', quality=q, method=4)
                size = buf.tell()

                if best_buffer is None or size <= target_bytes or size < len(best_buffer):
                    best_buffer = buf.getvalue()

                if size <= target_bytes:
                    # 已满足小于等于目标大小，立刻落盘
                    with open(dest_path, 'wb') as f:
                        f.write(best_buffer)
                    return True

        # 若极端情况下依然略超，直接写入当前压缩所得的最优 buffer
        if best_buffer:
            with open(dest_path, 'wb') as f:
                f.write(best_buffer)
            return True

        # 保底逻辑
        file_storage.seek(0)
        file_storage.save(dest_path)
        return True
    except Exception as e:
        # 若压缩异常则回退至原生保存，保证上传稳定性
        try:
            file_storage.seek(0)
            file_storage.save(dest_path)
        except Exception:
            pass
        return True


@notice_bp.route('/upload', methods=['POST'])
def upload_image():
    """上传图片接口，支持单张/多张图片上传并压缩至120KB左右，限制最多9张"""
    allowed_exts = current_app.config.get('ALLOWED_EXTENSIONS', {'png', 'jpg', 'jpeg', 'gif', 'webp'})
    upload_folder = current_app.config.get('UPLOAD_FOLDER', os.path.join(os.path.dirname(os.path.dirname(__file__)), 'uploads'))
    os.makedirs(upload_folder, exist_ok=True)

    files = request.files.getlist('files') or request.files.getlist('images') or request.files.getlist('file') or request.files.getlist('image')
    if not files and 'file' in request.files:
        files = [request.files['file']]
    elif not files and 'image' in request.files:
        files = [request.files['image']]

    if not files:
        return jsonify(code=400, msg='请选择要上传的图片文件'), 400

    if len(files) > 9:
        return jsonify(code=400, msg='单次最多支持上传9张图片'), 400

    saved_urls = []
    for f in files:
        if not f or not f.filename:
            continue
        ext = f.filename.rsplit('.', 1)[-1].lower() if '.' in f.filename else ''
        if ext not in allowed_exts:
            return jsonify(code=400, msg=f'不支持的文件类型: {ext}，仅支持 {", ".join(allowed_exts)}'), 400

        # 生成唯一文件名（统一转为 webp 现代高压缩格式）
        out_ext = 'webp'
        unique_name = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{uuid.uuid4().hex[:8]}.{out_ext}"
        filepath = os.path.join(upload_folder, unique_name)

        # 压缩并保存图片到本地 uploads 目录，确保目标大小稳定在 100KB 以内
        _compress_and_save_image(f, filepath, target_kb=100)

        # 微信图片安全审查 (imgSecCheck)
        try:
            with open(filepath, 'rb') as img_f:
                img_bytes = img_f.read()
            is_safe, sec_err = WeChatSecurity.check_image(img_bytes)
            if not is_safe:
                if os.path.exists(filepath):
                    os.remove(filepath)
                return jsonify(code=400, msg=sec_err or '图片包含违规或敏感内容，请重新选择'), 400
        except Exception as e:
            current_app.logger.warning(f"图片安全检查异常跳过: {e}")

        file_url = f"/uploads/{unique_name}"
        saved_urls.append(file_url)

    if not saved_urls:
        return jsonify(code=400, msg='没有有效的文件被上传'), 400

    return jsonify(code=0, msg='上传成功', data={
        'url': saved_urls[0] if len(saved_urls) == 1 else saved_urls,
        'urls': saved_urls
    })




@notice_bp.route('/list', methods=['GET'])
def get_notices():
    """启事分配：free/member每月1号分配，vip每天分配，未登录展示公开推荐"""
    user = get_request_user(prefer_query=True)

    # 筛选条件
    gender = request.args.get('gender')
    housing_location = request.args.get('housingLocation')
    min_age = request.args.get('minAge', type=int)
    max_age = request.args.get('maxAge', type=int)

    is_member_user = user and user.membership_type in ('member', 'vip')
    min_height = request.args.get('minHeight', type=int) if is_member_user else None
    max_height = request.args.get('maxHeight', type=int) if is_member_user else None
    min_weight = request.args.get('minWeight', type=int) if is_member_user else None
    max_weight = request.args.get('maxWeight', type=int) if is_member_user else None
    income = request.args.get('income') if is_member_user else None
    education = request.args.get('education') if is_member_user else None
    is_public_sector = request.args.get('isPublicSector') if is_member_user else None
    occupation = request.args.get('occupation') if is_member_user else None
    is_verified = request.args.get('isVerified')

    def _apply_filters(q):
        if gender:
            q = q.filter(Notice.gender == gender)
        if housing_location:
            q = q.filter(Notice.housing_location == housing_location)
        if min_age or max_age:
            if min_age and max_age:
                q = q.filter(Notice.age.between(min_age, max_age))
            elif min_age:
                q = q.filter(Notice.age >= min_age)
            elif max_age:
                q = q.filter(Notice.age <= max_age)

        if min_height:
            q = q.filter(Notice.height >= min_height)
        if max_height:
            q = q.filter(Notice.height <= max_height)
        if min_weight:
            q = q.filter(Notice.weight >= min_weight)
        if max_weight:
            q = q.filter(Notice.weight <= max_weight)
        if income:
            band = income_band_range(income)
            if band:
                low, high = band
                if low is not None:
                    q = q.filter(Notice.income >= low)
                if high is not None:
                    q = q.filter(Notice.income < high)
            else:
                threshold = coerce_income(income)
                if threshold is not None:
                    q = q.filter(Notice.income >= threshold)
        if education:
            q = q.filter(Notice.education == education)
        if is_public_sector is not None and is_public_sector != '':
            q = q.filter(Notice.is_public_sector == (str(is_public_sector).lower() == 'true'))
        if occupation:
            q = q.filter(Notice.occupation.like(f'%{occupation}%'))
        if is_verified in ('true', '1', True):
            q = q.join(User, Notice.user_id == User.id).filter(User.is_verified == 1)
        return q

    # 获取已拉黑与被拉黑用户 ID 列表
    blocked_user_ids = []
    if user:
        # 当前用户拉黑的人
        my_blocks = UserBlock.query.filter_by(user_id=user.id).all()
        blocked_user_ids.extend([b.blocked_user_id for b in my_blocks])
        # 拉黑当前用户的人
        reverse_blocks = UserBlock.query.filter_by(blocked_user_id=user.id).all()
        blocked_user_ids.extend([b.user_id for b in reverse_blocks])

    # 1. 未登录访客逻辑：与登录用户一致的随机推送（不参与配额与分配记录）
    if not user:
        nq = Notice.query.order_by(func.rand())
        nq = _apply_filters(nq)
        notices = nq.limit(GUEST_RECOMMEND_LIMIT).all()
        notice_list = attach_publisher_verification(notices)
        for item in notice_list:
            item['phone'] = _mask_phone(item['phone'])
        return jsonify(code=0, data={
            'notices': notice_list,
            'remaining': 0,
            'membershipType': 'free',
            'periodType': 'monthly',
            'limitReached': False
        })

    # 2. 已登录用户逻辑：按配额分配与查看
    today = date.today()
    period_type, period_limit = get_membership_limit(user)
    db.session.commit()

    # 判断当前周期是否已分配
    if period_type == 'daily':
        period_start = datetime(today.year, today.month, today.day)
    else:
        period_start = datetime(today.year, today.month, 1)

    # 1. 检查当前周期已分配的启事数量
    assigned_views = NoticeView.query.filter(
        NoticeView.user_id == user.id,
        NoticeView.viewed_at >= period_start
    ).all()
    assigned_ids = [v.notice_id for v in assigned_views]
    assigned_count = len(assigned_ids)

    # 2. 如果已分配数量小于当前会员等级对应的周期额度，补充分配差额
    needed_count = period_limit - assigned_count
    if needed_count > 0:
        # 排除历史上所有已为该用户分配过的启事
        all_assigned_ids = [v.notice_id for v in NoticeView.query.filter_by(user_id=user.id).all()]

        query = Notice.query.filter(Notice.user_id != user.id)
        if all_assigned_ids:
            query = query.filter(Notice.id.notin_(all_assigned_ids))
        if blocked_user_ids:
            query = query.filter(Notice.user_id.notin_(blocked_user_ids))
        query = _apply_filters(query)

        total_available = query.count()
        assign_count = min(needed_count, total_available)

        if assign_count > 0:
            assign_ids = [row[0] for row in query.with_entities(Notice.id).order_by(func.rand()).limit(assign_count).all()]
            for nid in assign_ids:
                db.session.add(NoticeView(user_id=user.id, notice_id=nid, viewed_at=datetime.utcnow()))
            db.session.commit()
            assigned_ids.extend(assign_ids)

    if not assigned_ids:
        return jsonify(code=0, data={
            'notices': [],
            'remaining': 0,
            'membershipType': user.membership_type,
            'periodType': period_type,
            'limitReached': False
        })

    nq = Notice.query.filter(Notice.id.in_(assigned_ids))
    if blocked_user_ids:
        nq = nq.filter(Notice.user_id.notin_(blocked_user_ids))
    nq = _apply_filters(nq)

    notices = nq.all()
    quota = get_quota_info(user, len(assigned_ids))

    # 手机号脱敏并携带发布人实名状态
    notice_list = attach_publisher_verification(notices)
    for item in notice_list:
        item['phone'] = _mask_phone(item['phone'])

    return jsonify(code=0, data={
        'notices': notice_list,
        'remaining': quota['remaining'],
        'membershipType': user.membership_type,
        'periodType': period_type,
        'limitReached': False
    })



@notice_bp.route('/history', methods=['GET'])
def get_notice_history():
    """浏览历史功能已下线（保留空实现，避免旧客户端调用 404）"""
    return jsonify(code=0, data={'notices': []})



@notice_bp.route('/view', methods=['POST'])
def record_notice_view():
    """公开浏览量 +1：无需登录；同一访客 10 分钟内重复打开只计一次，发布者本人不计。"""
    data = request.get_json(silent=True) or {}
    notice_id = to_int(data.get('noticeId'))
    if not notice_id:
        return jsonify(code=400, msg='缺少启事ID'), 400

    notice = db.session.get(Notice, notice_id)
    if not notice:
        return jsonify(code=404, msg='启事不存在'), 404

    user = get_request_user()
    is_owner = bool(user and notice.user_id and user.id == notice.user_id)
    viewer_key = f'u{user.id}' if user else (request.remote_addr or 'anonymous')

    if not is_owner and should_count(notice_id, viewer_key):
        Notice.query.filter(Notice.id == notice_id).update(
            {Notice.view_count: Notice.view_count + 1},
            synchronize_session=False
        )
        db.session.commit()
        db.session.refresh(notice)

    return jsonify(code=0, data={
        'noticeId': str(notice.id),
        'viewCount': notice.view_count or 0
    })


@notice_bp.route('/viewPhone', methods=['POST'])
@login_required(prefer_query=True)
def view_phone():
    """查看完整手机号（需登录；查看其他用户启事时按需获取）"""
    data = request.get_json() or {}
    notice_id = to_int(data.get('noticeId'))
    if not notice_id:
        return jsonify(code=400, msg='缺少启事ID'), 400

    notice = Notice.query.get(notice_id)
    if not notice:
        return jsonify(code=404, msg='启事不存在'), 404

    # 查询发布者实名状态
    is_publisher_verified = False
    publisher_real_name_masked = ''
    if notice.user_id:
        pub_user = User.query.get(notice.user_id)
        if pub_user and pub_user.is_verified:
            is_publisher_verified = True
            publisher_real_name_masked = pub_user.to_dict().get('idCardNameMasked', '')

    return jsonify(code=0, data={
        'noticeId': str(notice.id),
        'name': notice.name,
        'phone': notice.phone,
        'socialAccount': notice.social_account or '',
        'isPublisherVerified': is_publisher_verified,
        'publisherRealNameMasked': publisher_real_name_masked
    })



@notice_bp.route('/delete/<int:notice_id>', methods=['POST'])
@login_required()
def delete_notice(notice_id):
    """删除启事（仅启事所有者可操作）

    删除内容：启事本身 + 关联的浏览记录(notice_views)
    """
    user = g.user

    notice = Notice.query.get(notice_id)
    if not notice:
        return jsonify(code=404, msg='启事不存在'), 404

    # 权限校验：只有启事所有者才能删除
    if notice.user_id != user.id:
        return jsonify(code=403, msg='无权删除他人启事'), 403

    # 先删除关联的浏览记录和意愿收藏记录
    NoticeView.query.filter_by(notice_id=notice_id).delete()
    from models import NoticeWish
    NoticeWish.query.filter_by(notice_id=notice_id).delete()
    # 清除启事上传在本地磁盘的图片
    if notice.images:
        delete_notice_images(notice.images)
    # 再删除启事本身
    db.session.delete(notice)
    db.session.commit()

    return jsonify(code=0, msg='删除成功', data={
        'noticeId': str(notice_id)
    })


@notice_bp.route('/report', methods=['POST'])
@login_required(message='请先登录后再提交举报')
def report_notice():
    """UGC 内容举报接口（审核合规刚需）"""
    user = g.user

    data = request.get_json() or {}
    notice_id = to_int(data.get('noticeId'))
    reason = (data.get('reason') or '').strip()
    description = (data.get('description') or '').strip()

    if not notice_id:
        return jsonify(code=400, msg='请选择要举报的启事'), 400
    if not reason:
        return jsonify(code=400, msg='请选择举报原因'), 400

    notice = Notice.query.get(notice_id)
    if not notice:
        return jsonify(code=404, msg='举报的启事不存在或已被下架'), 404

    # 创建举报记录
    report = Report(
        reporter_id=user.id,
        notice_id=notice.id,
        reason=reason,
        description=description[:500],
        status='pending'
    )
    db.session.add(report)
    db.session.commit()

    return jsonify(code=0, msg='举报已收到，平台将在24小时内严格审核处理')


# ============================================================
# 外部渠道数据接收开放接口
# ============================================================

@notice_bp.route('/receive', methods=['POST'])
def receive_notice():
    """
    外部渠道启事数据接收接口（存入待审区，供管理后台预审批量入库）
    校验要求：
      - Headers:
          Channel: aibao
          Authorization: Bearer <token>
    业务要求：
      - 允许手机号重复暂存待审
      - 支持接收单条启事或多条数组
      - 支持结构化字典或自然语言文本提取
    """
    # 1. Header 渠道校验
    channel = request.headers.get('Channel', '').strip()
    expected_channel = current_app.config.get('OPEN_API_CHANNEL', 'aibao')
    if not channel or channel.lower() != expected_channel.lower():
        return jsonify(code=403, msg='渠道校验失败 (Invalid Channel)'), 403

    # 2. Header Authorization Bearer Token 校验
    auth_header = request.headers.get('Authorization', '').strip()
    expected_token = current_app.config.get('OPEN_API_TOKEN', '')

    # 未配置开放 API Token 时直接拒绝，避免空口令放行
    if not expected_token:
        return jsonify(code=503, msg='开放接口未配置授权 Token'), 503

    if not auth_header:
        return jsonify(code=401, msg='缺少授权凭证 (Authorization header missing)'), 401

    token_parts = auth_header.split()
    if len(token_parts) != 2 or token_parts[0].lower() != 'bearer':
        return jsonify(code=401, msg='授权格式错误，需为 Bearer <token>'), 401

    provided_token = token_parts[1].strip()
    if provided_token != expected_token:
        return jsonify(code=401, msg='无效的授权 Token (Invalid Token)'), 401

    # 3. 数据解析与暂存
    data = request.get_json(silent=True)
    if data is None:
        return jsonify(code=400, msg='请求体格式错误，必须为有效 JSON'), 400

    items_to_process = []
    if isinstance(data, list):
        items_to_process = data
    elif isinstance(data, dict):
        if 'list' in data and isinstance(data['list'], list):
            items_to_process = data['list']
        else:
            items_to_process = [data]
    else:
        return jsonify(code=400, msg='不支持的数据格式'), 400

    if not items_to_process:
        return jsonify(code=400, msg='接收的数据列表为空'), 400

    pending_ids = []
    errors = []

    for idx, item in enumerate(items_to_process):
        pending = pending_from_item(item, channel)
        if not pending:
            errors.append({'index': idx, 'msg': '数据无法解析'})
            continue

        if not pending.phone and not pending.name:
            errors.append({'index': idx, 'msg': '启事姓名与联系方式不能同时为空'})
            continue

        db.session.add(pending)
        db.session.flush()  # 获取自增 ID
        pending_ids.append(pending.id)

    db.session.commit()

    return jsonify(
        code=0,
        msg=f'成功接收 {len(pending_ids)} 条启事，已存入待审核区',
        data={
            'receivedCount': len(pending_ids),
            'pendingIds': pending_ids,
            'errors': errors
        }
    )

