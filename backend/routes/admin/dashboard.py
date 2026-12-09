# backend/routes/admin/dashboard.py
"""运营仪表盘统计。"""
from datetime import datetime, timedelta

from flask import jsonify

from models import MembershipOrder, Notice, NoticeView, User
from utils.admin_auth import admin_required
from utils.money import cents_to_yuan

from . import admin_bp


@admin_bp.route('/dashboard/stats', methods=['GET'])
@admin_required
def dashboard_stats():
    """获取管理后台运营仪表盘核心统计指标"""
    now = datetime.utcnow()
    today_start = datetime(now.year, now.month, now.day)

    # 1. 核心数字指标
    total_users = User.query.count()
    today_users = User.query.filter(User.created_at >= today_start).count()

    total_notices = Notice.query.count()
    today_notices = Notice.query.filter(Notice.created_at >= today_start).count()

    # 会员等级统计
    free_users = User.query.filter_by(membership_type='free').count()
    member_users = User.query.filter_by(membership_type='member').count()
    vip_users = User.query.filter_by(membership_type='vip').count()

    # 财务数据 (数据库存分 -> 转换成元)
    paid_orders = MembershipOrder.query.filter_by(status='paid').all()
    total_revenue = cents_to_yuan(sum(o.amount for o in paid_orders))

    today_paid_orders = MembershipOrder.query.filter(
        MembershipOrder.status == 'paid',
        MembershipOrder.paid_at >= today_start
    ).all()
    today_revenue = cents_to_yuan(sum(o.amount for o in today_paid_orders))

    total_views = NoticeView.query.count()
    today_views = NoticeView.query.filter(NoticeView.viewed_at >= today_start).count()

    # 2. 性别分布
    male_count = Notice.query.filter_by(gender='男').count()
    female_count = Notice.query.filter_by(gender='女').count()

    # 3. 近 7 天趋势走势
    trend_dates = []
    trend_user_counts = []
    trend_notice_counts = []
    trend_order_revenues = []

    for i in range(6, -1, -1):
        day_date = (now - timedelta(days=i)).date()
        day_start = datetime(day_date.year, day_date.month, day_date.day)
        day_end = day_start + timedelta(days=1)
        trend_dates.append(day_date.strftime('%m-%d'))

        trend_user_counts.append(
            User.query.filter(User.created_at >= day_start, User.created_at < day_end).count()
        )
        trend_notice_counts.append(
            Notice.query.filter(Notice.created_at >= day_start, Notice.created_at < day_end).count()
        )

        day_orders = MembershipOrder.query.filter(
            MembershipOrder.status == 'paid',
            MembershipOrder.paid_at >= day_start,
            MembershipOrder.paid_at < day_end
        ).all()
        trend_order_revenues.append(cents_to_yuan(sum(o.amount for o in day_orders)))

    return jsonify(code=0, data={
        'overview': {
            'totalUsers': total_users,
            'todayUsers': today_users,
            'totalNotices': total_notices,
            'todayNotices': today_notices,
            'totalRevenue': total_revenue,
            'todayRevenue': today_revenue,
            'totalViews': total_views,
            'todayViews': today_views,
            'membership': {
                'free': free_users,
                'member': member_users,
                'vip': vip_users
            },
            'gender': {
                'male': male_count,
                'female': female_count
            }
        },
        'trends': {
            'dates': trend_dates,
            'users': trend_user_counts,
            'notices': trend_notice_counts,
            'revenues': trend_order_revenues
        }
    })
