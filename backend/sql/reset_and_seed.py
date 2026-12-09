# backend/sql/reset_and_seed.py
"""
重置数据库并灌注测试数据。

数据规模：
  - 3 个可直接登录的预置账号（免费 / 普通会员 / 大会员）
  - 合计 100 条启事（3 条来自预置账号 + 97 条随机生成）
  - 若干心动、举报、待审样本，便于后台页面联调

照片说明：
  全部使用外链，且只有 10 张不同的照片（男 5 张 / 女 5 张），
  每条启事随机取 1~2 张。注意：外链图不落在本地 uploads 目录，
  删除启事时文件清理逻辑会自动跳过，不会误删。
"""
import os
import sys
import json
import random
from datetime import datetime, timedelta

# 加入 backend 到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from models import (db, User, Notice, NoticeView, MembershipOrder,
                    NoticeWish, Report, UserBlock, PendingNotice)

app = create_app()

TOTAL_NOTICES = 100
PRESET_NOTICE_COUNT = 3  # 预置账号各自发布 1 条

# 唯一 10 张照片的地址池（男 5 / 女 5），每条启事从中随机取 1~2 张
MALE_PHOTOS = [
    'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=600&q=70&auto=format&fit=crop',
    'https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=600&q=70&auto=format&fit=crop',
    'https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=600&q=70&auto=format&fit=crop',
    'https://images.unsplash.com/photo-1519085360753-af0119f7cbe7?w=600&q=70&auto=format&fit=crop',
    'https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?w=600&q=70&auto=format&fit=crop',
]
FEMALE_PHOTOS = [
    'https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=600&q=70&auto=format&fit=crop',
    'https://images.unsplash.com/photo-1438761681033-6461ffad8d80?w=600&q=70&auto=format&fit=crop',
    'https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=600&q=70&auto=format&fit=crop',
    'https://images.unsplash.com/photo-1517841905240-472988babdf9?w=600&q=70&auto=format&fit=crop',
    'https://images.unsplash.com/photo-1524504388940-b1c1722653e1?w=600&q=70&auto=format&fit=crop',
]

FIRST_NAMES_MALE = ['伟', '强', '磊', '洋', '勇', '军', '杰', '涛', '超', '明', '浩', '鑫', '俊', '博', '鹏', '宇', '晨', '轩', '凯', '飞', '翔', '毅']
FIRST_NAMES_FEMALE = ['芳', '娜', '敏', '静', '丽', '娟', '艳', '茜', '婷', '雪', '琳', '欣', '瑶', '菲', '雯', '倩', '琪', '涵', '雅', '宁', '萱', '薇', '洁']
LAST_NAMES = ['李', '王', '张', '刘', '陈', '杨', '赵', '黄', '周', '吴', '徐', '孙', '胡', '朱', '高', '林', '何', '郭', '马', '罗', '梁', '宋', '郑', '谢', '韩', '唐', '冯', '于', '董', '萧', '程', '曹', '袁', '邓', '许', '傅', '沈', '曾', '彭', '吕']

OCCUPATIONS_PUBLIC = ['黄冈市公务员', '市直属事业单位', '重点高中教师', '公立医院医生', '三甲医院护士', '国家电网员工', '中国烟草职工', '国有商业银行客户经理', '公安交警辅警', '区财政局科员']
OCCUPATIONS_PRIVATE = ['软件工程师', '建筑造价工程师', '室内设计师', '电商运营主管', '外贸经理', '民营企业会计', '律师事务所律师', '连锁餐饮店长', '新能源汽车销售', '私营企业主', '自媒体摄影师', '机械工程师']

# 年收入样本（万元/年）
INCOME_OPTIONS = [3, 4.5, 6, 8, 12, 15, 18, 25, 35, 45, 60]
# 与 H5 端筛选面板的学历选项保持一致
EDUCATION_OPTIONS = ['高中及以下', '中专/职高', '大专', '本科', '硕士', '博士及以上']
EDUCATION_WEIGHTS = [5, 8, 25, 40, 18, 4]  # 本科最多，博士最少

REMARKS_POOL = [
    "性格温和开朗，懂得体贴照顾人。黄州本地有全款房一套，父母均有社保退休金无负担。希望未来的TA性格阳光，三观相合，彼此尊重。",
    "工作稳定有责任心，平时喜欢打羽毛球、跑步和烘焙。希望寻找一位善良懂事、工作稳定、孝顺父母的伴侣一起奋斗。",
    "体制内工作，作息规律。黄冈本地有房有代步车。为人真诚稳重，无不良嗜好，期待遇到有缘人携手步入婚姻殿堂。",
    "热爱生活与旅行，性格独立且顾家。希望对方有上进心，懂得沟通包容，双方共同营造温馨幸福的小家庭。",
    "踏实能干，为人正直谦和。平时喜好看书、音乐和烹饪。父母为人随和善良。期待那个眼中有光、互相欣赏的TA。",
    "在武汉黄冈两地有发展，事业处于稳定上升期。生活简单充实，希望寻找三观一致、彼此有共同话题的另一半。",
    "医生职业，做事细心沉稳，对待感情认真专一。希望找到一位能相互理解、相濡以沫的人生挚友与伴侣。",
    "重点高中英语教师，性格温婉大方，知书达理。希望男方有责任担当、成熟稳重，年龄相仿。",
]

PRESET_USERS = [
    {
        "phone": "13800000001",
        "name": "张建国",
        "gender": "男",
        "age": 28,
        "height": 178,
        "weight": 70,
        "occupation": "黄冈市直公务员",
        "is_public_sector": True,
        "income": 15,
        "education": "本科",
        "housing_location": "本地",
        "social_account": "wx_zhangjg2026",
        "membership_type": "free",
        "remark": "黄冈本地公务员，性格稳重，有房有车。期待相遇善良有爱的你。",
    },
    {
        "phone": "13800000002",
        "name": "李晓雯",
        "gender": "女",
        "age": 26,
        "height": 165,
        "weight": 48,
        "occupation": "重点高中教师",
        "is_public_sector": True,
        "income": 8,
        "education": "硕士",
        "housing_location": "本地",
        "social_account": "teacher_wen",
        "membership_type": "member",
        "remark": "重点高中语文老师，喜欢书法和散步，知书达理。父母都是退休教师。",
    },
    {
        "phone": "13800000003",
        "name": "陈明辉",
        "gender": "男",
        "age": 31,
        "height": 182,
        "weight": 75,
        "occupation": "建筑设计主管",
        "is_public_sector": False,
        "income": 35,
        "education": "本科",
        "housing_location": "本地",
        "social_account": "arch_chen88",
        "membership_type": "vip",
        "remark": "年薪35w+，黄州两套房。性格随和开朗，热爱健身旅行，期待有缘女孩。",
    },
]

# 预置账号之外，再生成几个可用于联调举报/拉黑的普通用户
AUX_USERS = [
    {"phone": "13800000004", "name": "王海涛", "gender": "男"},
    {"phone": "13800000005", "name": "刘思琪", "gender": "女"},
    {"phone": "13800000006", "name": "周文博", "gender": "男"},
]


def _pick_images(gender):
    """按性别从固定的 10 张照片池中取 1~2 张（互不重复）"""
    pool = MALE_PHOTOS if gender == '男' else FEMALE_PHOTOS
    count = random.choice([1, 1, 2])  # 约 1/3 的启事带两张
    return random.sample(pool, count)


def _weighted_education():
    return random.choices(EDUCATION_OPTIONS, weights=EDUCATION_WEIGHTS, k=1)[0]


def _random_phone(used):
    while True:
        prefix = random.choice(['135', '136', '137', '138', '139', '150', '158', '159', '186', '188', '198'])
        phone = prefix + ''.join(str(random.randint(0, 9)) for _ in range(8))
        if phone not in used:
            used.add(phone)
            return phone


def clear_all():
    """删除并重建全部业务表（列结构可能已变更，仅清数据无法改变列类型）"""
    print('1. 重建数据表...')
    db.drop_all()
    db.create_all()
    print('   已重建：用户、启事、查看、订单、心动、举报、拉黑、待审')


def create_users():
    """写入预置账号与联调用辅助账号，返回可发布启事的预置用户"""
    print('2. 创建测试账号...')
    now = datetime.utcnow()
    created = []

    for p in PRESET_USERS:
        user = User(
            phone=p["phone"],
            name=p["name"],
            gender=p["gender"],
            occupation=p["occupation"],
            income=p["income"],
            is_public_sector=p["is_public_sector"],
            height=p["height"],
            weight=p["weight"],
            membership_type=p["membership_type"],
            membership_expire=now + timedelta(days=365) if p["membership_type"] != 'free' else None,
            last_login_at=now,
            created_at=now,
            updated_at=now,
        )
        db.session.add(user)
        db.session.flush()
        created.append((user, p))

    for a in AUX_USERS:
        db.session.add(User(
            phone=a["phone"], name=a["name"], gender=a["gender"],
            membership_type='free', last_login_at=now,
            created_at=now, updated_at=now,
        ))

    db.session.commit()
    print(f'   预置账号 {len(PRESET_USERS)} 个，辅助账号 {len(AUX_USERS)} 个')
    return created


def create_notices(preset_users):
    """生成合计 100 条启事：预置账号各 1 条 + 随机生成补足"""
    print('3. 生成启事数据...')
    now = datetime.utcnow()
    used_phones = {u.phone for u, _ in preset_users} | {a["phone"] for a in AUX_USERS}

    # 预置账号发布的启事
    for user, p in preset_users:
        db.session.add(Notice(
            user_id=user.id,
            publisher_role='本人',
            phone=p["phone"],
            name=p["name"],
            nickname=p["name"][0] + '同学',
            gender=p["gender"],
            age=p["age"],
            social_account=p["social_account"],
            housing_location=p["housing_location"],
            occupation=p["occupation"],
            income=p["income"],
            education=p["education"],
            is_public_sector=p["is_public_sector"],
            height=p["height"],
            weight=p["weight"],
            images=json.dumps(_pick_images(p["gender"]), ensure_ascii=False),
            remark=p["remark"],
            source='user',
            created_at=now,
            updated_at=now,
        ))

    # 随机生成剩余启事
    remain = TOTAL_NOTICES - PRESET_NOTICE_COUNT
    genders = ['男'] * (remain // 2) + ['女'] * (remain - remain // 2)
    random.shuffle(genders)

    for gender in genders:
        phone = _random_phone(used_phones)
        last_name = random.choice(LAST_NAMES)
        first_name = random.choice(FIRST_NAMES_MALE if gender == '男' else FIRST_NAMES_FEMALE)
        is_public = random.random() < 0.35

        db.session.add(Notice(
            user_id=0,
            publisher_role=random.choice(['本人', '本人', '本人', '父母', '亲戚']),
            phone=phone,
            name=last_name + first_name,
            nickname=last_name + ('先生' if gender == '男' else '女士'),
            gender=gender,
            age=random.randint(23, 42),
            social_account=f"wx_{phone[3:7]}_{random.randint(10, 99)}",
            housing_location='本地' if random.random() < 0.85 else '外地',
            occupation=random.choice(OCCUPATIONS_PUBLIC if is_public else OCCUPATIONS_PRIVATE),
            income=random.choice(INCOME_OPTIONS),
            education=_weighted_education(),
            is_public_sector=is_public,
            height=random.randint(170, 188) if gender == '男' else random.randint(155, 172),
            weight=random.randint(60, 85) if gender == '男' else random.randint(43, 62),
            images=json.dumps(_pick_images(gender), ensure_ascii=False),
            remark=random.choice(REMARKS_POOL),
            source='seed',
            created_at=now - timedelta(hours=random.randint(1, 240)),
            updated_at=now,
        ))

    db.session.commit()
    print(f'   共 {TOTAL_NOTICES} 条启事（预置 {PRESET_NOTICE_COUNT} + 随机 {remain}）')


def create_aux_data():
    """生成少量心动、举报、待审样本，供后台审核页面联调"""
    print('4. 生成联动样本...')
    now = datetime.utcnow()
    users = User.query.order_by(User.id).all()
    notices = Notice.query.order_by(Notice.id).all()
    if len(users) < 2 or len(notices) < 5:
        print('   数据不足，跳过')
        return

    # 心动记录：前两个用户各自收藏若干条启事
    wished = 0
    for user in users[:2]:
        for notice in random.sample(notices, 4):
            if notice.user_id == user.id:
                continue
            db.session.add(NoticeWish(user_id=user.id, notice_id=notice.id, created_at=now))
            wished += 1

    # 举报记录：待处理 + 已处理各一条
    reported = 0
    for i, user in enumerate(users[:2]):
        notice = notices[-(i + 1)]
        if notice.user_id == user.id:
            continue
        db.session.add(Report(
            reporter_id=user.id,
            notice_id=notice.id,
            reason=random.choice(['涉黄低俗', '虚假诈骗', '广告骚扰']),
            description='测试举报数据，用于联调后台举报处理流程。',
            status='pending' if i == 0 else 'resolved',
            handle_result='' if i == 0 else '已核实并下架处理',
            handled_at=None if i == 0 else now,
            created_at=now - timedelta(hours=i + 1),
        ))
        reported += 1

    # 待审启事：模拟第三方渠道推送
    pending_samples = [
        {"gender": "男", "age": 29, "occupation": "黄冈职业技术学院教师"},
        {"gender": "女", "age": 27, "occupation": "市第一人民医院护士"},
        {"gender": "女", "age": 33, "occupation": "银行柜员"},
    ]
    for s in pending_samples:
        db.session.add(PendingNotice(
            channel='aibao',
            phone=_random_phone({n.phone for n in notices}),
            name=random.choice(LAST_NAMES) + random.choice(
                FIRST_NAMES_MALE if s["gender"] == '男' else FIRST_NAMES_FEMALE),
            nickname='渠道用户' + str(random.randint(100, 999)),
            gender=s["gender"],
            age=s["age"],
            occupation=s["occupation"],
            income=random.choice(INCOME_OPTIONS),
            education=_weighted_education(),
            is_public_sector=random.random() < 0.5,
            height=random.randint(170, 185) if s["gender"] == '男' else random.randint(158, 170),
            weight=random.randint(60, 80) if s["gender"] == '男' else random.randint(45, 58),
            publisher_role='本人',
            housing_location='本地',
            images=json.dumps(_pick_images(s["gender"]), ensure_ascii=False),
            remark='第三方渠道同步的待审核启事，用于联调审核流程。',
            raw_data='{"source": "seed_sample"}',
            status='pending',
            created_at=now - timedelta(hours=random.randint(1, 48)),
        ))

    db.session.commit()
    print(f'   心动 {wished} 条，举报 {reported} 条，待审 {len(pending_samples)} 条')


def print_summary():
    counters = [
        ('用户', User), ('启事', Notice), ('查看记录', NoticeView),
        ('会员订单', MembershipOrder), ('心动', NoticeWish),
        ('举报', Report), ('拉黑', UserBlock), ('待审', PendingNotice),
    ]
    print('\n=== 数据核对 ===')
    for label, model in counters:
        print(f'  {label}: {model.query.count()}')
    # 统计照片：NOT IN 列表里不能带 NULL，否则整行判定为 NULL 而漏掉
    with_images = Notice.query.filter(
        Notice.images.isnot(None), Notice.images != '', Notice.images != '[]'
    ).count()
    one_photo = Notice.query.filter(Notice.images.regexp_match(r'^\["[^"]*"\]$')).count()
    print(f'  带照片的启事: {with_images}（其中单张 {one_photo} 条，双张 {with_images - one_photo} 条）')
    print(f'  不同照片数量: {len(MALE_PHOTOS) + len(FEMALE_PHOTOS)}（男 {len(MALE_PHOTOS)} / 女 {len(FEMALE_PHOTOS)}）')


def run_reset():
    with app.app_context():
        clear_all()
        preset_users = create_users()
        create_notices(preset_users)
        create_aux_data()
        print_summary()


if __name__ == '__main__':
    run_reset()
