import { defineStore } from 'pinia'
import { ref } from 'vue'
import { uploadApi } from '@/api/upload'
import type { UploadFileItem, ParsedRecord, DataImportResponse } from '@/types'

export const useUploadStore = defineStore('upload', () => {
  const uploading = ref(false)
  const progress = ref(0)
  const parseResult = ref<ParsedRecord | null>(null)
  const importResult = ref<DataImportResponse | null>(null)
  const fileList = ref<UploadFileItem[]>([])
  const errorMessage = ref('')

  const CHUNK_SIZE = 2 * 1024 * 1024

  async function uploadFile(file: File) {
    uploading.value = true
    progress.value = 0
    errorMessage.value = ''
    parseResult.value = null
    importResult.value = null

    try {
      const total_chunks = Math.ceil(file.size / CHUNK_SIZE)
      const initRes = await uploadApi.init(file.name, total_chunks, file.size)

      for (let i = 0; i < total_chunks; i++) {
        const start = i * CHUNK_SIZE
        const chunk = file.slice(start, start + CHUNK_SIZE)
        await uploadApi.uploadChunk(initRes.upload_id, i, chunk)
        progress.value = Math.round(((i + 1) / total_chunks) * 100)
      }

      await uploadApi.merge(initRes.upload_id)
      progress.value = 100

      const parsed = await uploadApi.parse(initRes.upload_id)
      parseResult.value = parsed

      const imported = await uploadApi.import(initRes.upload_id)
      importResult.value = imported

      await fetchFiles()
      return imported
    } catch (e) {
      errorMessage.value = (e as Error).message
      throw e
    } finally {
      uploading.value = false
    }
  }

  async function directImport(file: File) {
    uploading.value = true
    errorMessage.value = ''
    importResult.value = null
    try {
      const res = await uploadApi.directImport(file)
      importResult.value = res
      await fetchFiles()
      return res
    } catch (e) {
      errorMessage.value = (e as Error).message
      throw e
    } finally {
      uploading.value = false
    }
  }

  async function fetchFiles() {
    try {
      fileList.value = await uploadApi.files()
    } catch {
      fileList.value = []
    }
  }

  function reset() {
    progress.value = 0
    parseResult.value = null
    importResult.value = null
    errorMessage.value = ''
  }

  return {
    uploading,
    progress,
    parseResult,
    importResult,
    fileList,
    errorMessage,
    uploadFile,
    directImport,
    fetchFiles,
    reset,
  }
})
