<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import { useRoute, useRouter, onBeforeRouteLeave } from 'vue-router'
import {
  ArrowLeft,
  ArrowRight,
  Check,
  CloudUpload,
  Trash2,
  GripVertical,
  X,
  Sparkles,
} from 'lucide-vue-next'
import { noticeApi } from '@/api/notice'
import { useUiStore } from '@/stores/ui'
import { useNoticeStore } from '@/stores/notice'
import type { Notice } from '@/types'
import { formatImageList } from '@/utils/image'
import BaseButton from '@/components/base/BaseButton.vue'
import BaseInput from '@/components/base/BaseInput.vue'
import BaseModal from '@/components/base/BaseModal.vue'

const route = useRoute()
const router = useRouter()
const ui = useUiStore()
const noticeStore = useNoticeStore()

const editId = computed(() => (route.params.id ? Number(route.params.id) : null))
const steps = ['基本信息', '个人情况', '照片与补充']
const current = ref(0)
const direction = ref<'next' | 'prev'>('next')
const submitting = ref(false)
const submitted = ref(false)
const dirty = ref(false)
const leaveConfirmOpen = ref(false)
let pendingTo: string | null = null

const form = reactive({
  name: '',
  gender: '',
  age: '',
  phone: '',
  workCity: '',
  housingLocation: '',
  publisherRole: '本人',
  occupation: '',
  income: '',
  education: '',
  height: '',
  weight: '',
  isPublicSector: false,
  socialAccount: '',
  remark: '',
  images: [] as string[],
})

const errors = reactive<Record<string, string>>({})
const uploadProgress = ref(0)
const uploading = ref(false)
const dragOver = ref(false)
const draggingIndex = ref<number | null>(null)
const fileInput = ref<HTMLInputElement | null>(null)
const draftKey = computed(() => `hg_publish_draft_${editId.value ?? 'new'}`)

function validateStep(step: number): boolean {
  Object.keys(errors).forEach((key) => delete errors[key])
  if (step === 0) {
    if (!form.name.trim() || form.name.length > 20) errors.name = '请输入 1~20 个字符的姓名'
    if (!form.gender) errors.gender = '请选择性别'
    if (!form.age || Number(form.age) < 18 || Number(form.age) > 80) errors.age = '请输入 18~80 之间的年龄'
    if (!/^1[3-9]\d{9}$/.test(form.phone)) errors.phone = '请输入正确的手机号'
    if (!form.workCity.trim()) errors.workCity = '请填写工作城市'
    if (!form.housingLocation.trim()) errors.housingLocation = '请填写房产城市'
    if (!form.publisherRole) errors.publisherRole = '请选择发布身份'
  }
  if (step === 2 && form.remark.length > 500) errors.remark = '备注请控制在 500 字以内'
  return Object.keys(errors).length === 0
}

function goNext(): void {
  if (!validateStep(current.value)) return
  direction.value = 'next'
  current.value = Math.min(steps.length - 1, current.value + 1)
}

function goPrev(): void {
  direction.value = 'prev'
  current.value = Math.max(0, current.value - 1)
}

async function submit(): Promise<void> {
  if (!validateStep(0)) {
    current.value = 0
    return
  }
  if (!validateStep(1)) {
    current.value = 1
    return
  }
  if (!validateStep(2)) return

  submitting.value = true
  const payload: Record<string, unknown> = {
    phone: form.phone,
    name: form.name.trim(),
    gender: form.gender,
    age: Number(form.age),
    workCity: form.workCity.trim(),
    housingLocation: form.housingLocation.trim(),
    publisherRole: form.publisherRole,
    occupation: form.occupation.trim(),
    income: form.income === '' ? null : Number(form.income),
    education: form.education,
    height: form.height ? Number(form.height) : null,
    weight: form.weight ? Number(form.weight) : null,
    isPublicSector: form.isPublicSector,
    socialAccount: form.socialAccount.trim(),
    remark: form.remark.trim(),
    images: form.images,
  }

  try {
    if (editId.value) await noticeApi.update(editId.value, payload)
    else await noticeApi.publish(payload)
    submitted.value = true
    localStorage.removeItem(draftKey.value)
    noticeStore.clear()
    ui.success(editId.value ? '启事已更新' : '启事发布成功')
    await router.push('/me')
  } catch {
    // 统一由请求层提示
  } finally {
    submitting.value = false
  }
}

/** 进度环：上传无真实进度事件时，用递增占位反馈，完成后归位 */
async function uploadFiles(files: FileList | File[]): Promise<void> {
  const list = Array.from(files).filter((file) => file.type.startsWith('image/'))
  if (list.length === 0) return
  if (form.images.length + list.length > 9) {
    ui.error('单次最多上传 9 张图片')
    return
  }
  uploading.value = true
  uploadProgress.value = 8
  const timer = window.setInterval(() => {
    if (uploadProgress.value < 88) uploadProgress.value += 9
  }, 130)
  try {
    const result = await noticeApi.upload(list)
    form.images = [...form.images, ...formatImageList(result.urls)]
    uploadProgress.value = 100
    ui.success(`已上传 ${result.urls.length} 张图片`)
  } catch {
    // 统一提示
  } finally {
    window.clearInterval(timer)
    window.setTimeout(() => {
      uploading.value = false
      uploadProgress.value = 0
    }, 320)
  }
}

function onDrop(event: DragEvent): void {
  dragOver.value = false
  if (event.dataTransfer?.files) void uploadFiles(event.dataTransfer.files)
}

function removeImage(index: number): void {
  form.images.splice(index, 1)
}

/** HTML5 拖拽排序：拖动缩略图调整展示顺序 */
function onThumbDragStart(index: number): void {
  draggingIndex.value = index
}

function onThumbDrop(index: number): void {
  if (draggingIndex.value === null || draggingIndex.value === index) return
  const next = [...form.images]
  const [moved] = next.splice(draggingIndex.value, 1)
  next.splice(index, 0, moved)
  form.images = next
  draggingIndex.value = null
}

function saveDraft(): void {
  if (submitted.value || !dirty.value) return
  try {
    localStorage.setItem(draftKey.value, JSON.stringify({ ...form, step: current.value }))
  } catch {
    // 存储不可用不影响发布
  }
}

let saveTimer: number | null = null
watch(
  form,
  () => {
    dirty.value = true
    if (saveTimer !== null) window.clearTimeout(saveTimer)
    saveTimer = window.setTimeout(saveDraft, 500)
  },
  { deep: true },
)

watch(current, saveDraft)

onBeforeRouteLeave((to) => {
  if (submitted.value || !dirty.value) return true
  pendingTo = to.fullPath
  leaveConfirmOpen.value = true
  return false
})

function confirmLeave(): void {
  leaveConfirmOpen.value = false
  submitted.value = true
  const target = pendingTo
  pendingTo = null
  if (target) void router.push(target)
}

function stayHere(): void {
  leaveConfirmOpen.value = false
  pendingTo = null
}

onMounted(async () => {
  let loaded = false
  try {
    const raw = localStorage.getItem(draftKey.value)
    if (raw) {
      const draft = JSON.parse(raw) as typeof form & { step?: number }
      Object.assign(form, draft)
      current.value = draft.step ?? 0
      loaded = true
      ui.toast('已恢复上次编辑的草稿', 'info')
    }
  } catch {
    // 草稿损坏则忽略
  }

  if (editId.value) {
    const existing = noticeStore.notices.find((item) => item.id === editId.value)
    if (existing) {
      Object.assign(form, {
        name: existing.name,
        gender: existing.gender,
        age: String(existing.age || ''),
        phone: existing.phone.replace(/\*/g, '') || '',
        workCity: existing.workCity,
        housingLocation: existing.housingLocation,
        publisherRole: existing.publisherRole,
        occupation: existing.occupation || '',
        income: existing.income ? String(existing.income) : '',
        education: existing.education || '',
        height: existing.height ? String(existing.height) : '',
        weight: existing.weight ? String(existing.weight) : '',
        isPublicSector: Boolean(existing.isPublicSector),
        socialAccount: existing.socialAccount || '',
        remark: existing.remark || '',
        images: formatImageList(existing.images),
      })
      loaded = true
    } else {
      await noticeStore.load(true)
    }
  }

  await nextTick()
  if (loaded) dirty.value = false
})

onBeforeUnmount(() => {
  if (saveTimer !== null) window.clearTimeout(saveTimer)
  saveDraft()
})
</script>

<template>
  <div class="page-container pb-10">
    <button class="mb-6 flex items-center gap-2 text-sm text-content-muted hover:text-accent" @click="router.back()">
      <ArrowLeft class="h-4 w-4" />返回
    </button>

    <div class="mx-auto max-w-3xl">
      <header class="mb-8">
        <p class="flex items-center gap-2 text-xs uppercase tracking-widest2 text-gold-600">
          <Sparkles class="h-3.5 w-3.5" /> {{ editId ? 'EDIT YOUR NOTICE' : 'CREATE YOUR NOTICE' }}
        </p>
        <h1 class="mt-3 font-serif text-3xl font-semibold tracking-wide">
          {{ editId ? '编辑启事' : '发布启事' }}
        </h1>
        <p class="mt-2 text-sm text-content-muted">分三步完成，内容会自动保存为草稿。</p>
      </header>

      <!-- 步骤进度条 -->
      <div class="card-surface mb-6 flex items-center px-6 py-5">
        <template v-for="(step, index) in steps" :key="step">
          <button class="flex items-center gap-2.5" @click="index < current && (current = index)">
            <span
              class="flex h-8 w-8 items-center justify-center rounded-full border text-sm font-semibold transition-all duration-base"
              :class="index < current
                ? 'border-accent bg-accent text-white'
                : index === current
                  ? 'border-rouge-600 bg-rouge-600 text-white'
                  : 'border-line text-content-subtle'"
            >
              <Check v-if="index < current" class="h-4 w-4" />
              <template v-else>{{ index + 1 }}</template>
            </span>
            <span class="hidden text-sm font-medium sm:block" :class="index === current ? 'text-content' : 'text-content-subtle'">
              {{ step }}
            </span>
          </button>
          <div v-if="index < steps.length - 1" class="mx-3 h-px flex-1 bg-line sm:mx-5" />
        </template>
      </div>

      <div class="card-surface overflow-hidden p-6 sm:p-8">
        <Transition :name="direction === 'next' ? 'slide-next' : 'slide-prev'" mode="out-in">
          <!-- 步骤 1 -->
          <div v-if="current === 0" key="step0">
            <h2 class="mb-6 font-serif text-xl font-semibold">先认识一下你</h2>
            <div class="grid gap-x-5 gap-y-1 sm:grid-cols-2">
              <BaseInput v-model="form.name" label="姓名" placeholder="请输入姓名" :error="errors.name" :maxlength="20" />
              <div>
                <p class="mb-2 text-sm text-content-muted">性别</p>
                <div class="flex gap-2 pt-2">
                  <button v-for="g in ['男', '女']" :key="g" class="choice-btn" :class="form.gender === g ? 'choice-active' : ''" @click="form.gender = g">{{ g }}</button>
                </div>
                <p v-if="errors.gender" class="mt-1 text-xs text-danger">{{ errors.gender }}</p>
              </div>
              <BaseInput v-model="form.age" label="年龄" type="number" placeholder="请输入年龄" :error="errors.age" />
              <BaseInput v-model="form.phone" label="手机号" type="tel" placeholder="用于核验身份" :error="errors.phone" :maxlength="11" />
              <BaseInput v-model="form.workCity" label="工作城市" placeholder="如：上海" :error="errors.workCity" />
              <BaseInput v-model="form.housingLocation" label="房产城市" placeholder="如：杭州" :error="errors.housingLocation" />
              <div class="sm:col-span-2">
                <p class="mb-2 text-sm text-content-muted">发布身份</p>
                <div class="flex flex-wrap gap-2">
                  <button v-for="r in ['本人', '父母', '亲友', '媒人']" :key="r" class="choice-btn" :class="form.publisherRole === r ? 'choice-active' : ''" @click="form.publisherRole = r">{{ r }}</button>
                </div>
              </div>
            </div>
          </div>

          <!-- 步骤 2 -->
          <div v-else-if="current === 1" key="step1">
            <h2 class="mb-6 font-serif text-xl font-semibold">聊聊你的生活</h2>
            <div class="grid gap-x-5 gap-y-1 sm:grid-cols-2">
              <BaseInput v-model="form.occupation" label="职业" placeholder="如：产品设计师" />
              <div class="field-static">
                <label>学历</label>
                <select v-model="form.education" class="field-select">
                  <option value="">请选择</option>
                  <option v-for="e in ['大专', '本科', '硕士', '博士']" :key="e" :value="e">{{ e }}</option>
                </select>
              </div>
              <BaseInput v-model="form.income" label="年收入（万元）" type="number" placeholder="如：20" />
              <BaseInput v-model="form.height" label="身高 (cm)" type="number" placeholder="如：170" />
              <BaseInput v-model="form.weight" label="体重 (kg)" type="number" placeholder="如：60" />
              <BaseInput v-model="form.socialAccount" label="社交账号（选填）" placeholder="微信 / 其他" />
              <label class="flex cursor-pointer items-end gap-3 pb-3">
                <input v-model="form.isPublicSector" type="checkbox" class="h-4 w-4 accent-[rgb(var(--rouge-600))]" />
                <span class="text-sm text-content-muted">在体制内工作</span>
              </label>
            </div>
          </div>

          <!-- 步骤 3 -->
          <div v-else key="step2">
            <h2 class="mb-2 font-serif text-xl font-semibold">照片与补充说明</h2>
            <p class="mb-6 text-sm text-content-muted">真实照片能显著提升信任感，图片将自动压缩并审核。</p>

            <!-- 拖拽上传区 -->
            <div
              class="flex flex-col items-center justify-center rounded-md border-2 border-dashed px-6 py-8 text-center transition-all duration-base"
              :class="dragOver ? 'border-gold-400 bg-gold-50/60 dark:bg-gold-900/10' : 'border-line bg-surface-2'"
              @dragover.prevent="dragOver = true"
              @dragleave.prevent="dragOver = false"
              @drop.prevent="onDrop"
            >
              <CloudUpload class="h-8 w-8 text-content-subtle" />
              <p class="mt-3 text-sm font-medium text-content">拖拽图片到这里，或点击选择</p>
              <p class="mt-1 text-xs text-content-subtle">最多 9 张 · 自动压缩为 WebP</p>
              <BaseButton variant="ghost" size="sm" class="mt-4" @click="fileInput?.click()">选择图片</BaseButton>
              <input
                ref="fileInput"
                type="file"
                accept="image/*"
                multiple
                class="hidden"
                @change="(e) => { const input = e.target as HTMLInputElement; if (input.files) void uploadFiles(input.files); input.value = '' }"
              />
            </div>

            <!-- 上传进度环 -->
            <div v-if="uploading" class="mt-4 flex items-center gap-3 text-sm text-content-muted">
              <svg class="h-8 w-8 -rotate-90" viewBox="0 0 36 36">
                <circle cx="18" cy="18" r="15" fill="none" stroke="rgb(var(--border))" stroke-width="3" />
                <circle cx="18" cy="18" r="15" fill="none" stroke="rgb(var(--accent))" stroke-width="3" stroke-linecap="round"
                  stroke-dasharray="94.2" :stroke-dashoffset="94.2 * (1 - uploadProgress / 100)" />
              </svg>
              正在上传与审核图片… {{ uploadProgress }}%
            </div>

            <!-- 缩略图：可拖拽排序、可删除 -->
            <div v-if="form.images.length" class="mt-4 grid grid-cols-3 gap-3 sm:grid-cols-4">
              <div
                v-for="(image, index) in form.images"
                :key="`${image}-${index}`"
                draggable="true"
                class="group relative aspect-square cursor-grab overflow-hidden rounded-sm border border-line active:cursor-grabbing"
                :class="draggingIndex === index ? 'opacity-40 ring-2 ring-accent' : ''"
                @dragstart="onThumbDragStart(index)"
                @dragend="draggingIndex = null"
                @dragover.prevent
                @drop.prevent="onThumbDrop(index)"
              >
                <img :src="image" alt="" class="h-full w-full object-cover" />
                <span class="absolute left-1 top-1 rounded-full bg-rouge-900/60 px-1.5 text-[10px] text-white">{{ index + 1 }}</span>
                <GripVertical class="absolute right-1 top-1 h-3.5 w-3.5 text-white/80" />
                <button
                  class="absolute bottom-1 right-1 rounded-full bg-white/90 p-1 text-danger opacity-0 transition-opacity group-hover:opacity-100"
                  aria-label="删除图片"
                  @click="removeImage(index)"
                ><Trash2 class="h-3.5 w-3.5" /></button>
              </div>
            </div>

            <div class="mt-6">
              <label class="mb-2 block text-sm font-medium text-content-muted">自我介绍与期待</label>
              <textarea
                v-model="form.remark"
                rows="6"
                maxlength="500"
                placeholder="聊聊你的生活、性格，以及期待遇见怎样的人…"
                class="w-full resize-none rounded-sm border border-line bg-surface/70 p-4 text-sm leading-relaxed outline-none transition-colors placeholder:text-content-subtle focus:border-gold-400"
              />
              <div class="mt-1 flex justify-between text-xs">
                <span class="text-danger">{{ errors.remark }}</span>
                <span class="text-content-subtle">{{ form.remark.length }}/500</span>
              </div>
            </div>
          </div>
        </Transition>

        <!-- 底部导航 -->
        <div class="mt-8 flex items-center justify-between border-t border-line pt-6">
          <BaseButton v-if="current > 0" variant="ghost" @click="goPrev">
            <template #prefix><ArrowLeft class="h-4 w-4" /></template>上一步
          </BaseButton>
          <span v-else />
          <BaseButton v-if="current < steps.length - 1" @click="goNext">
            下一步<template #suffix><ArrowRight class="h-4 w-4" /></template>
          </BaseButton>
          <BaseButton v-else :loading="submitting" variant="gold" @click="submit">
            <template #prefix><Check class="h-4 w-4" /></template>
            {{ editId ? '保存修改' : '确认发布' }}
          </BaseButton>
        </div>
      </div>
    </div>

    <!-- 未保存离开确认 -->
    <BaseModal :model-value="leaveConfirmOpen" title="尚未保存的草稿" width="420px" @update:model-value="stayHere">
      <p class="text-sm leading-relaxed text-content-muted">你的修改已自动保存在本机，但启事尚未提交。确定要离开吗？</p>
      <div class="mt-6 flex justify-end gap-3">
        <BaseButton variant="ghost" @click="stayHere">继续编辑</BaseButton>
        <BaseButton variant="danger" @click="confirmLeave">确认离开</BaseButton>
      </div>
    </BaseModal>
  </div>
</template>

<style scoped>
.choice-btn {
  border: 1px solid rgb(var(--border));
  border-radius: var(--r-full);
  padding: 7px 18px;
  font-size: var(--fs-sm);
  color: rgb(var(--text-2));
  transition: all var(--dur-micro) var(--ease-silk);
}

.choice-btn:hover {
  border-color: rgb(var(--gold-300));
}

.choice-active {
  border-color: rgb(var(--rouge-600));
  background: rgb(var(--rouge-600));
  color: white;
}

/* 与 BaseInput 几何对齐：18px 标签条 + 52px 控件，保证网格左右对齐 */
.field-static {
  position: relative;
  padding-top: 18px;
}

.field-static label {
  position: absolute;
  top: 0;
  font-size: var(--fs-xs);
  color: rgb(var(--brand));
  letter-spacing: 0.04em;
}

.field-select {
  width: 100%;
  height: 52px;
  border: 1px solid rgb(var(--border-strong));
  border-radius: var(--r-sm);
  background: rgb(var(--surface) / 0.75);
  padding: 0 14px;
  font-size: var(--fs-base);
  color: rgb(var(--text));
  outline: none;
  transition:
    border-color var(--dur-base) var(--ease-silk),
    box-shadow var(--dur-base) var(--ease-silk);
}

.field-select:focus {
  border-color: rgb(var(--gold-400));
  background: rgb(var(--surface));
  box-shadow:
    0 0 0 3px rgb(var(--gold-400) / 0.12),
    0 0 20px rgb(var(--gold-400) / 0.1);
}

.slide-next-enter-active,
.slide-next-leave-active,
.slide-prev-enter-active,
.slide-prev-leave-active {
  transition: all var(--dur-base) var(--ease-silk);
}

.slide-next-enter-from {
  opacity: 0;
  transform: translate3d(24px, 0, 0);
}

.slide-next-leave-to {
  opacity: 0;
  transform: translate3d(-24px, 0, 0);
}

.slide-prev-enter-from {
  opacity: 0;
  transform: translate3d(-24px, 0, 0);
}

.slide-prev-leave-to {
  opacity: 0;
  transform: translate3d(24px, 0, 0);
}
</style>
