import { apiGet, apiPost, apiUpload } from './request'
import type {
  ContactInfo,
  NoticeFilters,
  NoticeListData,
  UploadResult,
} from '@/types'

export const noticeApi = {
  list: (filters: NoticeFilters = {}) =>
    apiGet<NoticeListData>('/notice/list', filters as Record<string, unknown>),

  view: (noticeId: number | string) =>
    apiPost<{ noticeId: number; viewCount: number }>('/notice/view', { noticeId }),

  viewPhone: (noticeId: number | string) =>
    apiPost<ContactInfo>('/notice/viewPhone', { noticeId }),

  publish: (payload: Record<string, unknown>) =>
    apiPost<{ noticeId: number; userId: number }>('/notice/publish', payload),

  update: (id: number | string, payload: Record<string, unknown>) =>
    apiPost<{ noticeId: number }>(`/notice/update/${id}`, payload),

  remove: (id: number | string) =>
    apiPost<{ noticeId: number }>(`/notice/delete/${id}`),

  upload: (files: File | File[]) => {
    const formData = new FormData()
    const list = Array.isArray(files) ? files : [files]
    list.forEach((file) => formData.append('file', file))
    return apiUpload<UploadResult>('/notice/upload', formData)
  },

  report: (data: { noticeId: number | string; reason: string; description?: string }) =>
    apiPost<null>('/notice/report', data),
}
