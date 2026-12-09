import json
import unittest
from datetime import datetime
from decimal import Decimal

from models import Notice, PendingNotice
from services.income_service import IncomeValueError
from services.notice_fields import (
    age_from_birthday,
    apply_notice_field_updates,
    extracted_notice_values,
    images_to_json,
    normalize_images,
    notice_field_updates,
    notice_values_from_pending,
)


class ImageFieldTests(unittest.TestCase):
    def test_normalize_accepts_list_and_json_string(self):
        self.assertEqual(normalize_images(['a.jpg', 'b.jpg']), ['a.jpg', 'b.jpg'])
        self.assertEqual(normalize_images('["a.jpg"]'), ['a.jpg'])

    def test_normalize_caps_at_nine_and_drops_invalid(self):
        self.assertEqual(len(normalize_images([str(i) for i in range(12)])), 9)
        self.assertEqual(normalize_images('not-json'), [])
        self.assertEqual(normalize_images(None), [])

    def test_images_to_json_roundtrip(self):
        self.assertEqual(json.loads(images_to_json(['a.jpg'])), ['a.jpg'])


class NoticeFieldUpdateTests(unittest.TestCase):
    def test_camel_case_mapping_and_coercion(self):
        updates = notice_field_updates({
            'name': ' 张三 ',
            'socialAccount': 'wx-123',
            'workCity': '武汉',
            'housingLocation': '黄冈',
            'age': '28',
            'height': '178',
            'isPublicSector': 'true',
            'images': ['a.jpg'],
        })
        self.assertEqual(updates['name'], '张三')
        self.assertEqual(updates['social_account'], 'wx-123')
        self.assertEqual(updates['work_city'], '武汉')
        self.assertEqual(updates['housing_location'], '黄冈')
        self.assertEqual(updates['age'], 28)
        self.assertEqual(updates['height'], 178)
        self.assertIs(updates['is_public_sector'], True)
        self.assertEqual(json.loads(updates['images']), ['a.jpg'])

    def test_blank_required_field_keeps_old_value(self):
        updates = notice_field_updates({'name': '', 'phone': '  '})
        self.assertNotIn('name', updates)
        self.assertNotIn('phone', updates)

    def test_blank_optional_field_clears_value(self):
        updates = notice_field_updates({'remark': ''})
        self.assertEqual(updates['remark'], '')

    def test_birthday_falls_back_to_age(self):
        year = datetime.now().year
        updates = notice_field_updates({'birthday': f'{year - 30}-01-01'})
        self.assertEqual(updates['age'], 30)

    def test_invalid_income_raises(self):
        with self.assertRaises(IncomeValueError):
            notice_field_updates({'income': '很高'})

    def test_apply_patch_only_touches_present_fields(self):
        notice = Notice(name='原名', remark='原备注', age=30)
        apply_notice_field_updates(notice, {'name': '新名'})
        self.assertEqual(notice.name, '新名')
        self.assertEqual(notice.remark, '原备注')
        self.assertEqual(notice.age, 30)


class ExtractedValueTests(unittest.TestCase):
    def test_defaults_are_filled(self):
        values = extracted_notice_values({'name': '李四', 'gender': '女'})
        self.assertEqual(values['publisher_role'], '本人')
        self.assertEqual(values['work_city'], '')
        self.assertEqual(values['housing_location'], '')
        self.assertEqual(values['height'], 0)
        self.assertEqual(json.loads(values['images']), [])

    def test_wechat_alias_maps_to_social_account(self):
        values = extracted_notice_values({'wechat': 'wx-alias'})
        self.assertEqual(values['social_account'], 'wx-alias')

    def test_pending_values_follow_pending_record(self):
        pending = PendingNotice(
            name='王五', gender='男', age=29, income=Decimal('12.5'),
            publisher_role='父母', work_city='武汉', housing_location='黄冈', images='["x.jpg"]'
        )
        values = notice_values_from_pending(pending)
        self.assertEqual(values['name'], '王五')
        self.assertEqual(values['income'], Decimal('12.5'))
        self.assertEqual(values['publisher_role'], '父母')
        self.assertEqual(values['work_city'], '武汉')
        self.assertEqual(values['housing_location'], '黄冈')
        self.assertEqual(json.loads(values['images']), ['x.jpg'])


class AgeHelperTests(unittest.TestCase):
    def test_age_from_birthday(self):
        year = datetime.now().year
        self.assertEqual(age_from_birthday(f'{year - 25}-06-01'), 25)

    def test_age_from_birthday_invalid(self):
        self.assertEqual(age_from_birthday(''), 0)
        self.assertEqual(age_from_birthday('不详'), 0)


if __name__ == '__main__':
    unittest.main()
