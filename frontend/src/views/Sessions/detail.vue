<template>
  <div class="session-detail-page">
    <div class="page-header">
      <el-button text @click="$router.back()">
        <el-icon><ArrowLeft /></el-icon>
        返回列表
      </el-button>
      <div class="header-actions">
        <el-dropdown @command="handleExport">
          <el-button type="primary">
            <el-icon><Download /></el-icon>
            导出
            <el-icon class="el-icon--right"><ArrowDown /></el-icon>
          </el-button>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="markdown"
                >导出 Markdown</el-dropdown-item
              >
              <el-dropdown-item command="txt">导出 TXT</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
        <el-button type="danger" @click="deleteSession">
          <el-icon><Delete /></el-icon>
          删除会话
        </el-button>
      </div>
    </div>

    <el-card v-loading="loading" class="info-card">
      <template #header>
        <div class="card-header">
          <span>📋 会话信息</span>
        </div>
      </template>

      <el-descriptions :column="3" border>
        <el-descriptions-item label="会话标题" :span="3">
          {{ session.title }}
        </el-descriptions-item>
        <el-descriptions-item label="会话ID">
          {{ session.id }}
        </el-descriptions-item>
        <el-descriptions-item label="使用模型">
          <el-tag>{{ session.model }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="对话轮次">
          {{ session.turn_count }} 轮
        </el-descriptions-item>
        <el-descriptions-item label="创建时间">
          {{ formatTime(session.created_at) }}
        </el-descriptions-item>
        <el-descriptions-item label="更新时间">
          {{ formatTime(session.updated_at) }}
        </el-descriptions-item>
        <el-descriptions-item label="关联技能" :span="3">
          <el-tag
            v-for="skill in session.skills"
            :key="skill"
            size="small"
            type="info"
            class="mr-1"
          >
            {{ skill }}
          </el-tag>
          <span
            v-if="!session.skills || session.skills.length === 0"
            class="text-secondary"
            >无</span
          >
        </el-descriptions-item>
      </el-descriptions>
    </el-card>

    <el-card style="margin-top: 20px">
      <template #header>
        <div class="card-header">
          <span>💬 对话内容</span>
          <el-button text size="small" @click="copyAllMessages">
            <el-icon><CopyDocument /></el-icon>
            复制全部
          </el-button>
        </div>
      </template>

      <div
        class="messages-container"
        v-if="session.messages && session.messages.length > 0"
      >
        <div
          class="message-item"
          :class="{
            'user-message': msg.role === 'user',
            'assistant-message': msg.role === 'assistant',
          }"
          v-for="(msg, index) in session.messages"
          :key="index"
        >
          <div class="message-header">
            <div class="message-avatar">
              <el-icon v-if="msg.role === 'user'" size="20"><User /></el-icon>
              <el-icon v-else size="20"><Cpu /></el-icon>
            </div>
            <div class="message-info">
              <span class="message-role">
                {{ msg.role === "user" ? "用户" : "助手" }}
              </span>
              <el-tag
                v-if="msg.role === 'assistant' && msg.model"
                size="small"
                type="info"
              >
                {{ msg.model }}
              </el-tag>
              <span class="message-time">{{ formatTime(msg.timestamp) }}</span>
            </div>
            <div class="message-actions">
              <el-tooltip content="复制">
                <el-button text size="small" @click="copyMessage(msg.content)">
                  <el-icon><CopyDocument /></el-icon>
                </el-button>
              </el-tooltip>
            </div>
          </div>
          <div class="message-content">
            <div
              class="message-text"
              v-html="renderMarkdown(msg.content)"
            ></div>
          </div>
        </div>
      </div>

      <el-empty
        v-if="!session.messages || session.messages.length === 0"
        description="暂无对话内容"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import { ElMessage, ElMessageBox } from "element-plus";
import { marked } from "marked";
import api from "@/api";

const route = useRoute();
const router = useRouter();
const loading = ref(false);
const session = ref({
  id: "",
  title: "",
  created_at: "",
  updated_at: "",
  model: "",
  skills: [],
  turn_count: 0,
  messages: [],
});

const formatTime = (time) => {
  if (!time) return "-";
  const d = new Date(time);
  return d.toLocaleString("zh-CN");
};

const renderMarkdown = (content) => {
  if (!content) return "";
  try {
    return marked.parse(content);
  } catch {
    return content.replace(/\n/g, "<br>");
  }
};

const fetchSession = async () => {
  const id = route.params.id;
  if (!id) return;

  loading.value = true;
  try {
    const data = await api.get(`/sessions/${id}`);
    session.value = data;
  } catch (e) {
    console.error("Failed to fetch session:", e);
    ElMessage.error("获取会话详情失败");
  } finally {
    loading.value = false;
  }
};

const copyMessage = async (content) => {
  try {
    await navigator.clipboard.writeText(content);
    ElMessage.success("已复制到剪贴板");
  } catch {
    ElMessage.error("复制失败");
  }
};

const copyAllMessages = async () => {
  if (!session.value.messages || session.value.messages.length === 0) {
    ElMessage.warning("没有可复制的内容");
    return;
  }

  const content = session.value.messages
    .map((msg) => {
      const role = msg.role === "user" ? "用户" : "助手";
      return `【${role}】\n${msg.content}\n`;
    })
    .join("\n");

  try {
    await navigator.clipboard.writeText(content);
    ElMessage.success("已复制全部内容");
  } catch {
    ElMessage.error("复制失败");
  }
};

const handleExport = async (format) => {
  try {
    const response = await api.get(`/sessions/${session.value.id}/export`, {
      params: { format },
      responseType: "blob",
    });

    const mimeTypes = {
      markdown: "text/markdown",
      txt: "text/plain",
    };

    const extensions = {
      markdown: "md",
      txt: "txt",
    };

    const blob = new Blob([response], { type: mimeTypes[format] });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${session.value.id || "session"}.${extensions[format]}`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);

    ElMessage.success("导出成功");
  } catch (e) {
    console.error("Failed to export session:", e);
    ElMessage.error("导出失败");
  }
};

const deleteSession = async () => {
  try {
    await ElMessageBox.confirm(
      `确定要删除会话 "${session.value.title}" 吗？<br>此操作不可恢复。`,
      "删除确认",
      {
        confirmButtonText: "确认删除",
        cancelButtonText: "取消",
        type: "warning",
        dangerouslyUseHTMLString: true,
      }
    );

    await api.delete(`/sessions/${session.value.id}`);
    ElMessage.success("删除成功");
    router.push("/sessions");
  } catch (e) {
    if (e !== "cancel") {
      ElMessage.error("删除失败");
    }
  }
};

onMounted(() => {
  fetchSession();
});
</script>

<style scoped>
.session-detail-page {
  height: 100%;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.text-secondary {
  color: var(--text-secondary);
}

.mr-1 {
  margin-right: 4px;
}

.messages-container {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.message-item {
  padding: 16px;
  border-radius: 8px;
}

.user-message {
  background-color: var(--bg-secondary);
}

.assistant-message {
  background-color: var(--bg-card);
  border: 1px solid var(--border-color);
}

.message-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.message-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.user-message .message-avatar {
  background-color: #409eff;
  color: white;
}

.assistant-message .message-avatar {
  background-color: #67c23a;
  color: white;
}

.message-info {
  display: flex;
  align-items: center;
  gap: 8px;
  flex: 1;
}

.message-role {
  font-weight: 600;
  color: var(--text-primary);
}

.message-time {
  font-size: 12px;
  color: var(--text-secondary);
}

.message-actions {
  opacity: 0;
  transition: opacity 0.2s;
}

.message-item:hover .message-actions {
  opacity: 1;
}

.message-content {
  padding-left: 48px;
}

.message-text {
  line-height: 1.6;
  color: var(--text-primary);
  white-space: pre-wrap;
  word-break: break-word;
}

.message-text :deep(code) {
  background-color: var(--bg-secondary);
  padding: 2px 6px;
  border-radius: 4px;
  font-family: monospace;
  font-size: 0.9em;
}

.message-text :deep(pre) {
  background-color: var(--bg-secondary);
  padding: 12px;
  border-radius: 8px;
  overflow-x: auto;
}

.message-text :deep(pre code) {
  background: none;
  padding: 0;
}

.message-text :deep(p) {
  margin: 0 0 8px 0;
}

.message-text :deep(p:last-child) {
  margin-bottom: 0;
}

.message-text :deep(ul),
.message-text :deep(ol) {
  padding-left: 20px;
  margin: 8px 0;
}

.message-text :deep(li) {
  margin: 4px 0;
}
</style>
