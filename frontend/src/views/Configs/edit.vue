<template>
  <div class="config-edit-page">
    <div class="page-header">
      <el-button text @click="$router.back()">
        <el-icon><ArrowLeft /></el-icon>
        返回列表
      </el-button>
      <div class="header-info">
        <el-tag v-if="config.is_main" type="warning">主配置</el-tag>
        <span class="filename">{{ config.filename }}</span>
      </div>
      <div class="header-actions">
        <el-button type="primary" @click="saveConfig" :loading="saving">
          <el-icon><Check /></el-icon>
          保存
        </el-button>
      </div>
    </div>

    <el-card v-loading="loading" class="editor-card">
      <template #header>
        <div class="card-header">
          <div class="file-info">
            <span>路径: {{ config.path || "-" }}</span>
            <el-tag size="small">{{
              config.type?.toUpperCase() || "YAML"
            }}</el-tag>
          </div>
          <div class="editor-actions">
            <el-button size="small" @click="validateContent">
              <el-icon><Check /></el-icon>
              语法校验
            </el-button>
            <el-button size="small" @click="formatContent">
              <el-icon><MagicStick /></el-icon>
              格式化
            </el-button>
            <el-button size="small" @click="showBackups = true">
              <el-icon><Time /></el-icon>
              备份历史 ({{ config.backup_count || 0 }})
            </el-button>
          </div>
        </div>
      </template>

      <div class="editor-wrapper">
        <textarea
          v-model="content"
          class="code-editor"
          spellcheck="false"
          placeholder="在此输入配置内容..."
          @input="onContentChange"
        ></textarea>
      </div>

      <div class="validation-result" v-if="validationResult">
        <el-alert
          :title="validationResult.valid ? '语法正确' : '语法错误'"
          :type="validationResult.valid ? 'success' : 'error'"
          :closable="false"
          show-icon
        >
          <template v-if="validationResult.errors.length > 0">
            <div
              v-for="(error, index) in validationResult.errors"
              :key="index"
              class="error-item"
            >
              <el-tag type="danger" size="small">错误</el-tag>
              <span v-if="error.line">第 {{ error.line }} 行: </span>
              <span>{{ error.message }}</span>
            </div>
          </template>
          <template v-if="validationResult.warnings.length > 0">
            <div
              v-for="(warning, index) in validationResult.warnings"
              :key="index"
              class="warning-item"
            >
              <el-tag type="warning" size="small">警告</el-tag>
              <span>{{ warning.message }}</span>
            </div>
          </template>
        </el-alert>
      </div>
    </el-card>

    <el-dialog
      v-model="showBackups"
      title="备份历史"
      width="700px"
      destroy-on-close
    >
      <el-table :data="backups" v-loading="backupsLoading" style="width: 100%">
        <el-table-column prop="filename" label="备份文件" min-width="200" />
        <el-table-column prop="size_human" label="大小" width="100" />
        <el-table-column prop="created_at" label="时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button
              type="primary"
              link
              size="small"
              @click="viewBackup(row)"
            >
              查看
            </el-button>
            <el-button
              type="success"
              link
              size="small"
              @click="restoreBackup(row)"
            >
              还原
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-empty
        v-if="backups.length === 0 && !backupsLoading"
        description="暂无备份记录"
      />
    </el-dialog>

    <el-dialog
      v-model="showBackupContent"
      title="备份内容"
      width="800px"
      destroy-on-close
    >
      <div class="backup-content-wrapper">
        <pre class="backup-content">{{ backupContent }}</pre>
      </div>
      <template #footer>
        <el-button @click="showBackupContent = false">关闭</el-button>
        <el-button type="primary" @click="applyBackupContent">
          使用此版本
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, watch, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import { ElMessage, ElMessageBox } from "element-plus";
import api from "@/api";

const route = useRoute();
const router = useRouter();

const loading = ref(false);
const saving = ref(false);
const content = ref("");
const originalContent = ref("");
const validationResult = ref(null);
const showBackups = ref(false);
const showBackupContent = ref(false);
const backupsLoading = ref(false);
const backups = ref([]);
const backupContent = ref("");
const selectedBackup = ref(null);

const config = reactive({
  filename: "",
  path: "",
  type: "yaml",
  is_main: false,
  backup_count: 0,
});

const hasUnsavedChanges = ref(false);

const formatTime = (time) => {
  if (!time) return "-";
  const d = new Date(time);
  return d.toLocaleString("zh-CN");
};

const onContentChange = () => {
  hasUnsavedChanges.value = content.value !== originalContent.value;
  validationResult.value = null;
};

const fetchConfig = async () => {
  const filename = route.query.filename;
  if (!filename) {
    ElMessage.error("缺少文件名参数");
    router.push("/configs");
    return;
  }

  loading.value = true;
  try {
    const data = await api.get(`/configs/${encodeURIComponent(filename)}`);
    config.filename = data.filename;
    config.path = data.path;
    config.type = data.type;
    config.is_main = data.is_main;
    config.backup_count = data.backup_count;

    content.value = data.content || "";
    originalContent.value = data.content || "";
    hasUnsavedChanges.value = false;
  } catch (e) {
    console.error("Failed to fetch config:", e);
    ElMessage.error("获取配置失败");
  } finally {
    loading.value = false;
  }
};

const validateContent = async () => {
  try {
    const data = await api.post(
      `/configs/${encodeURIComponent(config.path)}/validate`,
      {
        content: content.value,
        type: config.type,
      }
    );
    validationResult.value = data;

    if (data.valid) {
      ElMessage.success("语法正确");
    } else {
      ElMessage.error("存在语法错误");
    }
  } catch (e) {
    ElMessage.error("校验失败");
  }
};

const formatContent = async () => {
  try {
    const data = await api.post(
      `/configs/${encodeURIComponent(config.path)}/format`,
      {
        content: content.value,
        type: config.type,
      }
    );
    content.value = data.formatted;
    ElMessage.success("格式化完成");
  } catch (e) {
    ElMessage.error("格式化失败");
  }
};

const saveConfig = async () => {
  saving.value = true;
  try {
    await api.put(`/configs/${encodeURIComponent(config.path)}`, {
      content: content.value,
      create_backup: true,
    });

    originalContent.value = content.value;
    hasUnsavedChanges.value = false;
    ElMessage.success("保存成功");
  } catch (e) {
    ElMessage.error("保存失败");
  } finally {
    saving.value = false;
  }
};

const fetchBackups = async () => {
  if (!config.path) return;

  backupsLoading.value = true;
  try {
    const data = await api.get(
      `/configs/${encodeURIComponent(config.path)}/backups`
    );
    backups.value = data.backups || [];
  } catch (e) {
    console.error("Failed to fetch backups:", e);
  } finally {
    backupsLoading.value = false;
  }
};

const viewBackup = async (backup) => {
  try {
    const data = await api.get(
      `/configs/${encodeURIComponent(config.path)}/backups/${backup.id}`
    );
    backupContent.value = data.content;
    selectedBackup.value = backup;
    showBackupContent.value = true;
  } catch (e) {
    ElMessage.error("获取备份内容失败");
  }
};

const restoreBackup = async (backup) => {
  try {
    await ElMessageBox.confirm(
      `确定要还原到备份 "${backup.filename}" 吗？<br>当前版本将自动备份。`,
      "还原确认",
      {
        confirmButtonText: "确认还原",
        cancelButtonText: "取消",
        type: "warning",
        dangerouslyUseHTMLString: true,
      }
    );

    await api.post(
      `/configs/${encodeURIComponent(config.path)}/backups/${backup.id}/restore`
    );
    ElMessage.success("还原成功");
    showBackups.value = false;
    fetchConfig();
  } catch (e) {
    if (e !== "cancel") {
      ElMessage.error("还原失败");
    }
  }
};

const applyBackupContent = () => {
  content.value = backupContent.value;
  showBackupContent.value = false;
  hasUnsavedChanges.value = true;
  ElMessage.success("已加载备份内容，请点击保存确认");
};

watch(showBackups, (val) => {
  if (val) {
    fetchBackups();
  }
});

onMounted(() => {
  fetchConfig();
});
</script>

<style scoped>
.config-edit-page {
  height: 100%;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.header-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.filename {
  font-size: 16px;
  font-weight: 500;
  color: var(--text-primary);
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

.file-info {
  display: flex;
  align-items: center;
  gap: 12px;
  color: var(--text-secondary);
  font-size: 14px;
}

.editor-actions {
  display: flex;
  gap: 8px;
}

.editor-wrapper {
  padding: 10px 0;
}

.code-editor {
  width: 100%;
  min-height: 500px;
  padding: 16px;
  font-family: "Menlo", "Monaco", "Courier New", monospace;
  font-size: 14px;
  line-height: 1.6;
  border: 1px solid var(--border-color);
  border-radius: 4px;
  resize: vertical;
  background-color: var(--bg-card);
  color: var(--text-primary);
  white-space: pre;
  tab-size: 2;
}

.code-editor:focus {
  outline: none;
  border-color: #409eff;
}

.validation-result {
  margin-top: 16px;
}

.error-item,
.warning-item {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 8px;
}

.backup-content-wrapper {
  max-height: 400px;
  overflow: auto;
}

.backup-content {
  margin: 0;
  padding: 16px;
  background-color: var(--bg-secondary);
  border-radius: 4px;
  font-family: "Menlo", "Monaco", "Courier New", monospace;
  font-size: 13px;
  line-height: 1.5;
  white-space: pre-wrap;
  word-break: break-all;
  color: var(--text-primary);
}
</style>
