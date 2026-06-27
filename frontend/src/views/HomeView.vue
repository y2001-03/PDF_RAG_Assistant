<template>
  <div class="page-shell">
    <section class="hero-section">
      <p class="eyebrow">Minimal RAG Workflow Demo</p>
      <h1>PDF RAG Assistant</h1>
      <p class="hero-copy">
        一个用于学习和展示 PDF 上传、解析、切分、Embedding、FAISS 检索到问答生成的最小可用版本。
      </p>
      <el-alert
        :title="banner"
        type="info"
        :closable="false"
        show-icon
      />
    </section>

    <section class="content-grid">
      <PDFUploadPanel @uploaded="handleUploaded" />
      <ChatPanel @answered="handleAnswered" />
      <SourcePanel :sources="sources" />
    </section>
  </div>
</template>

<script setup lang="ts">
import { ref } from "vue";
import ChatPanel from "../components/ChatPanel.vue";
import PDFUploadPanel from "../components/PDFUploadPanel.vue";
import SourcePanel from "../components/SourcePanel.vue";
import type { SourceItem } from "../types";

const banner = ref("后端未配置 API Key 时，会自动返回 mock answer，但响应结构保持一致。");
const sources = ref<SourceItem[]>([]);

function handleUploaded(message: string) {
  banner.value = message;
}

function handleAnswered(nextSources: SourceItem[]) {
  sources.value = nextSources;
}
</script>
