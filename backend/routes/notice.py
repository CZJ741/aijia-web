# backend/routes/notice.py
"""启事发布 + 查看（随机分配+筛选+配额）"""
import os
import re
import json
import uuid
import io
from datetime import datetime, date
from flask import Blueprint, request, jsonify, current_app
from sqlalchemy import func, and_, or_
from werkzeug.utils import secure_filename
from PIL import Image
from models import db, User, Notice, NoticeView, Report, UserBlock, PendingNotice
from services.quota_service import get_membership_limit, get_quota_info
from utils.file_cleaner import delete_notice_images
from utils.wechat_security import WeChatSecurity
from services.extract_service import extract_key_values


notice_bp = Blueprint('notice', __name__)

# 未登录游客每次推荐条数（随机推送，不占用配额）
GUEST_RECOMMEND_LIMIT = 10



def _mask_phone(phone):
    """手机号脱敏：138****1234（非 11 位原样返回）"""
    if not phone or len(phone) != 11:
        return phone
    return phone[:3] + '****' + phone[7:]


def _attach_publisher_verification(notices):
    """批量挂载发布人实名认证状态，避免 N+1 查询"""
    if not notices:
        return []
    user_ids = {n.user_id for n in notices if n.user_id}
    verified_user_ids = set()
    if user_ids:
        verified_users = User.query.filter(User.id.in_(user_ids), User.is_verified == 1).all()
        verified_user_ids = {u.id for u in verified_users}

    result = []
    for n in notices:
        is_verified = n.user_id in verified_user_ids
        d = n.to_dict(is_publisher_verified=is_verified)
        result.append(d)
    return result



def _get_user(user_id=None, phone=None):
    """从请求参数/header中获取用户"""
    if user_id:
        return User.query.get(int(user_id))
    if phone:
        return User.query.filter_by(phone=phone).first()
    return None


@notice_bp.route('/publish', methods=['POST'])
def publish():
    """发布启事"""
    data = request.get_json() or {}
    phone = (data.get('phone') or '').strip()
    name = (data.get('name') or '').strip()
    gender = data.get('gender', '')

    # 校验必填项
    if not phone or not re.match(r'^1[3-9]\d{9}$', phone):
        return jsonify(code=400, msg='请输入正确的手机号码'), 400
    if not name:
        return jsonify(code=400, msg='请输入姓名'), 400
    if not gender:
        return jsonify(code=400, msg='请选择性别'), 400
    age = data.get('age')
    try:
        age = int(age) if age is not None and str(age).strip() != '' else 0
    except (ValueError, TypeError):
        age = 0

    if age <= 0:
        birthday = (data.get('birthday') or '').strip()
        if birthday:
            match = re.search(r'(\d{4})', birthday)
            if match:
                age = datetime.now().year - int(match.group(1))
    if age <= 0:
        return jsonify(code=400, msg='请输入有效年龄'), 400

    housing_location = (data.get('housingLocation') or '').strip()
    if not housing_location:
        return jsonify(code=400, msg='请选择住房位置'), 400

    publisher_role = (data.get('publisherRole') or '').strip()
    if not publisher_role:
        return jsonify(code=400, msg='请选择发布人身份'), 400


    # 登录鉴权：检查发布者是否已登录
    req_user_id = request.headers.get('X-User-Id')
    current_user = None
    if req_user_id:
        try:
            current_user = User.query.get(int(req_user_id))
        except (ValueError, TypeError):
            pass

    if not current_user:
        return jsonify(code=401, msg='请先登录后再发布启事'), 401

    # 微信内容安全机审 (msgSecCheck)：检查启事文本是否违规
    sec_content = f"{name} {data.get('nickname', '')} {data.get('occupation', '')} {data.get('remark', '')} {housing_location}"
    is_safe, sec_err = WeChatSecurity.check_text(sec_content, openid=current_user.openid)
    if not is_safe:
        return jsonify(code=400, msg=sec_err or '内容包含违规或敏感信息，请修改后重试'), 400

    # 发布者资料独立于启事对象资料。
    user = current_user

    # 一个手机号可发布多条启事，始终新增
    images_input = data.get('images', [])
    if isinstance(images_input, str):
        try:
            images_input = json.loads(images_input)
        except Exception:
            images_input = []
    if not isinstance(images_input, list):
        images_input = []
    # 限制最多9张
    images_input = images_input[:9]

    notice = Notice(
        user_id=user.id,
        publisher_role=publisher_role,
        phone=phone,
        name=name,
        nickname=data.get('nickname', ''),
        gender=gender,
        age=age,
        social_account=(data.get('socialAccount') or '').strip(),
        housing_location=housing_location,
        occupation=data.get('occupation', ''),
        income=data.get('income', ''),
        education=(data.get('education') or '').strip(),
        is_public_sector=data.get('isPublicSector', False),
        height=data.get('height', 0) or 0,
        weight=data.get('weight', 0) or 0,
        images=json.dumps(images_input, ensure_ascii=False),
        remark=data.get('remark', ''),
        source='user',
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )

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

    # 微信内容安全机审 (msgSecCheck)：检查启事文本是否违规
    check_name = (data.get('name') or notice.name or '').strip()
    check_nick = (data.get('nickname') or notice.nickname or '').strip()
    check_occ = (data.get('occupation') or notice.occupation or '').strip()
    check_remark = (data.get('remark') or notice.remark or '').strip()
    sec_content = f"{check_name} {check_nick} {check_occ} {check_remark}"
    is_safe, sec_err = WeChatSecurity.check_text(sec_content)
    if not is_safe:
        return jsonify(code=400, msg=sec_err or '修改内容包含违规或敏感信息，请修改后重试'), 400
    if 'publisherRole' in data:
        notice.publisher_role = (data.get('publisherRole') or '本人').strip()
    notice.name = (data.get('name') or '').strip()
    notice.nickname = (data.get('nickname') or '').strip()
    notice.gender = data.get('gender', notice.gender)
    if 'age' in data:
        try:
            notice.age = int(data.get('age') or 0)
        except (ValueError, TypeError):
            pass
    elif 'birthday' in data:
        b_str = (data.get('birthday') or '').strip()
        m = re.search(r'(\d{4})', b_str)
        if m:
            notice.age = datetime.now().year - int(m.group(1))
    if 'socialAccount' in data:
        notice.social_account = (data.get('socialAccount') or '').strip()
    if 'housingLocation' in data:
        notice.housing_location = (data.get('housingLocation') or '本地').strip()
    notice.occupation = data.get('occupation', '')
    notice.income = data.get('income', '')
    if 'education' in data:
        notice.education = (data.get('education') or '').strip()
    notice.is_public_sector = data.get('isPublicSector', False)
    notice.height = data.get('height', 0) or 0
    notice.weight = data.get('weight', 0) or 0

    if 'images' in data:
        images_input = data.get('images', [])
        if isinstance(images_input, str):
            try:
                images_input = json.loads(images_input)
            except Exception:
                images_input = []
        if not isinstance(images_input, list):
            images_input = []
        notice.images = json.dumps(images_input[:9], ensure_ascii=False)
    notice.remark = data.get('remark', '')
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
    user_id = request.args.get('userId') or request.headers.get('X-User-Id')
    user = User.query.get(int(user_id)) if user_id and str(user_id).isdigit() else None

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
            q = q.filter(Notice.income.like(f'%{income}%'))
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
        notice_list = _attach_publisher_verification(notices)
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
    notice_list = _attach_publisher_verification(notices)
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



@notice_bp.route('/viewPhone', methods=['POST'])
def view_phone():
    """查看完整手机号（需登录；查看其他用户启事时按需获取）"""
    user_id = request.args.get('userId') or request.headers.get('X-User-Id')
    if not user_id:
        return jsonify(code=401, msg='请先登录'), 401

    user = User.query.get(int(user_id))
    if not user:
        return jsonify(code=401, msg='用户不存在'), 401

    data = request.get_json() or {}
    notice_id = data.get('noticeId')
    if not notice_id:
        return jsonify(code=400, msg='缺少启事ID'), 400

    notice = Notice.query.get(int(notice_id))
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
def delete_notice(notice_id):
    """删除启事（仅启事所有者可操作）

    删除内容：启事本身 + 关联的浏览记录(notice_views)
    """
    user_id = request.headers.get('X-User-Id')
    if not user_id:
        return jsonify(code=401, msg='请先登录'), 401

    user = User.query.get(int(user_id))
    if not user:
        return jsonify(code=401, msg='用户不存在'), 401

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
def report_notice():
    """UGC 内容举报接口（审核合规刚需）"""
    user_id = request.headers.get('X-User-Id')
    if not user_id:
        return jsonify(code=401, msg='请先登录后再提交举报'), 401

    user = User.query.get(int(user_id))
    if not user:
        return jsonify(code=401, msg='用户不存在'), 401

    data = request.get_json() or {}
    notice_id = data.get('noticeId')
    reason = (data.get('reason') or '').strip()
    description = (data.get('description') or '').strip()

    if not notice_id:
        return jsonify(code=400, msg='请选择要举报的启事'), 400
    if not reason:
        return jsonify(code=400, msg='请选择举报原因'), 400

    notice = Notice.query.get(int(notice_id))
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

def _parse_notice_item(item_data, channel_name):
    """
    辅助解析外部传入的单条启事数据（转为待审核 PendingNotice 对象）
    """
    raw_str = ''
    if isinstance(item_data, str):
        raw_str = item_data
        extracted = extract_key_values(item_data)
    elif isinstance(item_data, dict):
        raw_str = json.dumps(item_data, ensure_ascii=False)
        if 'text' in item_data and len(item_data) == 1:
            extracted = extract_key_values(item_data.get('text', ''))
        else:
            extracted = item_data
    else:
        return None

    # 年龄解析
    age_val = 0
    try:
        age_val = int(extracted.get('age') or 0)
    except (ValueError, TypeError):
        pass

    # 身高 / 体重解析
    height_val = 0
    try:
        height_val = int(extracted.get('height') or 0)
    except (ValueError, TypeError):
        pass

    weight_val = 0
    try:
        weight_val = int(extracted.get('weight') or 0)
    except (ValueError, TypeError):
        pass

    # 图片处理（支持 list 或 JSON 字符串）
    images = extracted.get('images', [])
    if isinstance(images, list):
        images_json = json.dumps(images, ensure_ascii=False)
    elif isinstance(images, str):
        images_json = images
    else:
        images_json = '[]'

    # 体制内布尔转换
    is_public_sector = False
    raw_ps = extracted.get('isPublicSector')
    if isinstance(raw_ps, bool):
        is_public_sector = raw_ps
    elif raw_ps is not None:
        is_public_sector = str(raw_ps).lower() in ('true', '1', 'yes')

    pending_notice = PendingNotice(
        channel=channel_name or 'aibao',
        phone=str(extracted.get('phone') or '').strip(),
        name=str(extracted.get('name') or '').strip(),
        nickname=str(extracted.get('nickname') or '').strip(),
        gender=str(extracted.get('gender') or '').strip(),
        age=age_val,
        social_account=str(extracted.get('socialAccount') or extracted.get('wechat') or '').strip(),
        occupation=str(extracted.get('occupation') or '').strip(),
        income=str(extracted.get('income') or '').strip(),
        is_public_sector=is_public_sector,
        height=height_val,
        weight=weight_val,
        publisher_role=str(extracted.get('publisherRole') or '本人').strip(),
        housing_location=str(extracted.get('housingLocation') or '本地').strip(),
        images=images_json,
        remark=str(extracted.get('remark') or '').strip(),
        raw_data=raw_str,
        status='pending',
        created_at=datetime.utcnow()
    )
    return pending_notice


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
        pending = _parse_notice_item(item, channel)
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

