import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import { userApi } from '@/api/user'
import type {
  Notice,
  ProfileData,
  Quota,
  User,
  VerificationStatus,
} from '@/types'

export const useUserStore = defineStore('user', () => {
  const profile = ref<ProfileData | null>(null)
  const myNotices = ref<Notice[]>([])
  const wishes = ref<Notice[]>([])
  const wishIds = ref<number[]>([])
  const verification = ref<VerificationStatus | null>(null)
  const loading = ref(false)

  const quota = computed<Quota>(() => profile.value?.quota ?? {})
  const remaining = computed(() => Number(quota.value.remaining ?? 0))
  const membershipType = computed(() => profile.value?.user?.membershipType ?? 'free')
  const isVerified = computed(() => Boolean(profile.value?.user?.isVerified))
  const noticeCount = computed(() => Number(profile.value?.user?.noticeCount ?? myNotices.value.length))

  async function fetchProfile(): Promise<ProfileData> {
    const data = await userApi.profile()
    profile.value = data
    if (wishIds.value.length === 0) {
      // 配额接口不返回收藏，交由 fetchWishIds 单独补齐
    }
    return data
  }

  async function fetchWishIds(): Promise<number[]> {
    const data = await userApi.wishIds()
    wishIds.value = data.wishIds ?? []
    return wishIds.value
  }

  async function fetchWishes(): Promise<Notice[]> {
    const data = await userApi.wishes()
    wishes.value = data.notices ?? []
    wishIds.value = data.wishIds ?? wishes.value.map((item) => item.id)
    return wishes.value
  }

  async function fetchMyNotices(): Promise<Notice[]> {
    const data = await userApi.myNotices()
    myNotices.value = data.notices ?? []
    return myNotices.value
  }

  async function fetchVerification(): Promise<VerificationStatus> {
    const data = await userApi.verifyStatus()
    verification.value = data
    return data
  }

  async function updateName(name: string): Promise<User> {
    const data = await userApi.updateProfile(name)
    if (profile.value) profile.value.user = data.user
    return data.user
  }

  async function submitVerification(realName: string, idCardNo: string): Promise<User> {
    const data = await userApi.verify({ realName, idCardNo })
    if (profile.value) profile.value.user = data.user
    verification.value = {
      isVerified: true,
      idCardNameMasked: data.user.idCardNameMasked,
      idCardNoMasked: data.user.idCardNoMasked,
      verifiedAt: data.user.verifiedAt,
    }
    return data.user
  }

  function setWishIds(ids: number[]): void {
    wishIds.value = ids
  }

  function clear(): void {
    profile.value = null
    myNotices.value = []
    wishes.value = []
    wishIds.value = []
    verification.value = null
  }

  return {
    profile,
    myNotices,
    wishes,
    wishIds,
    verification,
    loading,
    quota,
    remaining,
    membershipType,
    isVerified,
    noticeCount,
    fetchProfile,
    fetchWishIds,
    fetchWishes,
    fetchMyNotices,
    fetchVerification,
    updateName,
    submitVerification,
    setWishIds,
    clear,
  }
})
