<template>
  <div class="pending-notice-container">
    <!-- 筛选卡片 -->
    <el-card shadow="never" class="filter-card">
      <el-form :inline="true" :model="query" class="filter-form">
        <el-form-item label="审核状态">
          <el-select
            v-model="query.status"
            placeholder="全部状态"
            clearable
            style="width: 140px"
            @change="handleSearch"
          >
            <el-option label="待预审" value="pending" />
            <el-option label="已入库" value="approved" />
            <el-option label="已拒绝" value="rejected" />
            <el-option label="全部" value="all" />
          </el-select>
        </el-form-item>

        <el-form-item label="接入渠道">
          <el-input
            v-model="query.channel"
            placeholder="例如 aibao"
            clearable
            style="width: 140px"
            @keyup.enter="handleSearch"
          />
        </el-form-item>

        <el-form-item label="关键词">
          <el-input
            v-model="query.keyword"
            placeholder="姓名 / 手机 / 职业 / 备注"
            clearable
            style="width: 200px"
            @keyup.enter="handleSearch"
          />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="handleSearch">
            <el-icon><Search /></el-icon> 查询
          </el-button>
          <el-button @click="resetQuery">
            <el-icon><Refresh /></el-icon> 重置
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 列表数据卡片 -->
    <el-card shadow="never" class="table-card">
      <div class="table-header">
        <div class="left-actions">
          <el-button
            type="success"
            :disabled="!selectedRows.length"
            @click="handleBatchApprove"
          >
            <el-icon><Check /></el-icon> 批量审核入库 ({{ selectedRows.length }})
          </el-button>
          <el-button
            type="danger"
            plain
            :disabled="!selectedRows.length"
            @click="handleBatchReject"
          >
            <el-icon><Close /></el-icon> 批量拒绝 ({{ selectedRows.length }})
          </el-button>
        </div>
        <div class="right-info">
          <span class="total-text">共 {{ total }} 条外部同步记录</span>
        </div>
      </div>

      <el-table
        :data="list"
        v-loading="loading"
        border
        stripe
        style="width: 100%"
        @selection-change="handleSelectionChange"
      >
        <el-table-column
          type="selection"
          width="48"
          align="center"
          :selectable="(row) => row.status === 'pending'"
        />
        <el-table-column prop="id" label="ID" width="70" align="center" />

        <el-table-column label="渠道" width="100" align="center">
          <template #default="{ row }">
            <el-tag effect="plain">{{ row.channel || '外部' }}</el-tag>
          </template>
        </el-table-column>

        <el-table-column label="基本信息" min-width="150">
          <template #default="{ row }">
            <div style="font-weight: bold; font-size: 14px;">
              {{ row.name || '未填姓名' }}
              <el-tag size="small" :type="row.gender === '女' ? 'danger' : 'primary'" style="margin-left: 6px;">
                {{ row.gender || '未知' }}
              </el-tag>
            </div>
            <div style="font-size: 12px; color: #606266; margin-top: 4px;">
              {{ row.age ? row.age + '岁' : '年龄未知' }} · {{ row.height ? row.height + 'cm' : '身高未填' }}
            </div>
          </template>
        </el-table-column>

        <el-table-column label="联系方式" width="150">
          <template #default="{ row }">
            <div>📞 {{ row.phone || '无手机号' }}</div>
            <div v-if="row.socialAccount" style="font-size: 12px; color: #67C23A; margin-top: 2px;">
              💬 {{ row.socialAccount }}
            </div>
          </template>
        </el-table-column>

        <el-table-column label="工作背景" min-width="140">
          <template #default="{ row }">
            <div>{{ row.occupation || '职业未填' }}</div>
            <div style="font-size: 12px; color: #909399; margin-top: 2px;">
              <span v-if="row.isPublicSector" style="color: #E6A23C; font-weight: bold;">[体制内] </span>
              <span>{{ row.income != null ? `${row.income}万` : '收入保密' }}</span>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="城市/身份" width="140" align="center">
          <template #default="{ row }">
            <div>工作: {{ row.workCity || '-' }}</div>
            <div style="font-size: 12px; color: #909399;">房产: {{ row.housingLocation || '-' }}</div>
            <div style="font-size: 12px; color: #909399;">身份: {{ row.publisherRole || '本人' }}</div>
          </template>
        </el-table-column>

        <el-table-column label="择偶要求/备注" min-width="160" show-overflow-tooltip>
          <template #default="{ row }">
            <span>{{ row.remark || '无' }}</span>
          </template>
        </el-table-column>

        <el-table-column label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.status === 'pending'" type="warning">待预审</el-tag>
            <el-tag v-else-if="row.status === 'approved'" type="success">已入库</el-tag>
            <el-tag v-else-if="row.status === 'rejected'" type="info">已拒绝</el-tag>
          </template>
        </el-table-column>

        <el-table-column prop="createdAt" label="同步时间" width="160" align="center">
          <template #default="{ row }">
            {{ formatTime(row.createdAt) }}
          </template>
        </el-table-column>

        <el-table-column label="操作" width="160" fixed="right" align="center">
          <template #default="{ row }">
            <template v-if="row.status === 'pending'">
              <el-button link type="primary" size="small" @click="openEditDialog(row)">
                核对入库
              </el-button>
              <el-button link type="danger" size="small" @click="handleSingleReject(row)">
                拒绝
              </el-button>
            </template>
            <template v-else-if="row.status === 'approved'">
              <span style="font-size: 12px; color: #67C23A;">已生成启事 #{{ row.noticeId }}</span>
            </template>
            <template v-else>
              <span style="font-size: 12px; color: #909399;">{{ row.rejectReason || '已拒绝' }}</span>
            </template>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页组件 -->
      <div class="pagination-box">
        <el-pagination
          v-model:current-page="query.page"
          v-model:page-size="query.pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="fetchData"
          @current-change="fetchData"
        />
      </div>
    </el-card>

    <!-- 核对与微调入库弹窗 -->
    <el-dialog
      v-model="editDialogVisible"
      title="核对并确认入库"
      width="640px"
      destroy-on-close
    >
      <el-form :model="editForm" label-width="95px" class="dialog-form">
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="姓名">
              <el-input v-model="editForm.name" placeholder="姓名" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="性别">
              <el-select v-model="editForm.gender" style="width: 100%">
                <el-option label="男" value="男" />
                <el-option label="女" value="女" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="手机号">
              <el-input v-model="editForm.phone" placeholder="手机号" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="年龄">
              <el-input-number v-model="editForm.age" :min="18" :max="99" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="职业">
              <el-input v-model="editForm.occupation" placeholder="职业" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="年收入(万元)">
              <el-input-number v-model="editForm.income" :min="0" :max="100000" :step="0.1" :precision="1" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="身高(cm)">
              <el-input-number v-model="editForm.height" :min="0" :max="230" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="体制内">
              <el-switch v-model="editForm.isPublicSector" active-text="是" inactive-text="否" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="16">
          <el-col :span="8">
            <el-form-item label="工作城市">
              <el-input v-model="editForm.workCity" placeholder="如 武汉" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="房产城市">
              <el-input v-model="editForm.housingLocation" placeholder="如 黄冈" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="发布身份">
              <el-select v-model="editForm.publisherRole" style="width: 100%">
                <el-option label="本人" value="本人" />
                <el-option label="父母" value="父母" />
                <el-option label="亲戚" value="亲戚" />
                <el-option label="朋友" value="朋友" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="微信号/联系">
          <el-input v-model="editForm.socialAccount" placeholder="微信账号" />
        </el-form-item>

        <el-form-item label="择偶/备注">
          <el-input
            v-model="editForm.remark"
            type="textarea"
            :rows="3"
            placeholder="择偶要求、个人特长等"
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <span class="dialog-footer">
          <el-button @click="editDialogVisible = false">取消</el-button>
          <el-button type="success" :loading="submitting" @click="submitSingleApprove">
            确认并入库
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Search,
  Refresh,
  Check,
  Close
} from '@element-plus/icons-vue'
import {
  getPendingNotices,
  batchApprovePending,
  singleApprovePending,
  batchRejectPending
} from '../../api'

const loading = ref(false)
const submitting = ref(false)
const list = ref([])
const total = ref(0)
const selectedRows = ref([])

const query = reactive({
  page: 1,
  pageSize: 10,
  status: 'pending',
  channel: '',
  keyword: ''
})

const editDialogVisible = ref(false)
const currentPendingId = ref(null)
const editForm = reactive({
  name: '',
  gender: '男',
  phone: '',
  age: 26,
  occupation: '',
  income: null,
  height: 170,
  isPublicSector: false,
  workCity: '',
  housingLocation: '',
  publisherRole: '本人',
  socialAccount: '',
  remark: ''
})

const fetchData = async () => {
  loading.value = true
  try {
    const res = await getPendingNotices(query)
    if (res.code === 0) {
      list.value = res.data.list
      total.value = res.data.total
    } else {
      ElMessage.error(res.msg || '获取数据失败')
    }
  } catch (err) {
    ElMessage.error('网络请求失败')
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  query.page = 1
  fetchData()
}

const resetQuery = () => {
  query.status = 'pending'
  query.channel = ''
  query.keyword = ''
  query.page = 1
  fetchData()
}

const handleSelectionChange = (rows) => {
  selectedRows.value = rows
}

const handleBatchApprove = () => {
  if (!selectedRows.value.length) return
  const ids = selectedRows.value.map(r => r.id)
  ElMessageBox.confirm(
    `确定将选中的 ${ids.length} 条启事批量审核入库吗？入库后将在小程序正式展示。`,
    '批量审核入库',
    {
      confirmButtonText: '确定入库',
      cancelButtonText: '取消',
      type: 'success'
    }
  ).then(async () => {
    try {
      const res = await batchApprovePending(ids)
      if (res.code === 0) {
        ElMessage.success(res.msg || '批量入库成功')
        selectedRows.value = []
        fetchData()
      } else {
        ElMessage.error(res.msg || '操作失败')
      }
    } catch (err) {
      ElMessage.error('网络请求错误')
    }
  }).catch(() => {})
}

const handleBatchReject = () => {
  if (!selectedRows.value.length) return
  const ids = selectedRows.value.map(r => r.id)
  ElMessageBox.prompt('请输入拒绝原因（可选）', '批量拒绝', {
    confirmButtonText: '确认拒绝',
    cancelButtonText: '取消',
    inputPlaceholder: '管理员审核未通过'
  }).then(async ({ value }) => {
    try {
      const res = await batchRejectPending(ids, value)
      if (res.code === 0) {
        ElMessage.success('已批量标记为拒绝')
        selectedRows.value = []
        fetchData()
      } else {
        ElMessage.error(res.msg || '操作失败')
      }
    } catch (err) {
      ElMessage.error('网络请求错误')
    }
  }).catch(() => {})
}

const openEditDialog = (row) => {
  currentPendingId.value = row.id
  editForm.name = row.name || ''
  editForm.gender = row.gender || '男'
  editForm.phone = row.phone || ''
  editForm.age = row.age || 26
  editForm.occupation = row.occupation || ''
  editForm.income = row.income ?? null
  editForm.height = row.height || 170
  editForm.isPublicSector = !!row.isPublicSector
  editForm.workCity = row.workCity || ''
  editForm.housingLocation = row.housingLocation || ''
  editForm.publisherRole = row.publisherRole || '本人'
  editForm.socialAccount = row.socialAccount || ''
  editForm.remark = row.remark || ''
  editDialogVisible.value = true
}

const submitSingleApprove = async () => {
  if (!currentPendingId.value) return
  submitting.value = true
  try {
    const res = await singleApprovePending(currentPendingId.value, editForm)
    if (res.code === 0) {
      ElMessage.success('核对并成功入库！')
      editDialogVisible.value = false
      fetchData()
    } else {
      ElMessage.error(res.msg || '入库失败')
    }
  } catch (err) {
    ElMessage.error('网络请求失败')
  } finally {
    submitting.value = false
  }
}

const handleSingleReject = (row) => {
  ElMessageBox.prompt('请输入拒绝原因（可选）', '拒绝同步记录', {
    confirmButtonText: '确认拒绝',
    cancelButtonText: '取消',
    inputPlaceholder: '管理员审核未通过'
  }).then(async ({ value }) => {
    try {
      const res = await batchRejectPending([row.id], value)
      if (res.code === 0) {
        ElMessage.success('已标记为拒绝')
        fetchData()
      } else {
        ElMessage.error(res.msg || '操作失败')
      }
    } catch (err) {
      ElMessage.error('网络请求错误')
    }
  }).catch(() => {})
}

const formatTime = (timeStr) => {
  if (!timeStr) return '-'
  try {
    const d = new Date(timeStr)
    if (isNaN(d.getTime())) return timeStr
    const pad = (n) => String(n).padStart(2, '0')
    return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
  } catch {
    return timeStr
  }
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.pending-notice-container {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.filter-card {
  border-radius: 8px;
}

.filter-form {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
}

.table-card {
  border-radius: 8px;
}

.table-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.left-actions {
  display: flex;
  gap: 12px;
}

.total-text {
  font-size: 13px;
  color: #909399;
}

.pagination-box {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>
