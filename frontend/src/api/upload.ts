import request from './index'
import type {
  UploadInitResponse,
  ChunkUploadResponse,
  MergeResponse,
  UploadStatus,
  UploadFileItem,
  ParsedRecord,
  DataImportResponse,
} from '@/types'

export const uploadApi = {
  init(filename: string, total_chunks: number, file_size: number) {
    return request.post<any, UploadInitResponse>('/upload/init', {
      filename,
      total_chunks,
      file_size,
    })
  },

  uploadChunk(upload_id: string, chunk_index: number, chunk: Blob) {
    const form = new FormData()
    form.append('upload_id', upload_id)
    form.append('chunk_index', String(chunk_index))
    form.append('file', chunk)
    return request.post<any, ChunkUploadResponse>('/upload/chunk', form)
  },

  merge(upload_id: string) {
    return request.post<any, MergeResponse>('/upload/merge', { upload_id })
  },

  status(upload_id: string) {
    return request.get<any, UploadStatus>(`/upload/status/${upload_id}`)
  },

  files() {
    return request.get<any, UploadFileItem[]>('/upload/files')
  },

  parse(upload_id: string) {
    return request.post<any, ParsedRecord>(`/upload/parse/${upload_id}`)
  },

  import(upload_id: string) {
    return request.post<any, DataImportResponse>(`/upload/import/${upload_id}`)
  },

  directImport(file: File) {
    const form = new FormData()
    form.append('file', file)
    return request.post<any, DataImportResponse>('/upload/direct-import', form)
  },
}
