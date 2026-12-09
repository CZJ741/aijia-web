<script setup lang="ts">
import { ShieldCheck, LockKeyhole, EyeOff, Trash2, UserCheck } from 'lucide-vue-next'

const sections = [
  {
    icon: LockKeyhole,
    title: '信息最小化收集',
    body: '我们只收集完成身份核验与服务所必需的信息。证件号码经哈希处理后存储，界面仅展示掩码结果，不保留明文。',
  },
  {
    icon: EyeOff,
    title: '联系方式脱敏',
    body: '启事列表中的手机号一律以 138****1234 形式展示。只有登录用户主动查看时，才会通过接口返回完整信息并记录访问。',
  },
  {
    icon: UserCheck,
    title: '实名与审核',
    body: '发布内容与图片会经过机审，实名用户展示可信标识。我们保留对违规内容下架与账号处理的权利。',
  },
  {
    icon: Trash2,
    title: '自主控制与注销',
    body: '您可以随时修改或删除自己发布的启事，也可以在个人中心申请注销账号。注销将级联删除名下启事、图片、收藏与订单记录。',
  },
]
</script>

<template>
  <div class="page-container pb-10">
    <header class="mb-10 max-w-2xl">
      <p class="flex items-center gap-2 text-xs uppercase tracking-widest2 text-gold-600">
        <ShieldCheck class="h-3.5 w-3.5" /> PRIVACY & SAFETY
      </p>
      <h1 class="mt-3 font-serif text-3xl font-semibold tracking-wide">隐私与安全</h1>
      <p class="mt-3 text-sm leading-relaxed text-content-muted">
        把个人信息交给我们，是一份信任。这份说明解释我们如何保管它。
      </p>
    </header>

    <div class="grid gap-4 sm:grid-cols-2">
      <section v-for="item in sections" :key="item.title" v-reveal class="card-surface p-6">
        <div class="flex h-10 w-10 items-center justify-center rounded-full bg-rouge-50 text-rouge-600 dark:bg-rouge-800/60 dark:text-rouge-200">
          <component :is="item.icon" class="h-5 w-5" />
        </div>
        <h2 class="mt-4 font-serif text-lg font-semibold">{{ item.title }}</h2>
        <p class="mt-2 text-sm leading-relaxed text-content-muted">{{ item.body }}</p>
      </section>
    </div>

    <div class="card-surface mt-6 p-6">
      <h2 class="font-serif text-lg font-semibold">联系我们</h2>
      <p class="mt-2 text-sm leading-relaxed text-content-muted">
        如对隐私政策有疑问，或对平台内容有异议，可通过页面举报入口提交，我们会在 24 小时内响应。
      </p>
    </div>
  </div>
</template>
