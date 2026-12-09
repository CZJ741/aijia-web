<script setup lang="ts">
import { useRouter } from 'vue-router'
const router = useRouter()
</script>

<template>
  <footer class="mt-20 border-t border-line py-10">
    <div class="page-container flex flex-col items-center justify-between gap-6 sm:flex-row">
      <div class="flex items-center gap-4">
        <img src="/logo.png" alt="爱家婚恋" class="footer-logo h-10 w-auto object-contain" />
        <span class="hidden h-8 w-px bg-line sm:block" />
        <p class="hidden text-xs text-content-subtle sm:block">以诚相待，遇见同频的人</p>
      </div>
      <div class="flex flex-wrap items-center justify-center gap-x-6 gap-y-2 text-xs text-content-muted">
        <button class="hover:text-accent" @click="router.push('/privacy')">隐私与安全</button>
        <button class="hover:text-accent" @click="router.push('/membership')">会员权益</button>
        <span class="text-content-subtle">© 2026 爱家婚恋</span>
      </div>
    </div>
  </footer>
</template>

<style scoped>
[data-theme='dark'] .footer-logo {
  filter: brightness(1.45) saturate(0.95);
}
</style>
