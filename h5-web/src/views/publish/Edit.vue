<template>
  <div class="publish-edit-container">
    <!-- 顶部状态栏与草稿操作（与小程序一致） -->
    <div class="publish-header card">
      <div class="header-left">
        <span class="back-btn" @click="goBack">‹</span>
        <span class="publish-title">{{ isEdit ? '修改启事' : '发布启事' }}</span>
      </div>
      <div v-if="!isEdit" class="draft-action">
        <div class="btn-draft-save" @click="onSaveDraft">暂存</div>
        <div v-if="hasDraft" class="btn-draft-clear" @click="onClearDraft">清除暂存</div>
      </div>
    </div>

    <!-- 基本信息板块（原必填基本信息，去除红色侧边框与红字副标题） -->
    <div class="form-section card">
      <div class="section-title">基本信息</div>

      <!-- 发布身份（必填项） -->
      <div class="form-item">
        <span class="form-label">发布身份 <span class="required">*</span></span>
        <div class="radio-group-wrap">
          <div
            v-for="role in publisherRoles"
            :key="role"
            class="radio-option"
            :class="{ active: form.publisherRole === role }"
            @click="form.publisherRole = role"
          >
            <div class="radio-circle" :class="{ checked: form.publisherRole === role }"></div>
            <span class="radio-label">{{ role }}</span>
          </div>
        </div>
      </div>

      <div class="form-item">
        <span class="form-label">联系方式 <span class="required">*</span></span>
        <input
          class="form-input disabled-input"
          type="tel"
          maxlength="11"
          placeholder="登录手机号自动关联"
          :value="form.phone"
          disabled
        />
      </div>

      <!-- 实名认证提示条（仅未认证用户展示；已认证用户完全不展示，避免打扰） -->
      <div
        v-if="!userStore.userInfo?.isVerified"
        class="verify-banner-wrap is-unverified"
        @click="handleOpenVerify"
      >
        <div class="banner-left">
          <span class="banner-icon">✨</span>
          <div class="banner-texts">
            <span class="banner-title">建议完成发布人实名认证</span>
            <span class="banner-desc">通过真实身份核验后，启事点亮【已实名】权威特殊标识，大幅提升信任度</span>
          </div>
        </div>
        <div class="banner-right">
          <span class="banner-btn-text">去认证</span>
          <span class="arrow">›</span>
        </div>
      </div>

      <div class="form-item">

        <span class="form-label">姓名 <span class="required">*</span></span>
        <input
          v-model.trim="form.name"
          class="form-input"
          placeholder="请输入姓名"
          maxlength="10"
        />
      </div>

      <div class="form-item">
        <span class="form-label">性别 <span class="required">*</span></span>
        <div class="radio-group-wrap">
          <div
            class="radio-option"
            :class="{ active: form.gender === '男', 'active-male': form.gender === '男' }"
            @click="form.gender = '男'"
          >
            <div class="radio-circle" :class="{ checked: form.gender === '男', 'checked-male': form.gender === '男' }"></div>
            <span class="radio-label">男</span>
          </div>
          <div
            class="radio-option"
            :class="{ active: form.gender === '女', 'active-female': form.gender === '女' }"
            @click="form.gender = '女'"
          >
            <div class="radio-circle" :class="{ checked: form.gender === '女', 'checked-female': form.gender === '女' }"></div>
            <span class="radio-label">女</span>
          </div>
        </div>
      </div>

      <div class="form-row">
        <div class="form-col">
          <span class="form-label">年龄 <span class="required">*</span></span>
          <input
            v-model.number="form.age"
            class="form-input"
            type="number"
            placeholder="如 25"
            min="18"
            max="100"
          />
        </div>
        <div class="form-col">
          <span class="form-label">住房位置 <span class="required">*</span></span>
          <div class="radio-group-wrap">
            <div
              class="radio-option"
              :class="{ active: form.housingLocation === '本地' }"
              @click="form.housingLocation = '本地'"
            >
              <div class="radio-circle" :class="{ checked: form.housingLocation === '本地' }"></div>
              <span class="radio-label">本地</span>
            </div>
            <div
              class="radio-option"
              :class="{ active: form.housingLocation === '外地' }"
              @click="form.housingLocation = '外地'"
            >
              <div class="radio-circle" :class="{ checked: form.housingLocation === '外地' }"></div>
              <span class="radio-label">外地</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 图片上传板块（位于基本与详细条件中间，最多9张） -->
    <div class="form-section card">
      <div class="section-header-row">
        <span class="section-title mb-0">上传照片</span>
        <span class="section-subtitle">展示真实风采（{{ images.length }}/9）</span>
      </div>
      <div class="uploader-grid">
        <div
          v-for="(img, idx) in images"
          :key="img + '-' + idx"
          class="uploader-item"
          :class="{
            'is-dragging': draggingIndex === idx,
            'is-drag-over': isDragging && overIndex === idx && draggingIndex !== idx
          }"
          :data-drag-index="idx"
          draggable="true"
          @dragstart="onDragStart(idx, $event)"
          @dragover="onDragOver(idx, $event)"
          @drop="onDrop(idx, $event)"
          @dragend="onDragEnd"
          @touchstart="onTouchStart(idx, $event)"
          @touchmove="onTouchMove(idx, $event)"
          @touchend="onTouchEnd"
          @touchcancel="onTouchEnd"
        >
          <img class="uploader-img" :src="formatImageUrl(img)" alt="photo" @click="onPreviewImage(idx)" />
          <!-- 首图角标：第一张即启事封面 -->
          <div v-if="idx === 0" class="uploader-cover-badge">首图</div>
          <div class="uploader-delete" @click.stop="onDeleteImage(idx)">
            <span class="uploader-delete-icon">×</span>
          </div>
        </div>
        <div v-if="images.length < 9" class="uploader-add" @click="triggerChooseImage">
          <span class="uploader-add-icon">+</span>
          <span class="uploader-add-text">上传照片</span>
          <!-- 隐藏的原生文件上传 -->
          <input
            ref="fileInputRef"
            type="file"
            accept="image/*"
            multiple
            style="display: none;"
            @change="handleFileChange"
          />
        </div>
      </div>
    </div>

    <!-- 详细条件板块 -->
    <div class="form-section card">
      <div class="section-title">详细条件</div>

      <!-- 身高与体重并排 -->
      <div class="form-row">
        <div class="form-col">
          <span class="form-label">身高 (cm)</span>
          <input
            v-model="form.height"
            class="form-input"
            type="number"
            placeholder=""
          />
        </div>
        <div class="form-col">
          <span class="form-label">体重 (kg)</span>
          <input
            v-model="form.weight"
            class="form-input"
            type="number"
            placeholder=""
          />
        </div>
      </div>

      <!-- 职业与收入并排 -->
      <div class="form-row">
        <div class="form-col">
          <span class="form-label">职业</span>
          <input
            v-model.trim="form.occupation"
            class="form-input"
            placeholder=""
          />
        </div>
        <div class="form-col">
          <span class="form-label">年收入</span>
          <div class="inline-select-container">
            <div
              class="picker-value inline-dropdown-trigger"
              :class="{ placeholder: !form.income, active: showIncomeDropdown }"
              @click="showIncomeDropdown = !showIncomeDropdown"
            >
              <span class="trigger-label">{{ form.income || '请选择' }}</span>
              <span class="trigger-arrow" :class="{ open: showIncomeDropdown }">▾</span>
            </div>

            <!-- 就地展开的下拉菜单选项浮层 -->
            <div v-if="showIncomeDropdown" class="inline-dropdown-menu">
              <div
                v-for="item in incomeOptions"
                :key="item"
                class="inline-dropdown-item"
                :class="{ selected: form.income === item }"
                @click="onSelectIncome(item)"
              >
                <span>{{ item }}</span>
                <span v-if="form.income === item" class="item-check">✓</span>
              </div>
            </div>
            <!-- 点击背景遮罩关闭就地下拉 -->
            <div
              v-if="showIncomeDropdown"
              class="inline-dropdown-backdrop"
              @click="showIncomeDropdown = false"
            ></div>
          </div>
        </div>
      </div>

      <!-- 学历选择（非必填，就地下拉选择） -->
      <div class="form-row">
        <div class="form-col">
          <span class="form-label">学历</span>
          <div class="inline-select-container">
            <div
              class="picker-value inline-dropdown-trigger"
              :class="{ placeholder: !form.education, active: showEducationDropdown }"
              @click="showEducationDropdown = !showEducationDropdown"
            >
              <span class="trigger-label">{{ form.education || '请选择学历' }}</span>
              <span class="trigger-arrow" :class="{ open: showEducationDropdown }">▾</span>
            </div>

            <div v-if="showEducationDropdown" class="inline-dropdown-menu">
              <div
                v-for="item in educationOptions"
                :key="item"
                class="inline-dropdown-item"
                :class="{ selected: form.education === item }"
                @click="onSelectEducation(item)"
              >
                <span>{{ item }}</span>
                <span v-if="form.education === item" class="item-check">✓</span>
              </div>
            </div>
            <div
              v-if="showEducationDropdown"
              class="inline-dropdown-backdrop"
              @click="showEducationDropdown = false"
            ></div>
          </div>
        </div>
        <div class="form-col"></div>
      </div>

      <!-- 是否体制内 -->
      <div class="form-item">
        <span class="form-label">是否体制内</span>
        <div class="radio-group-wrap">
          <div
            class="radio-option"
            :class="{ active: form.isPublicSector === true }"
            @click="form.isPublicSector = true"
          >
            <div class="radio-circle" :class="{ checked: form.isPublicSector === true }"></div>
            <span class="radio-label">是</span>
          </div>
          <div
            class="radio-option"
            :class="{ active: form.isPublicSector === false }"
            @click="form.isPublicSector = false"
          >
            <div class="radio-circle" :class="{ checked: form.isPublicSector === false }"></div>
            <span class="radio-label">否</span>
          </div>
        </div>
      </div>

      <!-- 社交账号 -->
      <div class="form-item">
        <span class="form-label">社交账号</span>
        <input
          v-model.trim="form.socialAccount"
          class="form-input"
          placeholder="请输入微信号/QQ等社交账号"
        />
      </div>

      <!-- 备注 -->
      <div class="form-item">
        <span class="form-label">备注</span>
        <div class="textarea-wrap">
          <textarea
            v-model="form.remark"
            class="form-textarea"
            placeholder="请输入备注信息，如个人简介、择偶要求等"
            maxlength="500"
          ></textarea>
          <span class="char-count">{{ form.remark ? form.remark.length : 0 }}/500</span>
        </div>
      </div>
    </div>

    <!-- 底部提交按钮 -->
    <button
      class="btn-primary submit-btn"
      :disabled="submitting"
      @click="onSubmit"
    >
      {{ submitting ? '提交中...' : (isEdit ? '保存修改' : '发布') }}
    </button>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { showToast, showSuccessToast, showFailToast, showLoadingToast, closeToast, showImagePreview, showConfirmDialog } from 'vant'
import { useUserStore } from '@/stores/user'
import { publishNotice, updateNotice, uploadNoticeImage } from '@/api/notice'
import { formatImageUrl } from '@/utils/image'
import { useDragSort } from '@/composables/useDragSort'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const DRAFT_KEY = 'publish_draft'

const isEdit = ref(false)
const existingNoticeId = ref(null)
const hasDraft = ref(false)
const submitting = ref(false)
const fileInputRef = ref(null)
const showIncomeDropdown = ref(false)
const showEducationDropdown = ref(false)

const publisherRoles = ['本人', '父母', '亲戚', '朋友']

const incomeOptions = [
  '3万以下',
  '3-5万',
  '5-10万',
  '10-20万',
  '20-30万',
  '30-50万',
  '50万以上'
]

const educationOptions = [
  '高中及以下',
  '中专/职高',
  '大专',
  '本科',
  '硕士',
  '博士及以上'
]

const onSelectIncome = (item) => {
  form.income = item
  showIncomeDropdown.value = false
}

const onSelectEducation = (item) => {
  form.education = item
  showEducationDropdown.value = false
}

const form = reactive({
  publisherRole: '',
  phone: '',
  name: '',
  gender: '',
  age: '',
  housingLocation: '',
  occupation: '',
  isPublicSector: null,
  income: '',
  education: '',
  height: '',
  weight: '',
  socialAccount: '',
  remark: ''
})

const images = ref([])

// 图片拖拽排序：拖到第一位即成为启事首图
const {
  draggingIndex,
  overIndex,
  isDragging,
  onDragStart,
  onDragOver,
  onDrop,
  onDragEnd,
  onTouchStart,
  onTouchMove,
  onTouchEnd
} = useDragSort(images)

const goBack = () => {
  router.back()
}

// 检查并恢复草稿
const checkDraft = () => {
  const draftStr = localStorage.getItem(DRAFT_KEY)
  if (draftStr) {
    try {
      const draft = JSON.parse(draftStr)
      hasDraft.value = true
      Object.keys(draft.form || {}).forEach((key) => {
        if (key in form && draft.form[key] !== undefined && draft.form[key] !== null) {
          form[key] = draft.form[key]
        }
      })
      if (Array.isArray(draft.images) && draft.images.length > 0) {
        images.value = draft.images
      }
      showToast({ message: '已自动恢复暂存草稿', duration: 1500 })
    } catch (e) {
      localStorage.removeItem(DRAFT_KEY)
    }
  }
}

// 手动暂存草稿
const onSaveDraft = () => {
  const draftData = {
    form: { ...form },
    images: [...images.value],
    updatedAt: new Date().toISOString()
  }
  localStorage.setItem(DRAFT_KEY, JSON.stringify(draftData))
  hasDraft.value = true
  showSuccessToast('草稿已暂存')
}

// 清除暂存草稿
const onClearDraft = () => {
  showConfirmDialog({
    title: '提示',
    message: '确定清除暂存的草稿吗？'
  }).then(() => {
    localStorage.removeItem(DRAFT_KEY)
    hasDraft.value = false
    // 重置表单
    form.publisherRole = ''
    form.name = ''
    form.gender = ''
    form.age = ''
    form.housingLocation = ''
    form.occupation = ''
    form.isPublicSector = null
    form.income = ''
    form.height = ''
    form.weight = ''
    form.socialAccount = ''
    form.remark = ''
    images.value = []
    showSuccessToast('草稿已清除')
  }).catch(() => {})
}

// 触发图片选择
const triggerChooseImage = () => {
  if (fileInputRef.value) {
    fileInputRef.value.value = ''
    fileInputRef.value.click()
  }
}

// 处理图片上传
const handleFileChange = async (e) => {
  const files = e.target.files
  if (!files || files.length === 0) return

  const remainingCount = 9 - images.value.length
  const filesToUpload = Array.from(files).slice(0, remainingCount)

  showLoadingToast({
    message: '正在上传图片...',
    forbidClick: true,
    duration: 0
  })

  try {
    for (const file of filesToUpload) {
      if (file.size > 10 * 1024 * 1024) {
        showToast('图片不能超过 10MB')
        continue
      }
      const res = await uploadNoticeImage(file)
      if (res && (res.url || res.image_url)) {
        images.value.push(res.url || res.image_url)
      }
    }
    closeToast()
    showSuccessToast('上传完成')
  } catch (err) {
    closeToast()
    showFailToast('图片上传失败，请重试')
  }
}

// 删除图片
const onDeleteImage = (index) => {
  images.value.splice(index, 1)
}

// 预览图片
const onPreviewImage = (index) => {
  showImagePreview({
    images: images.value.map(formatImageUrl),
    startPosition: index,
    closeable: true
  })
}

// 实名认证入口：先拉取最新 profile，已认证用户仅提示，不进入认证弹窗
const handleOpenVerify = async () => {
  await userStore.fetchProfile()
  if (userStore.isVerified) {
    showToast('您已完成实名认证')
    return
  }
  userStore.openVerifyModal()
}

// 提交启事（完全对齐小程序校验与字段）
const onSubmit = async () => {
  if (!userStore.isLoggedIn) {
    userStore.openAuthModal()
    return
  }

  // 必填校验
  if (!form.publisherRole) {
    showToast('请选择发布身份')
    return
  }
  if (!form.name) {
    showToast('请输入姓名')
    return
  }
  if (!form.gender) {
    showToast('请选择性别')
    return
  }
  if (!form.age) {
    showToast('请输入年龄')
    return
  }
  const ageNum = parseInt(form.age, 10)
  if (isNaN(ageNum) || ageNum < 18 || ageNum > 100) {
    showToast('年龄请输入18至100之间的整数')
    return
  }
  if (!form.housingLocation) {
    showToast('请选择住房位置')
    return
  }

  const payload = {
    publisherRole: form.publisherRole || '本人',
    phone: form.phone || userStore.userInfo?.phone,
    name: form.name,
    gender: form.gender,
    age: ageNum,
    housingLocation: form.housingLocation,
    images: images.value,
    occupation: form.occupation || '',
    isPublicSector: form.isPublicSector,
    income: form.income || '',
    height: form.height ? parseInt(form.height, 10) : null,
    weight: form.weight ? parseInt(form.weight, 10) : null,
    socialAccount: form.socialAccount || '',
    remark: form.remark || ''
  }

  submitting.value = true
  showLoadingToast({
    message: isEdit.value ? '正在保存修改...' : '正在发布...',
    forbidClick: true,
    duration: 0
  })

  try {
    let res
    if (isEdit.value && existingNoticeId.value) {
      res = await updateNotice(existingNoticeId.value, payload)
    } else {
      res = await publishNotice(payload)
    }

    closeToast()
    if (!isEdit.value) {
      localStorage.removeItem(DRAFT_KEY)
    }

    showSuccessToast(isEdit.value ? '修改成功' : '发布成功')
    setTimeout(() => {
      router.back()
    }, 1200)
  } catch (err) {
    closeToast()
    console.error('Submit error:', err)
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  // 填充登录用户手机号
  if (userStore.userInfo?.phone) {
    form.phone = userStore.userInfo.phone
  }

  // 检查是否从编辑跳转而来
  const editDataStr = sessionStorage.getItem('editNoticeData')
  const editId = route.query.id
  if (editId && editDataStr) {
    try {
      const editData = JSON.parse(editDataStr)
      isEdit.value = true
      existingNoticeId.value = editId

      form.publisherRole = editData.publisherRole || '本人'
      form.phone = editData.phone || userStore.userInfo?.phone || ''
      form.name = editData.name || ''
      form.gender = editData.gender || ''
      form.age = editData.age || ''
      form.housingLocation = editData.housingLocation || ''
      form.occupation = editData.occupation || ''
      form.isPublicSector = typeof editData.isPublicSector === 'boolean' ? editData.isPublicSector : (editData.is_system_staff || null)
      form.income = editData.income || editData.income_level || ''
      form.height = editData.height || ''
      form.weight = editData.weight || ''
      form.socialAccount = editData.socialAccount || editData.wechat || ''
      form.remark = editData.remark || ''

      if (Array.isArray(editData.images) && editData.images.length > 0) {
        images.value = [...editData.images]
      } else if (editData.image_url) {
        images.value = [editData.image_url]
      }
    } catch (e) {
      console.error('Parse editNoticeData failed:', e)
    }
  } else {
    // 新增模式：检查是否存在草稿
    checkDraft()
  }
})
</script>

<style scoped>
/* 整个页面容器（统一使用全局页面底色变量，与卡片形成层次） */
.publish-edit-container {
  min-height: 100vh;
  background-color: var(--bg-color);
  padding: 9px 8px 30px;
  box-sizing: border-box;
}

/* 小程序同款卡片基础容器 */
.card {
  background: #ffffff;
  border-radius: 9px;
  padding: 10px 10px;
  margin-bottom: 8px;
  box-shadow: 0 2px 7px rgba(0, 0, 0, 0.03);
  box-sizing: border-box;
}

/* 顶部 Header */
.publish-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 9px 11px;
  background: linear-gradient(135deg, #ffffff 0%, #fffbf9 100%);
  border-radius: 9px;
  margin-bottom: 8px;
  box-shadow: 0 2px 7px rgba(231, 76, 60, 0.05);
}

.header-left {
  display: flex;
  align-items: center;
  gap: 6px;
}

.back-btn {
  font-size: 22px;
  font-weight: 300;
  color: #333;
  line-height: 1;
  cursor: pointer;
}

.publish-title {
  font-size: 16px;
  font-weight: 700;
  color: #222;
  letter-spacing: 1px;
}

.draft-action {
  display: flex;
  align-items: center;
  gap: 8px;
}

.btn-draft-save {
  font-size: 11.5px;
  color: #e74c3c;
  background: #fdf2f2;
  border: 1px solid #fecaca;
  padding: 3px 9px;
  border-radius: 15px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-draft-save:active {
  background: #fee2e2;
}

.btn-draft-clear {
  font-size: 11.5px;
  color: #94a3b8;
  padding: 4px 6px;
  cursor: pointer;
}

/* 实名认证提示引导条 */
.verify-banner-wrap {
  margin-top: 10px;
  margin-bottom: 12px;
  padding: 10px 12px;
  border-radius: 8px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  cursor: pointer;
  transition: all 0.2s ease;
}

.verify-banner-wrap.is-unverified {
  background: linear-gradient(135deg, #fffcf7 0%, #fff7eb 100%);
  border: 1px solid #fed7aa;
}

.verify-banner-wrap.is-verified {
  background: linear-gradient(135deg, #f4fbf7 0%, #e8f8f0 100%);
  border: 1px solid #a7f3d0;
}

.banner-left {
  display: flex;
  align-items: center;
  gap: 8px;
  flex: 1;
}

.banner-icon {
  font-size: 20px;
}

.banner-texts {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.banner-title {
  font-size: 13px;
  font-weight: 700;
  color: #1f2937;
}

.banner-desc {
  font-size: 10px;
  color: #64748b;
  line-height: 1.3;
}

.banner-right {
  display: flex;
  align-items: center;
  gap: 3px;
  margin-left: 8px;
}

.banner-btn-text {
  font-size: 12px;
  font-weight: 600;
}

.is-unverified .banner-btn-text {
  color: #d97706;
}

.is-verified .banner-btn-text {
  color: #059669;
}

.banner-right .arrow {
  font-size: 15px;
  color: #9ca3af;
}

/* 板块标题 */
.section-title {

  font-size: 14px;
  font-weight: 600;
  color: #1a1a1a;
  margin-bottom: 8px;
  padding-bottom: 6px;
  border-bottom: 1px solid #f2f2f2;
  display: flex;
  align-items: center;
}

.section-title::before {
  content: '';
  display: inline-block;
  width: 3px;
  height: 12px;
  background: #e74c3c;
  border-radius: 1.5px;
  margin-right: 6px;
}

.section-title.mb-0 {
  margin-bottom: 0;
}

.section-header-row {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  margin-bottom: 8px;
}

.section-subtitle {
  font-size: 11px;
  color: #999;
}

/* 表单行 */
.form-item {
  margin-bottom: 8px;
}

.form-item:last-child {
  margin-bottom: 0;
}

.form-label {
  font-size: 12.5px;
  font-weight: 500;
  color: #333;
  display: block;
  margin-bottom: 4px;
}

.required {
  color: #e74c3c;
  margin-left: 2px;
}

/* 输入框与选择器统一规范（淡蓝底色 #f2f7fd + 边框 #d5e5f5） */
.form-input {
  box-sizing: border-box;
  width: 100%;
  height: 34px;
  min-height: 34px;
  line-height: 34px;
  padding: 0 9px;
  border: 1px solid #d5e5f5;
  border-radius: 4px;
  font-size: 12.5px;
  color: #222;
  background: #f2f7fd;
  outline: none;
  transition: border-color 0.2s, background-color 0.2s, box-shadow 0.2s;
}

.form-input:focus {
  border-color: #3b82f6;
  background: #ffffff;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.12);
}

.form-input.disabled-input {
  background: #eef3f8 !important;
  color: #94a3b8;
  border-color: #e2e8f0;
}

.form-input.input-required {
  border-color: #cbdcf0;
  background-color: #f4f8fe;
}

/* 下拉展示值框 */
.picker-value {
  box-sizing: border-box;
  width: 100%;
  height: 34px;
  line-height: 34px;
  padding: 0 9px;
  border: 1px solid #d5e5f5;
  border-radius: 4px;
  font-size: 12.5px;
  color: #222;
  background: #f2f7fd;
  cursor: pointer;
}

.picker-value.placeholder {
  color: #94a3b8;
}

/* 就地下拉菜单容器及浮层 */
.inline-select-container {
  position: relative;
  width: 100%;
}

.inline-dropdown-trigger {
  display: flex;
  align-items: center;
  justify-content: space-between;
  user-select: none;
  transition: all 0.2s;
}

.inline-dropdown-trigger.active {
  border-color: #3b82f6;
  background: #ffffff;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.12);
}

.trigger-label {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.trigger-arrow {
  font-size: 12px;
  color: #94a3b8;
  transition: transform 0.2s ease;
  flex-shrink: 0;
  margin-left: 4px;
}

.trigger-arrow.open {
  transform: rotate(180deg);
  color: #3b82f6;
}

.inline-dropdown-menu {
  position: absolute;
  top: calc(100% + 4px);
  left: 0;
  right: 0;
  background: #ffffff;
  border-radius: 6px;
  border: 1px solid #d5e5f5;
  box-shadow: 0 6px 18px rgba(0, 0, 0, 0.12);
  z-index: 50;
  max-height: 190px;
  overflow-y: auto;
  padding: 4px 0;
  scrollbar-width: none;
  -ms-overflow-style: none;
  -webkit-overflow-scrolling: touch;
}

.inline-dropdown-menu::-webkit-scrollbar {
  display: none;
  width: 0;
  height: 0;
}

.inline-dropdown-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 12px;
  font-size: 12.5px;
  color: #334155;
  cursor: pointer;
  transition: background-color 0.15s;
}

.inline-dropdown-item:active {
  background-color: #f1f5f9;
}

.inline-dropdown-item.selected {
  color: #2563eb;
  background-color: #eff6ff;
  font-weight: 600;
}

.item-check {
  font-size: 12px;
  color: #2563eb;
  font-weight: bold;
}

.inline-dropdown-backdrop {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 49;
  background: transparent;
}

/* 并排双列表单布局 */
.form-row {
  display: flex;
  gap: 6px;
  margin-bottom: 8px;
}

.form-col {
  flex: 1;
  min-width: 0;
}

/* 单选勾选组 (Radio Choice Group - 小程序同款胶囊圆角 18px、浅蓝背景 #f2f7fd) */
.radio-group-wrap {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  padding: 2px 0;
}

.radio-option {
  display: flex;
  align-items: center;
  padding: 5px 10px;
  background: #f2f7fd;
  border: 1px solid #d5e5f5;
  border-radius: 16px;
  transition: all 0.2s ease;
  cursor: pointer;
  box-sizing: border-box;
}

.radio-circle {
  width: 14px;
  height: 14px;
  border-radius: 50%;
  border: 1.5px solid #cbd5e1;
  background: #ffffff;
  box-sizing: border-box;
  margin-right: 6px;
  position: relative;
  transition: all 0.2s ease;
  flex-shrink: 0;
}

.radio-circle.checked {
  border-color: #3b82f6;
  background: #3b82f6;
}

.radio-circle.checked::after {
  content: '';
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: #ffffff;
}

.radio-label {
  font-size: 12.5px;
  color: #334155;
  font-weight: 500;
  line-height: 1;
}

/* 默认激活态 */
.radio-option.active {
  background: #e8f2fe;
  border-color: #93c5fd;
}

.radio-option.active .radio-label {
  color: #1d4ed8;
  font-weight: 600;
}

/* 男生高亮蓝 */
.radio-option.active-male {
  background: #eff6ff;
  border-color: #93c5fd;
}

.radio-circle.checked-male {
  border-color: #3b82f6;
  background: #3b82f6;
}

.radio-option.active-male .radio-label {
  color: #1d4ed8;
}

/* 女生高亮粉 */
.radio-option.active-female {
  background: #fdf2f8;
  border-color: #fbcfe8;
}

.radio-circle.checked-female {
  border-color: #ec4899;
  background: #ec4899;
}

.radio-option.active-female .radio-label {
  color: #be185d;
}

/* 图片上传网格（4列，单图缩小约30%） */
.uploader-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 7px;
  margin-top: 5px;
}

.uploader-item,
.uploader-add {
  aspect-ratio: 1;
  border-radius: 6px;
  position: relative;
  overflow: hidden;
}

/* 拖拽排序状态 */
.uploader-item {
  cursor: grab;
  touch-action: pan-y;
  transition: transform 0.15s ease, opacity 0.15s ease, box-shadow 0.15s ease;
}

.uploader-item.is-dragging {
  opacity: 0.45;
  cursor: grabbing;
  transform: scale(0.94);
}

.uploader-item.is-drag-over {
  box-shadow: 0 0 0 2px #ff5e62 inset;
}

.uploader-item.is-drag-over::after {
  content: '';
  position: absolute;
  inset: 0;
  background: rgba(255, 94, 98, 0.12);
  pointer-events: none;
}

/* 首图角标 */
.uploader-cover-badge {
  position: absolute;
  left: 0;
  bottom: 0;
  padding: 1px 5px;
  font-size: 9px;
  line-height: 1.5;
  color: #ffffff;
  background: rgba(255, 94, 98, 0.92);
  border-radius: 0 5px 0 5px;
  z-index: 9;
  pointer-events: none;
}

.uploader-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.uploader-delete {
  position: absolute;
  top: 3px;
  right: 3px;
  width: 16px;
  height: 16px;
  border-radius: 50%;
  background: rgba(0, 0, 0, 0.65);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 10;
  cursor: pointer;
}

.uploader-delete-icon {
  color: #fff;
  font-size: 13px;
  line-height: 1;
  font-weight: bold;
}

.uploader-add {
  border: 1px dashed #d1d5db;
  background: #f9fafb;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
  cursor: pointer;
}

.uploader-add:active {
  background: #f3f4f6;
  border-color: #ff9b7e;
}

.uploader-add-icon {
  font-size: 18px;
  color: #9ca3af;
  line-height: 1;
  margin-bottom: 2px;
}

.uploader-add-text {
  font-size: 10px;
  color: #6b7280;
}

/* 文本域与字数统计 */
.textarea-wrap {
  position: relative;
}

.form-textarea {
  box-sizing: border-box;
  width: 100%;
  min-height: 62px;
  padding: 7px 9px 17px;
  border: 1px solid #d5e5f5;
  border-radius: 4px;
  font-size: 12.5px;
  color: #222;
  background: #f2f7fd;
  outline: none;
  resize: none;
  line-height: 1.5;
  transition: border-color 0.2s, background-color 0.2s, box-shadow 0.2s;
}

.form-textarea:focus {
  border-color: #3b82f6;
  background: #ffffff;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.12);
}

.char-count {
  position: absolute;
  right: 7px;
  bottom: 4px;
  font-size: 10.5px;
  color: #94a3b8;
}

/* 提交按钮（小程序同款红橙渐变大圆角按钮） */
.submit-btn {
  margin: 12px 0 16px;
  width: 100%;
  height: 37px;
  line-height: 37px;
  padding: 0;
  border-radius: 18.5px;
  background: linear-gradient(135deg, #ff6b52 0%, #e74c3c 100%);
  box-shadow: 0 3px 8px rgba(231, 76, 60, 0.25);
  font-size: 14px;
  font-weight: 600;
  color: #ffffff;
  border: none;
  cursor: pointer;
  letter-spacing: 1px;
  transition: all 0.2s;
}

.submit-btn:active {
  transform: scale(0.98);
  opacity: 0.9;
}

.submit-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
</style>
