<template>
  <el-card class="panel-card">
    <template #header>
      <div class="panel-header">
        <span>SourcePanel</span>
        <el-tag type="warning">引用来源</el-tag>
      </div>
    </template>

    <el-empty v-if="sources.length === 0" description="提问后会在这里显示来源 chunks。" />

    <el-timeline v-else>
      <el-timeline-item
        v-for="source in sources"
        :key="source.chunk_id"
        :timestamp="`Page ${source.page_number}`"
        placement="top"
      >
        <div class="source-item">
          <strong>{{ source.source_file }}</strong>
          <p>{{ source.chunk_id }}</p>
        </div>
      </el-timeline-item>
    </el-timeline>
  </el-card>
</template>

<script setup lang="ts">
import type { SourceItem } from "../types";

defineProps<{
  sources: SourceItem[];
}>();
</script>

