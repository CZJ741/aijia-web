<template>
  <div class="filter-bar">
    <!-- 基础筛选主栏（直接呈现三大基础项下拉菜单 + 高级筛选展开按钮） -->
    <div class="filter-main-bar">
      <div class="dropdown-group">
        <!-- 1. 性别下拉选择 -->
        <div class="inline-filter-col">
          <div
            class="dropdown-trigger"
            :class="{ active: filters.gender !== '', open: activeDropdown === 'gender' }"
            @click="toggleDropdown('gender')"
          >
            <span class="dropdown-title">{{ genderLabel }}</span>
            <span class="dropdown-arrow" :class="{ open: activeDropdown === 'gender' }">▾</span>
          </div>

          <!-- 性别就地下拉菜单 -->
          <div v-if="activeDropdown === 'gender'" class="inline-dropdown-menu">
            <div
              v-for="item in genderColumns"
              :key="item.value"
              class="inline-dropdown-item"
              :class="{ selected: filters.gender === item.value }"
              @click="selectOption('gender', item.value)"
            >
              <span>{{ item.text }}</span>
              <span v-if="filters.gender === item.value" class="item-check">✓</span>
            </div>
          </div>
        </div>

        <!-- 2. 住房下拉选择 -->
        <div class="inline-filter-col">
          <div
            class="dropdown-trigger"
            :class="{ active: filters.housing !== '', open: activeDropdown === 'housing' }"
            @click="toggleDropdown('housing')"
          >
            <span class="dropdown-title">{{ housingLabel }}</span>
            <span class="dropdown-arrow" :class="{ open: activeDropdown === 'housing' }">▾</span>
          </div>

          <!-- 住房就地下拉菜单 -->
          <div v-if="activeDropdown === 'housing'" class="inline-dropdown-menu">
            <div
              v-for="item in housingColumns"
              :key="item.value"
              class="inline-dropdown-item"
              :class="{ selected: filters.housing === item.value }"
              @click="selectOption('housing', item.value)"
            >
              <span>{{ item.text }}</span>
              <span v-if="filters.housing === item.value" class="item-check">✓</span>
            </div>
          </div>
        </div>

        <!-- 3. 年龄下拉选择 -->
        <div class="inline-filter-col">
          <div
            class="dropdown-trigger"
            :class="{ active: filters.ageRange !== '', open: activeDropdown === 'age' }"
            @click="toggleDropdown('age')"
          >
            <span class="dropdown-title">{{ ageLabel }}</span>
            <span class="dropdown-arrow" :class="{ open: activeDropdown === 'age' }">▾</span>
          </div>

          <!-- 年龄就地下拉菜单 -->
          <div v-if="activeDropdown === 'age'" class="inline-dropdown-menu">
            <div
              v-for="item in ageColumns"
              :key="item.value"
              class="inline-dropdown-item"
              :class="{ selected: filters.ageRange === item.value }"
              @click="selectOption('ageRange', item.value)"
            >
              <span>{{ item.text }}</span>
              <span v-if="filters.ageRange === item.value" class="item-check">✓</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧高级筛选触发入口 -->
      <div
        class="advanced-btn"
        :class="{ open: expanded }"
        @click="onToggleExpand"
      >
        <span class="advanced-text">高级筛选</span>
        <span class="advanced-arrow" :class="{ open: expanded }">▾</span>
        <div v-if="hasAdvancedFilter" class="active-dot"></div>
      </div>
    </div>

    <!-- 就地下拉菜单全局点击外部关闭遮罩 -->
    <div
      v-if="activeDropdown"
      class="inline-dropdown-backdrop"
      @click="closeDropdown"
    ></div>

    <!-- 已选高级筛选条件标签栏 -->
    <div v-if="activeAdvancedTags.length > 0" class="active-filters-bar">
      <div class="active-tags-scroll">
        <div
          v-for="tag in activeAdvancedTags"
          :key="tag.key"
          class="active-tag"
          @click="removeFilter(tag.key)"
        >
          <span class="active-tag-text">{{ tag.label }}</span>
          <span class="active-tag-close">✕</span>
        </div>
      </div>
      <span class="clear-all-btn" @click="handleClearAdvanced">清空</span>
    </div>

    <!-- 高级筛选面板（展开后呈现会员专享进阶维度） -->
    <div v-if="expanded" class="advanced-panel">
      <div class="panel-header">
        <div class="panel-title-left">
          <span class="vip-tag">👑 会员专享</span>
        </div>
      </div>

      <!-- 身高 -->
      <div class="filter-row">
        <span class="row-label">身高 (cm)</span>
        <div class="option-flow">
          <div
            v-for="item in heightOptions"
            :key="item.value"
            class="opt-chip"
            :class="{ selected: tempFilter.height === item.value }"
            @click="onSelectTemp('height', item.value)"
          >
            {{ item.label }}
          </div>
        </div>
      </div>

      <!-- 体重 -->
      <div class="filter-row">
        <span class="row-label">体重 (kg)</span>
        <div class="option-flow">
          <div
            v-for="item in weightOptions"
            :key="item.value"
            class="opt-chip"
            :class="{ selected: tempFilter.weight === item.value }"
            @click="onSelectTemp('weight', item.value)"
          >
            {{ item.label }}
          </div>
        </div>
      </div>

      <!-- 体制内 -->
      <div class="filter-row">
        <span class="row-label">体制内单位</span>
        <div class="option-flow">
          <div
            class="opt-chip"
            :class="{ selected: tempFilter.isPublicSector === '' }"
            @click="onSelectTemp('isPublicSector', '')"
          >
            不限
          </div>
          <div
            class="opt-chip"
            :class="{ selected: tempFilter.isPublicSector === 'true' }"
            @click="onSelectTemp('isPublicSector', 'true')"
          >
            体制内
          </div>
          <div
            class="opt-chip"
            :class="{ selected: tempFilter.isPublicSector === 'false' }"
            @click="onSelectTemp('isPublicSector', 'false')"
          >
            非体制内
          </div>
        </div>
      </div>

      <!-- 收入 -->
      <div class="filter-row">
        <span class="row-label">收入水平</span>
        <div class="option-flow">
          <div
            v-for="item in incomeOptions"
            :key="item.value"
            class="opt-chip"
            :class="{ selected: tempFilter.income === item.value }"
            @click="onSelectTemp('income', item.value)"
          >
            {{ item.label }}
          </div>
        </div>
      </div>

      <!-- 学历 -->
      <div class="filter-row">
        <span class="row-label">学历要求</span>
        <div class="option-flow">
          <div
            v-for="item in educationOptions"
            :key="item.value"
            class="opt-chip"
            :class="{ selected: tempFilter.education === item.value }"
            @click="onSelectTemp('education', item.value)"
          >
            {{ item.label }}
          </div>
        </div>
      </div>

      <!-- 实名认证 -->
      <div class="filter-row">
        <span class="row-label">实名认证</span>
        <div class="option-flow">
          <div
            class="opt-chip"
            :class="{ selected: tempFilter.isVerified === '' }"
            @click="onSelectTemp('isVerified', '')"
          >
            不限
          </div>
          <div
            class="opt-chip"
            :class="{ selected: tempFilter.isVerified === 'true' }"
            @click="onSelectTemp('isVerified', 'true')"
          >
            🛡️ 已认证
          </div>
        </div>
      </div>

      <!-- 底部重置与应用按钮 -->
      <div class="panel-bottom-actions">
        <div class="btn-panel-reset" @click="handleReset">重置</div>
        <div class="btn-panel-confirm" @click="handleApply">应用</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'

const emit = defineEmits(['filter-change'])

const expanded = ref(false)
const activeDropdown = ref(null) // 'gender' | 'housing' | 'age' | null

const filters = reactive({
  gender: '',
  housing: '',
  ageRange: '',
  height: '',
  weight: '',
  income: '',
  education: '',
  isPublicSector: '',
  isVerified: ''
})

const tempFilter = reactive({
  height: '',
  weight: '',
  income: '',
  education: '',
  isPublicSector: '',
  isVerified: ''
})

const genderColumns = [
  { text: '不限', value: '' },
  { text: '男', value: '男' },
  { text: '女', value: '女' }
]

const housingColumns = [
  { text: '不限', value: '' },
  { text: '本地房', value: '本地' },
  { text: '外地房', value: '外地' }
]

const ageColumns = [
  { text: '不限', value: '' },
  { text: '18-25岁', value: '18-25' },
  { text: '26-30岁', value: '26-30' },
  { text: '31-35岁', value: '31-35' },
  { text: '36-40岁', value: '36-40' },
  { text: '41-50岁', value: '41-50' },
  { text: '50岁以上', value: '50-100' }
]

const heightOptions = [
  { label: '不限', value: '' },
  { label: '150-160', value: '150-160' },
  { label: '160-170', value: '160-170' },
  { label: '170-180', value: '170-180' },
  { label: '180-190', value: '180-190' },
  { label: '190以上', value: '190-220' }
]

const weightOptions = [
  { label: '不限', value: '' },
  { label: '40-50', value: '40-50' },
  { label: '50-60', value: '50-60' },
  { label: '60-70', value: '60-70' },
  { label: '70-80', value: '70-80' },
  { label: '80以上', value: '80-120' }
]

const incomeOptions = [
  { label: '不限', value: '' },
  { label: '3万以下', value: '3万以下' },
  { label: '3-5万', value: '3-5万' },
  { label: '5-10万', value: '5-10万' },
  { label: '10-20万', value: '10-20万' },
  { label: '20-30万', value: '20-30万' },
  { label: '30-50万', value: '30-50万' },
  { label: '50万以上', value: '50万以上' }
]

const educationOptions = [
  { label: '不限', value: '' },
  { label: '高中及以下', value: '高中及以下' },
  { label: '中专/职高', value: '中专/职高' },
  { label: '大专', value: '大专' },
  { label: '本科', value: '本科' },
  { label: '硕士', value: '硕士' },
  { label: '博士及以上', value: '博士及以上' }
]

const genderLabel = computed(() => {
  if (filters.gender) return filters.gender
  return '性别'
})

const housingLabel = computed(() => {
  if (filters.housing) return `${filters.housing}房`
  return '住房'
})

const ageLabel = computed(() => {
  if (filters.ageRange) {
    const item = ageColumns.find((c) => c.value === filters.ageRange)
    return item ? item.text : '年龄'
  }
  return '年龄'
})

const hasAdvancedFilter = computed(() => {
  return (
    filters.height !== '' ||
    filters.weight !== '' ||
    filters.income !== '' ||
    filters.education !== '' ||
    filters.isPublicSector !== '' ||
    filters.isVerified !== ''
  )
})

const onToggleExpand = () => {
  expanded.value = !expanded.value
  if (expanded.value) {
    activeDropdown.value = null // 关闭打开的普通下拉菜单
    tempFilter.height = filters.height
    tempFilter.weight = filters.weight
    tempFilter.income = filters.income
    tempFilter.education = filters.education
    tempFilter.isPublicSector = filters.isPublicSector
    tempFilter.isVerified = filters.isVerified
  }
}

// 切换下拉菜单
const toggleDropdown = (name) => {
  if (activeDropdown.value === name) {
    activeDropdown.value = null
  } else {
    activeDropdown.value = name
    expanded.value = false // 展开普通下拉时收起高级筛选
  }
}

const closeDropdown = () => {
  activeDropdown.value = null
}

// 选择某一项
const selectOption = (key, val) => {
  filters[key] = val
  activeDropdown.value = null
  triggerChange()
}

const onSelectTemp = (key, val) => {
  tempFilter[key] = val
}

const handleReset = () => {
  tempFilter.height = ''
  tempFilter.weight = ''
  tempFilter.income = ''
  tempFilter.education = ''
  tempFilter.isPublicSector = ''
  tempFilter.isVerified = ''
  filters.height = ''
  filters.weight = ''
  filters.income = ''
  filters.education = ''
  filters.isPublicSector = ''
  filters.isVerified = ''
  triggerChange()
}

const handleApply = () => {
  filters.height = tempFilter.height
  filters.weight = tempFilter.weight
  filters.income = tempFilter.income
  filters.education = tempFilter.education
  filters.isPublicSector = tempFilter.isPublicSector
  filters.isVerified = tempFilter.isVerified
  expanded.value = false
  triggerChange()
}

const triggerChange = () => {
  emit('filter-change', { ...filters })
}

// 计算当前生效的高级筛选条件标签（仅保留高级筛选项）
const activeAdvancedTags = computed(() => {
  const tags = []

  if (filters.height) {
    const item = heightOptions.find((c) => c.value === filters.height)
    tags.push({
      key: 'height',
      label: item ? `身高: ${item.label}cm` : `身高: ${filters.height}cm`
    })
  }
  if (filters.weight) {
    const item = weightOptions.find((c) => c.value === filters.weight)
    tags.push({
      key: 'weight',
      label: item ? `体重: ${item.label}kg` : `体重: ${filters.weight}kg`
    })
  }
  if (filters.income) {
    const item = incomeOptions.find((c) => c.value === filters.income)
    tags.push({
      key: 'income',
      label: item ? `年薪: ${item.label}` : `年薪: ${filters.income}`
    })
  }
  if (filters.education) {
    tags.push({
      key: 'education',
      label: `学历: ${filters.education}`
    })
  }
  if (filters.isPublicSector !== '') {
    tags.push({
      key: 'isPublicSector',
      label: filters.isPublicSector === '1' ? '体制内' : '非体制内'
    })
  }
  if (filters.isVerified !== '') {
    tags.push({
      key: 'isVerified',
      label: '已实名认证'
    })
  }

  return tags
})

// 移除单个高级筛选条件
const removeFilter = (key) => {
  filters[key] = ''
  if (key in tempFilter) {
    tempFilter[key] = ''
  }
  triggerChange()
}

// 一键清空高级筛选条件
const handleClearAdvanced = () => {
  filters.height = ''
  filters.weight = ''
  filters.income = ''
  filters.education = ''
  filters.isPublicSector = ''
  filters.isVerified = ''

  tempFilter.height = ''
  tempFilter.weight = ''
  tempFilter.income = ''
  tempFilter.education = ''
  tempFilter.isPublicSector = ''
  tempFilter.isVerified = ''

  triggerChange()
}
</script>

<style scoped>
.filter-bar {
  background: #ffffff;
  border-radius: 10px;
  margin-bottom: 0;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
  border: 1px solid rgba(0, 0, 0, 0.04);
  position: relative;
}

/* 基础筛选主栏 */
.filter-main-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 9px 10px;
}

/* 下拉菜单分组 */
.dropdown-group {
  display: flex;
  align-items: center;
  gap: 8px;
  flex: 1;
}

.inline-filter-col {
  position: relative;
}

.dropdown-trigger {
  display: flex;
  align-items: center;
  background: #f8fafc;
  padding: 5px 10px;
  border-radius: 14px;
  border: 1px solid #e2e8f0;
  transition: all 0.2s ease;
  cursor: pointer;
  user-select: none;
}

.dropdown-trigger.active {
  background: #fef2f2;
  border-color: #fca5a5;
}

.dropdown-title {
  font-size: 12px;
  color: #475569;
  font-weight: 500;
}

.dropdown-trigger.active .dropdown-title {
  color: #e74c3c;
  font-weight: 600;
}

.dropdown-arrow {
  font-size: 11px;
  color: #94a3b8;
  margin-left: 4px;
  transition: transform 0.2s ease, color 0.2s ease;
  display: inline-block;
  line-height: 1;
}

.dropdown-arrow.open {
  transform: rotate(180deg);
  color: #e74c3c;
}

.dropdown-trigger.active .dropdown-arrow {
  color: #e74c3c;
}

.dropdown-trigger.open {
  border-color: #e74c3c;
  background: #ffffff;
  box-shadow: 0 0 0 2.5px rgba(231, 76, 60, 0.12);
}

.dropdown-trigger.open .dropdown-title {
  color: #e74c3c;
  font-weight: 600;
}

/* 就地下拉菜单浮层（与相亲角暖红主题统一） */
.inline-dropdown-menu {
  position: absolute;
  top: calc(100% + 5px);
  left: 0;
  min-width: 104px;
  background: #ffffff;
  border-radius: 8px;
  border: 1px solid #fed7aa;
  box-shadow: 0 8px 22px rgba(231, 76, 60, 0.12);
  z-index: 70;
  max-height: 220px;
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
  white-space: nowrap;
  transition: all 0.15s ease;
}

.inline-dropdown-item:active {
  background-color: #fef2f2;
}

.inline-dropdown-item.selected {
  color: #e74c3c;
  background-color: #fef2f2;
  font-weight: 600;
}

.item-check {
  font-size: 12px;
  color: #e74c3c;
  font-weight: bold;
  margin-left: 8px;
}

.inline-dropdown-backdrop {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: transparent;
  z-index: 65;
}

/* 右侧高级筛选入口 */
.advanced-btn {
  display: flex;
  align-items: center;
  padding: 5px 8px;
  position: relative;
  cursor: pointer;
}

.advanced-text {
  font-size: 12px;
  color: #64748b;
  font-weight: 500;
}

.advanced-arrow {
  font-size: 11px;
  color: #94a3b8;
  margin-left: 4px;
  transition: transform 0.2s ease, color 0.2s ease;
  display: inline-block;
  line-height: 1;
}

.advanced-arrow.open {
  transform: rotate(180deg);
  color: #e74c3c;
}

.advanced-btn.open .advanced-text {
  color: #e74c3c;
  font-weight: 600;
}

.active-dot {
  position: absolute;
  top: 4px;
  right: 3px;
  width: 5px;
  height: 5px;
  background: #e74c3c;
  border-radius: 50%;
}

/* 已选筛选条件标签栏 */
.active-filters-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 6px 10px 8px;
  background: #fbfcfe;
  border-top: 1px dashed #e2e8f0;
  gap: 8px;
}

.active-tags-scroll {
  display: flex;
  align-items: center;
  gap: 6px;
  overflow-x: auto;
  flex: 1;
  white-space: nowrap;
  scrollbar-width: none; /* Firefox */
}

.active-tags-scroll::-webkit-scrollbar {
  display: none; /* Chrome/Safari */
}

.active-bar-label {
  font-size: 11px;
  color: #94a3b8;
  font-weight: 500;
  flex-shrink: 0;
}

.active-tag {
  display: inline-flex;
  align-items: center;
  background: #fff1f0;
  color: #e74c3c;
  border: 1px solid #ffccc7;
  padding: 2px 7px;
  border-radius: 12px;
  font-size: 11px;
  cursor: pointer;
  flex-shrink: 0;
  transition: all 0.2s ease;
}

.active-tag:active {
  background: #ffe8e6;
}

.active-tag-text {
  line-height: 1.2;
}

.active-tag-close {
  margin-left: 4px;
  font-size: 9px;
  color: #f5222d;
  opacity: 0.8;
}

.clear-all-btn {
  font-size: 11px;
  color: #8c8c8c;
  cursor: pointer;
  flex-shrink: 0;
  padding: 2px 4px;
  transition: color 0.15s ease;
}

.clear-all-btn:hover,
.clear-all-btn:active {
  color: #e74c3c;
}

/* 高级进阶筛选面板 */
.advanced-panel {
  padding: 10px 12px;
  border-top: 1px solid #f1f5f9;
  background: #fafafa;
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.panel-title-left {
  display: flex;
  align-items: center;
  gap: 5px;
}

.vip-tag {
  font-size: 10px;
  background: linear-gradient(135deg, #fff7e6, #ffe8b3);
  color: #d48806;
  border: 1px solid #ffd591;
  padding: 1px 6px;
  border-radius: 6px;
  font-weight: 600;
}

/* 行项与选项流 */
.filter-row {
  margin-bottom: 10px;
}

.row-label {
  font-size: 11.5px;
  color: #64748b;
  margin-bottom: 6px;
  display: block;
}

.option-flow {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.opt-chip {
  font-size: 11.5px;
  color: #475569;
  background: #ffffff;
  padding: 4px 10px;
  border-radius: 12px;
  border: 1px solid #e2e8f0;
  transition: all 0.15s ease;
  cursor: pointer;
}

.opt-chip.selected {
  background: #e74c3c;
  color: #ffffff;
  border-color: #e74c3c;
  font-weight: 500;
}

/* 底部操作条 */
.panel-bottom-actions {
  display: flex;
  gap: 8px;
  padding-top: 10px;
  margin-top: 5px;
  border-top: 1px solid #e2e8f0;
}

.btn-panel-reset {
  flex: 1;
  text-align: center;
  font-size: 13px;
  color: #64748b;
  padding: 7px 0;
  background: #ffffff;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  cursor: pointer;
}

.btn-panel-confirm {
  flex: 1;
  text-align: center;
  font-size: 13px;
  color: #ffffff;
  background: linear-gradient(135deg, #ff5e62, #ff9966);
  padding: 7px 0;
  border-radius: 6px;
  font-weight: 600;
  cursor: pointer;
}
</style>
