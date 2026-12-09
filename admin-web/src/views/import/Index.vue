<template>
  <div class="import-container">
    <el-card shadow="never" class="box-card">
      <template #header>
        <div class="card-header">
          <span class="card-title">长文本录入</span>
        </div>
      </template>

      <el-input
        v-model="importText"
        type="textarea"
        :rows="6"
        placeholder="粘贴相亲长文本或标准字段内容..."
      />

      <div class="btn-group">
        <el-button type="primary" :loading="extracting" @click="handleExtractPreview">
          <el-icon><MagicStick /></el-icon> 解析
        </el-button>
        <el-button @click="sampleDialogVisible = true">
          <el-icon><DocumentCopy /></el-icon> 示例文本
        </el-button>
        <el-button @click="clearAll">
          <el-icon><Delete /></el-icon> 清空
        </el-button>
      </div>
    </el-card>

    <!-- 示例测试文本选择弹窗 -->
    <el-dialog
      v-model="sampleDialogVisible"
      title="示例测试文本"
      width="720px"
      destroy-on-close
    >
      <div class="sample-list">
        <div v-for="(sample, idx) in sampleList" :key="idx" class="sample-item">
          <div class="sample-item-header">
            <div class="sample-title-area">
              <span class="sample-title">{{ sample.title }}</span>
            </div>
            <div class="sample-actions">
              <el-button size="small" @click="copyText(sample.content)">
                <el-icon><CopyDocument /></el-icon> 复制
              </el-button>
              <el-button size="small" type="primary" plain @click="applySample(sample.content)">
                填入
              </el-button>
            </div>
          </div>
          <div class="sample-content">{{ sample.content }}</div>
        </div>
      </div>
      <template #footer>
        <el-button @click="sampleDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>

    <!-- 提取预览与确认入库卡片 -->
    <el-card v-if="previewForm" shadow="never" class="preview-card">
      <template #header>
        <div class="card-header">
          <div class="header-left">
            <span class="card-title">解析结果核对</span>
            <el-tag v-if="isExisting" type="danger" style="margin-left: 10px;">
              手机号已存在：{{ existingNotice?.name }} (ID: {{ existingNotice?.id }})
            </el-tag>
          </div>
          <div>
            <el-button
              type="success"
              size="default"
              :disabled="isExisting"
              :loading="importing"
              @click="handleConfirmImport"
            >
              <el-icon><Check /></el-icon> 确认入库
            </el-button>
          </div>
        </div>
      </template>

      <el-form :model="previewForm" label-width="100px" class="preview-form">
        <el-row :gutter="20">
          <el-col :xs="24" :sm="12" :md="8">
            <el-form-item label="姓名" required>
              <el-input v-model="previewForm.name" placeholder="提取姓名" />
            </el-form-item>
          </el-col>

          <el-col :xs="24" :sm="12" :md="8">
            <el-form-item label="性别" required>
              <el-radio-group v-model="previewForm.gender">
                <el-radio value="男">男</el-radio>
                <el-radio value="女">女</el-radio>
              </el-radio-group>
            </el-form-item>
          </el-col>

          <el-col :xs="24" :sm="12" :md="8">
            <el-form-item label="手机号码">
              <el-input v-model="previewForm.phone" placeholder="提取手机号" />
            </el-form-item>
          </el-col>

          <el-col :xs="24" :sm="12" :md="8">
            <el-form-item label="年龄">
              <el-input-number v-model="previewForm.age" :min="0" :max="100" style="width: 100%" />
            </el-form-item>
          </el-col>

          <el-col :xs="24" :sm="12" :md="8">
            <el-form-item label="身高(cm)">
              <el-input-number v-model="previewForm.height" :min="0" :max="230" style="width: 100%" />
            </el-form-item>
          </el-col>

          <el-col :xs="24" :sm="12" :md="8">
            <el-form-item label="体重(斤)">
              <el-input-number v-model="previewForm.weight" :min="0" :max="300" style="width: 100%" />
            </el-form-item>
          </el-col>

          <el-col :xs="24" :sm="12" :md="8">
            <el-form-item label="发布人身份">
              <el-select v-model="previewForm.publisherRole" placeholder="发布身份" style="width: 100%">
                <el-option label="本人" value="本人" />
                <el-option label="父母" value="父母" />
                <el-option label="亲戚" value="亲戚" />
                <el-option label="朋友" value="朋友" />
              </el-select>
            </el-form-item>
          </el-col>

          <el-col :xs="24" :sm="12" :md="8">
            <el-form-item label="是否体制内">
              <el-switch
                v-model="previewForm.isPublicSector"
                active-text="体制内/编制"
                inactive-text="体制外"
              />
            </el-form-item>
          </el-col>

          <el-col :xs="24" :sm="12" :md="8">
            <el-form-item label="微信号/社交">
              <el-input v-model="previewForm.socialAccount" placeholder="微信号或社交号" />
            </el-form-item>
          </el-col>

          <el-col :xs="24" :sm="12" :md="12">
            <el-form-item label="职业工作">
              <el-input v-model="previewForm.occupation" placeholder="工作职业" />
            </el-form-item>
          </el-col>

          <el-col :xs="24" :sm="12" :md="12">
            <el-form-item label="年收入(万元)">
              <el-input-number v-model="previewForm.income" :min="0" :max="100000" :step="0.1" :precision="1" style="width: 100%" />
            </el-form-item>
          </el-col>

          <el-col :xs="24" :sm="24" :md="12">
            <el-form-item label="工作城市">
              <el-input v-model="previewForm.workCity" placeholder="如 武汉" />
            </el-form-item>
          </el-col>

          <el-col :xs="24" :sm="24" :md="12">
            <el-form-item label="房产城市">
              <el-input v-model="previewForm.housingLocation" placeholder="如 黄冈" />
            </el-form-item>
          </el-col>

          <el-col :xs="24" :sm="24" :md="12">
            <el-form-item label="昵称/称呼">
              <el-input v-model="previewForm.nickname" placeholder="昵称或称呼" />
            </el-form-item>
          </el-col>

          <el-col :xs="24" :sm="24" :md="24">
            <el-form-item label="择偶/补充说明">
              <el-input
                v-model="previewForm.remark"
                type="textarea"
                :rows="3"
                placeholder="择偶标准及补充说明"
              />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
    </el-card>

    <!-- 最近一次入库成功展示 -->
    <el-card v-if="lastSavedNotice" shadow="never" class="success-card">
      <el-result
        icon="success"
        title="入库成功！"
        :sub-title="`启事 ID: ${lastSavedNotice.noticeId}，发布对象: ${lastSavedNotice.extracted?.name}`"
      >
        <template #extra>
          <el-button type="primary" @click="$router.push('/notice')">前往相亲启事列表查看</el-button>
          <el-button @click="lastSavedNotice = null">继续录入下一条</el-button>
        </template>
      </el-result>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { CopyDocument } from '@element-plus/icons-vue'
import { extractPreview, extractAndImport } from '../../api'

const router = useRouter()

const importText = ref('')
const extracting = ref(false)
const importing = ref(false)

const previewForm = ref(null)
const isExisting = ref(false)
const existingNotice = ref(null)
const lastSavedNotice = ref(null)
const sampleDialogVisible = ref(false)

const sampleList = [
  {
    title: '父母帮寻女方（体制内教师）',
    content: '【父母帮寻】姑娘97年生的，28岁，名字叫周雅欣，净身高1米65，体重102斤。现在黄冈市实验小学任在编教师，工作稳定。家里在保利江锦小区全款商品房一套。微信号即手机号：13871928374，微信同号。择偶要求：希望男方在体制内或国企工作，32岁以内，身高175cm以上，有房有担当。'
  },
  {
    title: '男生自荐（公务员）',
    content: '男生94年出生，实际年龄31岁，名叫陈子昂，身高1米78，体重140斤。目前在黄冈市区直机关做公务员，年收入12万左右。在碧桂园城央半岛有房一套，代步车一辆。加V：cza_1994，联系电话：15972839102。期望：想找一位黄州本地或工作在黄冈的姑娘，性格温柔善良，工作稳定，年龄相仿。'
  },
  {
    title: '亲友代发（创业自营）',
    content: '帮我表弟介绍对象，小伙子98年出生，全名李俊杰，大家叫我小杰，身高180cm，体重70公斤。自主创业做自营电商公司，年薪30万+。在万达公馆有商品房，有车。联系电话：18671569023，微信号：ljj_jack88。择偶标准：期望对方大专及以上学历，善良孝顺。'
  },
  {
    title: '朋友代发（在编医护）',
    content: '帮朋友发一个：女孩子99年出生，26岁，名字叫赵思涵，净身高1米62，体重96斤。目前在市中心医院做在编护士，月薪8000左右。在东坡外滩附近有房一套。联系电联：13687132456，微信同号。择偶要求：想找黄冈本地小伙，26-30岁之间，身体健康无不良嗜好，踏实本分。'
  },
  {
    title: '标准字段格式',
    content: `姓名：刘博文
性别：男
年龄：29岁
身高：176cm
体重：135斤
职业：供电局国企工程师
收入：15万
是否体制内：是
工作城市：武汉
房产城市：黄冈市黄州区
手机号：15171345678
微信号：lbw_power97
择偶要求：希望对方性格温和，在黄州有稳定工作，彼此三观契合。`
  }
]

const copyText = async (text) => {
  try {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      await navigator.clipboard.writeText(text)
    } else {
      const textarea = document.createElement('textarea')
      textarea.value = text
      document.body.appendChild(textarea)
      textarea.select()
      document.execCommand('copy')
      document.body.removeChild(textarea)
    }
    ElMessage.success('文本已复制到剪贴板')
  } catch (err) {
    ElMessage.error('复制失败，请手动选取复制')
  }
}

const applySample = (text) => {
  importText.value = text
  sampleDialogVisible.value = false
  ElMessage.success('已填入文本框')
}

const clearAll = () => {
  importText.value = ''
  previewForm.value = null
  isExisting.value = false
  existingNotice.value = null
  lastSavedNotice.value = null
}

const handleExtractPreview = async () => {
  if (!importText.value.trim()) {
    ElMessage.warning('请先粘贴或输入相亲长文本内容')
    return
  }

  extracting.value = true
  lastSavedNotice.value = null
  try {
    const res = await extractPreview(importText.value)
    if (res.code === 0 && res.data) {
      const ext = res.data.extracted || {}
      previewForm.value = {
        name: ext.name || '',
        nickname: ext.nickname || '',
        gender: ext.gender || '男',
        age: ext.age ? Number(ext.age) : 0,
        phone: ext.phone || '',
        height: ext.height ? Number(ext.height) : 0,
        weight: ext.weight ? Number(ext.weight) : 0,
        publisherRole: ext.publisherRole || '本人',
        isPublicSector: Boolean(ext.isPublicSector),
        socialAccount: ext.socialAccount || '',
        occupation: ext.occupation || '',
        income: ext.income ?? null,
        workCity: ext.workCity || '',
        housingLocation: ext.housingLocation || '',
        remark: ext.remark || ''
      }
      isExisting.value = Boolean(res.data.isExisting)
      existingNotice.value = res.data.existingNotice || null
      ElMessage.success('解析成功，请在下方预览并确认字段')
    } else {
      ElMessage.error(res.msg || '文本解析失败')
    }
  } catch (err) {
    ElMessage.error('解析服务异常，请重试')
  } finally {
    extracting.value = false
  }
}

const handleConfirmImport = async () => {
  if (!previewForm.value) return

  if (!previewForm.value.name.trim()) {
    ElMessage.warning('请填写姓名')
    return
  }
  if (!previewForm.value.gender) {
    ElMessage.warning('请选择性别')
    return
  }

  importing.value = true
  try {
    const res = await extractAndImport({ notice: previewForm.value })
    if (res.code === 0 && res.data) {
      ElMessage.success('成功入库相亲启事！')
      lastSavedNotice.value = res.data
      previewForm.value = null
      importText.value = ''
    } else {
      ElMessage.error(res.msg || '入库失败')
    }
  } catch (err) {
    ElMessage.error(err.response?.data?.msg || '入库失败，请检查手机号或内容')
  } finally {
    importing.value = false
  }
}
</script>

<style scoped>
.import-container {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.box-card, .preview-card, .success-card {
  border-radius: 8px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.import-tip {
  font-size: 13px;
  color: #606266;
  margin-bottom: 12px;
  line-height: 1.6;
}

.btn-group {
  margin-top: 16px;
  display: flex;
  gap: 12px;
}

.preview-card {
  border: 1px solid #e4e7ed;
}

.preview-form {
  margin-top: 8px;
}

.header-left {
  display: flex;
  align-items: center;
}

.sample-list {
  display: flex;
  flex-direction: column;
  gap: 14px;
  max-height: 520px;
  overflow-y: auto;
  padding-right: 6px;
}

.sample-item {
  border: 1px solid #ebeef5;
  border-radius: 8px;
  padding: 12px 14px;
  background-color: #fafafa;
  transition: all 0.2s;
}

.sample-item:hover {
  border-color: #c6e2ff;
  background-color: #f5f9ff;
}

.sample-item-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.sample-title-area {
  display: flex;
  align-items: center;
  gap: 8px;
}

.sample-num {
  font-weight: 700;
  color: #409eff;
  font-size: 14px;
}

.sample-title {
  font-weight: 600;
  font-size: 14px;
  color: #303133;
}

.sample-actions {
  display: flex;
  gap: 8px;
}

.sample-content {
  font-size: 13px;
  color: #555;
  line-height: 1.6;
  white-space: pre-wrap;
  background-color: #ffffff;
  padding: 8px 12px;
  border-radius: 6px;
  border: 1px dashed #dcdfe6;
}
</style>
