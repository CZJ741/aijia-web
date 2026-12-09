<template>
  <van-popup
    v-model:show="visible"
    position="right"
    :style="{ width: '80%', height: '100%' }"
    @close="handleClose"
  >
    <div class="filter-drawer">
      <div class="drawer-header">
        <span class="drawer-title">多维精准筛选</span>
        <span class="reset-btn" @click="handleReset">重置</span>
      </div>

      <div class="drawer-content">
        <!-- 性别筛选 -->
        <div class="filter-group">
          <div class="group-title">性别</div>
          <div class="option-grid">
            <div
              class="option-item"
              :class="{ active: filters.gender === '' }"
              @click="filters.gender = ''"
            >
              不限
            </div>
            <div
              class="option-item"
              :class="{ active: filters.gender === '女' }"
              @click="filters.gender = '女'"
            >
              女嘉宾
            </div>
            <div
              class="option-item"
              :class="{ active: filters.gender === '男' }"
              @click="filters.gender = '男'"
            >
              男嘉宾
            </div>
          </div>
        </div>

        <!-- 体制内筛选 -->
        <div class="filter-group">
          <div class="group-title">工作类型</div>
          <div class="option-grid">
            <div
              class="option-item"
              :class="{ active: filters.is_system_staff === '' }"
              @click="filters.is_system_staff = ''"
            >
              不限
            </div>
            <div
              class="option-item"
              :class="{ active: filters.is_system_staff === '1' }"
              @click="filters.is_system_staff = '1'"
            >
              体制内 (公务员/事业编)
            </div>
          </div>
        </div>

        <!-- 年龄范围 -->
        <div class="filter-group">
          <div class="group-title">
            年龄区间:
            <span class="range-text">{{ filters.minAge }} - {{ filters.maxAge }} 岁</span>
          </div>
          <div class="slider-wrapper">
            <van-slider
              v-model="ageRange"
              range
              :min="18"
              :max="65"
              active-color="#ff4d6d"
              @change="onAgeChange"
            />
          </div>
        </div>

        <!-- 身高范围 -->
        <div class="filter-group">
          <div class="group-title">
            身高区间:
            <span class="range-text">{{ filters.minHeight }} - {{ filters.maxHeight }} cm</span>
          </div>
          <div class="slider-wrapper">
            <van-slider
              v-model="heightRange"
              range
              :min="145"
              :max="200"
              active-color="#ff4d6d"
              @change="onHeightChange"
            />
          </div>
        </div>

        <!-- 月收入区间 -->
        <div class="filter-group">
          <div class="group-title">月收入</div>
          <div class="option-grid">
            <div
              v-for="item in incomeOptions"
              :key="item"
              class="option-item"
              :class="{ active: filters.income_level === item }"
              @click="filters.income_level = item"
            >
              {{ item || '不限' }}
            </div>
          </div>
        </div>

        <!-- 实名认证筛选 -->
        <div class="filter-group">
          <div class="group-title">实名认证</div>
          <div class="option-grid">
            <div
              class="option-item"
              :class="{ active: filters.isVerified === '' }"
              @click="filters.isVerified = ''"
            >
              不限
            </div>
            <div
              class="option-item"
              :class="{ active: filters.isVerified === 'true' }"
              @click="filters.isVerified = 'true'"
            >
              <van-icon name="shield-o" /> 已实名认证
            </div>
          </div>
        </div>
      </div>

      <!-- 底部确定按钮 -->
      <div class="drawer-footer">
        <van-button round block type="primary" class="confirm-btn" @click="handleConfirm">
          确定筛选
        </van-button>
      </div>
    </div>
  </van-popup>
</template>

<script setup>
import { ref, reactive, watch } from 'vue'

const props = defineProps({
  show: {
    type: Boolean,
    default: false
  },
  initialFilters: {
    type: Object,
    default: () => ({})
  }
})

const emit = defineEmits(['update:show', 'confirm'])

const visible = ref(props.show)

watch(
  () => props.show,
  (val) => {
    visible.value = val
  }
)

const incomeOptions = ['', '5000以下', '5000-10000', '10000-20000', '20000以上']

const ageRange = ref([20, 45])
const heightRange = ref([155, 185])

const filters = reactive({
  gender: '',
  is_system_staff: '',
  minAge: 20,
  maxAge: 45,
  minHeight: 155,
  maxHeight: 185,
  income_level: '',
  isVerified: ''
})

const onAgeChange = (val) => {
  filters.minAge = val[0]
  filters.maxAge = val[1]
}

const onHeightChange = (val) => {
  filters.minHeight = val[0]
  filters.maxHeight = val[1]
}

const handleReset = () => {
  filters.gender = ''
  filters.is_system_staff = ''
  filters.income_level = ''
  filters.isVerified = ''
  ageRange.value = [20, 45]
  heightRange.value = [155, 185]
  filters.minAge = 20
  filters.maxAge = 45
  filters.minHeight = 155
  filters.maxHeight = 185
}

const handleClose = () => {
  emit('update:show', false)
}

const handleConfirm = () => {
  emit('confirm', { ...filters })
  emit('update:show', false)
}
</script>

<style scoped>
.filter-drawer {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: #ffffff;
}

.drawer-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px;
  border-bottom: 1px solid var(--border-color);
}

.drawer-title {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-main);
}

.reset-btn {
  font-size: 13px;
  color: var(--text-secondary);
  cursor: pointer;
}

.drawer-content {
  flex: 1;
  padding: 16px;
  overflow-y: auto;
}

.filter-group {
  margin-bottom: 24px;
}

.group-title {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-regular);
  margin-bottom: 10px;
}

.range-text {
  color: var(--primary-color);
  font-weight: 700;
  margin-left: 6px;
}

.option-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
}

.option-item {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 3px;
  background: #f7f4f0;
  border: 1px solid transparent;
  padding: 9px 10px;
  border-radius: 6px;
  text-align: center;
  font-size: 13px;
  color: var(--text-regular);
  cursor: pointer;
  transition: all 0.2s;
}

.option-item.active {
  background: #fff0f3;
  border-color: #ffd1d9;
  color: var(--primary-color);
  font-weight: 600;
}

.slider-wrapper {
  padding: 10px 10px 4px;
}

.drawer-footer {
  padding: 12px 16px calc(12px + env(safe-area-inset-bottom));
  border-top: 1px solid var(--border-color);
}

.confirm-btn {
  background: var(--primary-gradient);
  border: none;
  font-weight: 600;
}
</style>
