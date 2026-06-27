<template>
  <el-card class="panel-card">
    <template #header>
      <div class="panel-header">
        <span>ChatPanel</span>
        <el-tag type="success">TopK = 5</el-tag>
      </div>
    </template>

    <div class="chat-history">
      <div v-for="(message, index) in messages" :key="index" :class="['chat-bubble', message.role]">
        <strong>{{ message.role === "user" ? "你" : "Assistant" }}</strong>
        <p>{{ message.content }}</p>
      </div>
    </div>

    <el-input
      v-model="question"
      type="textarea"
      :rows="4"
      resize="none"
      placeholder="请输入关于 PDF 内容的问题"
    />

    <div class="panel-actions">
      <el-button type="primary" :loading="asking" @click="submitQuestion">发送问题</el-button>
    </div>
  </el-card>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { ElMessage } from "element-plus";
import { askQuestion } from "../api/rag";
import type { ChatMessage, SourceItem } from "../types";

const emit = defineEmits<{
  answered: [sources: SourceItem[]];
}>();

const question = ref("");
const asking = ref(false);
const messages = ref<ChatMessage[]>([
  {
    role: "assistant",
    content: "上传 PDF 后就可以开始提问了。没有配置 API Key 时，后端会返回 mock answer。"
  }
]);

async function submitQuestion() {
  if (!question.value.trim()) {
    ElMessage.warning("请输入问题。");
    return;
  }

  const currentQuestion = question.value.trim();
  messages.value.push({ role: "user", content: currentQuestion });
  question.value = "";
  asking.value = true;

  try {
    const result = await askQuestion(currentQuestion);
    messages.value.push({ role: "assistant", content: result.answer });
    emit("answered", result.sources);
  } catch (error: any) {
    const detail = error?.response?.data?.detail ?? "提问失败，请检查后端是否启动。";
    messages.value.push({ role: "assistant", content: detail });
  } finally {
    asking.value = false;
  }
}
</script>

