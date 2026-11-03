<template>
  <van-action-sheet
    v-model:show="visible"
    :actions="actions"
    cancel-text="取消"
    close-on-click-action
    @select="onSelect"
    @close="handleClose"
  />

  <!-- 举报原因弹窗 -->
  <van-dialog
    v-model:show="reportDialogShow"
    title="举报不良信息"
    show-cancel-button
    @confirm="submitReport"
  >
    <div class="report-box">
      <van-radio-group v-model="reportReason">
        <van-cell-group inset>
          <van-cell title="虚假相亲信息/骗子" clickable @click="reportReason = '虚假相亲信息/骗子'">
            <template #right-icon>
              <van-radio name="虚假相亲信息/骗子" />
            </template>
          </van-cell>
          <van-cell title="微商/广告推销" clickable @click="reportReason = '微商/广告推销'">
            <template #right-icon>
              <van-radio name="微商/广告推销" />
            </template>
          </van-cell>
          <van-cell title="恶意骚扰/不文明言论" clickable @click="reportReason = '恶意骚扰/不文明言论'">
            <template #right-icon>
              <van-radio name="恶意骚扰/不文明言论" />
            </template>
          </van-cell>
          <van-cell title="照片侵犯肖像权" clickable @click="reportReason = '照片侵犯肖像权'">
            <template #right-icon>
              <van-radio name="照片侵犯肖像权" />
            </template>
          </van-cell>
        </van-cell-group>
      </van-radio-group>
      <van-field
        v-model="reportRemark"
        rows="2"
        autosize
        type="textarea"
        placeholder="补充描述违规细节（选填）"
      />
    </div>
  </van-dialog>
</template>

<script setup>
import { ref, watch } from 'vue'
import { showToast, showSuccessToast, showConfirmDialog } from 'vant'
import { useUserStore } from '@/stores/user'
import { reportNotice } from '@/api/notice'
import { blockUser } from '@/api/user'

const props = defineProps({
  show: {
    type: Boolean,
    default: false
  },
  notice: {
    type: Object,
    default: null
  }
})

const emit = defineEmits(['update:show', 'blocked'])

const userStore = useUserStore()
const visible = ref(props.show)
const reportDialogShow = ref(false)
const reportReason = ref('虚假相亲信息/骗子')
const reportRemark = ref('')

watch(
  () => props.show,
  (val) => {
    visible.value = val
  }
)

const actions = [
  { name: '举报该信息', color: '#ee0a24', key: 'report' },
  { name: '拉黑/不看TA', color: '#ff976a', key: 'block' }
]

const onSelect = (action) => {
  if (!userStore.isLoggedIn) {
    userStore.openAuthModal()
    return
  }

  if (action.key === 'report') {
    reportDialogShow.value = true
  } else if (action.key === 'block') {
    handleBlock()
  }
}

const handleBlock = () => {
  showConfirmDialog({
    title: '确认拉黑',
    message: '拉黑后，您将不再看到该嘉宾发布的任何信息，确认拉黑吗？'
  })
    .then(async () => {
      try {
        const targetUserId = props.notice?.userId || props.notice?.user_id
        const noticeId = props.notice?.id || props.notice?._id
        if (targetUserId || noticeId) {
          // 同时传 noticeId：userId 缺失时后端可从启事反查目标用户
          await blockUser(targetUserId, noticeId)
          showSuccessToast('已拉黑该用户')
          emit('blocked', noticeId)
        } else {
          showToast('无法获取该用户信息')
        }
      } catch (err) {
        // 请求拦截处理
      }
    })
    .catch(() => {})
}

const submitReport = async () => {
  try {
    await reportNotice({
      noticeId: props.notice?.id || props.notice?._id,
      reason: reportReason.value,
      description: reportRemark.value
    })
    showSuccessToast('已收到您的举报，我们将尽快核实')
    reportRemark.value = ''
  } catch (err) {
    // 请求拦截处理
  }
}

const handleClose = () => {
  emit('update:show', false)
}
</script>

<style scoped>
.report-box {
  padding: 12px 0;
}
</style>
