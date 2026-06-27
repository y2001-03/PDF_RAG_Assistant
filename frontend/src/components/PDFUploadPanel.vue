<template>
  <el-card class="panel-card">
    <template #header>
      <div class="panel-header">
        <span>PDFUploadPanel</span>
        <el-tag type="info">上传并入库</el-tag>
      </div>
    </template>

    <el-upload
      drag
      action=""
      :auto-upload="false"
      :show-file-list="true"
      :limit="1"
      accept=".pdf"
      :on-change="handleFileChange"
      :on-remove="handleRemove"
    >
      <el-icon class="upload-icon"><UploadFilled /></el-icon>
      <div class="el-upload__text">拖拽 PDF 到这里，或点击选择文件</div>
      <template #tip>
        <div class="upload-tip">V1.0 仅支持单个 PDF 上传，默认 chunk_size=500, overlap=100。</div>
      </template>
    </el-upload>

    <div class="panel-actions">
      <el-button
        type="primary"
        :disabled="!selectedFile"
        :loading="uploading"
        @click="submitUpload"
      >
        上传并建立索引
      </el-button>
    </div>

    <el-alert
      v-if="statusMessage"
      :title="statusMessage"
      :type="statusType"
      show-icon
      :closable="false"
    />
  </el-card>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { ElMessage } from "element-plus";
import { UploadFilled } from "@element-plus/icons-vue";
import type { UploadFile } from "element-plus";
import { uploadPdf } from "../api/rag";

const emit = defineEmits<{
  uploaded: [message: string];
}>();

const selectedFile = ref<File | null>(null);
const uploading = ref(false);
const statusMessage = ref("");
const statusType = ref<"success" | "warning" | "info" | "error">("info");

function handleFileChange(file: UploadFile) {
  selectedFile.value = file.raw ?? null;
}

function handleRemove() {
  selectedFile.value = null;
}

async function submitUpload() {
  if (!selectedFile.value) {
    ElMessage.warning("请先选择一个 PDF 文件。");
    return;
  }

  uploading.value = true;
  try {
    const result = await uploadPdf(selectedFile.value);
    statusType.value = "success";
    statusMessage.value = `${result.file_name} 已入库，共生成 ${result.chunks_count} 个 chunks。`;
    emit("uploaded", statusMessage.value);
  } catch (error: any) {
    console.error("PDF upload failed:", error?.response?.data ?? error);
    statusType.value = "error";
    statusMessage.value = error?.response?.data?.detail ?? "上传失败，请检查后端服务。";
  } finally {
    uploading.value = false;
  }
}
</script>
