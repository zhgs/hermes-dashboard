<template>
  <div class="backup-settings">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>💾 完整目录备份</span>
          <el-button type="primary" @click="createBackup" :loading="creating">
            <el-icon><Plus /></el-icon>
            立即备份
          </el-button>
        </div>
      </template>

      <el-alert
        title="备份说明"
        type="info"
        :closable="false"
        show-icon
        style="margin-bottom: 20px"
      >
        <template #default>
          <p>
            点击"立即备份"按钮将备份整个 .hermes
            目录，包括会话数据、技能配置、配置文件和日志。
          </p>
          <p>
            备份文件将保存到: <code>{{ backupPath }}</code>
          </p>
        </template>
      </el-alert>

      <el-table :data="backups" v-loading="loading" stripe style="width: 100%">
        <el-table-column prop="filename" label="备份文件" min-width="300" />
        <el-table-column prop="size_human" label="大小" width="100" />
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="restoreBackup(row)">
              恢复
            </el-button>
            <el-button type="success" link @click="downloadBackup(row)">
              下载
            </el-button>
            <el-button type="danger" link @click="deleteBackup(row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-empty
        v-if="backups.length === 0 && !loading"
        description="暂无备份记录"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import api from "@/api";

const loading = ref(false);
const creating = ref(false);
const backups = ref([]);

const backupPath = computed(() => {
  return "~/.hermes/backups/full/";
});

const formatTime = (time) => {
  if (!time) return "-";
  const d = new Date(time);
  return d.toLocaleString("zh-CN");
};

const fetchBackups = async () => {
  loading.value = true;
  try {
    const data = await api.get("/system/backups");
    backups.value = data.backups || [];
  } catch (e) {
    console.error("Failed to fetch backups:", e);
  } finally {
    loading.value = false;
  }
};

const createBackup = async () => {
  try {
    await ElMessageBox.confirm(
      "确定要创建完整目录备份吗？<br>这可能需要一些时间，取决于目录大小。",
      "创建备份",
      {
        confirmButtonText: "确认创建",
        cancelButtonText: "取消",
        type: "info",
        dangerouslyUseHTMLString: true,
      }
    );

    creating.value = true;
    const data = await api.post("/system/backup");
    ElMessage.success("备份创建成功");
    fetchBackups();
  } catch (e) {
    if (e !== "cancel") {
      ElMessage.error("创建备份失败");
    }
  } finally {
    creating.value = false;
  }
};

const restoreBackup = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要恢复到备份 "${row.filename}" 吗？<br>当前数据将被覆盖，但会先备份当前状态。`,
      "恢复备份",
      {
        confirmButtonText: "确认恢复",
        cancelButtonText: "取消",
        type: "warning",
        dangerouslyUseHTMLString: true,
      }
    );

    await api.post(`/system/backups/${row.id}/restore`);
    ElMessage.success("恢复成功，请刷新页面");
  } catch (e) {
    if (e !== "cancel") {
      ElMessage.error("恢复失败");
    }
  }
};

const downloadBackup = async (row) => {
  try {
    const response = await api.get(`/system/download/backup/${row.id}`, {
      responseType: "blob",
    });

    const blob = new Blob([response], { type: "application/gzip" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = row.filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);

    ElMessage.success("开始下载");
  } catch (e) {
    ElMessage.error("下载失败");
  }
};

const deleteBackup = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除备份 "${row.filename}" 吗？<br>此操作不可恢复。`,
      "删除备份",
      {
        confirmButtonText: "确认删除",
        cancelButtonText: "取消",
        type: "warning",
        dangerouslyUseHTMLString: true,
      }
    );

    await api.delete(`/system/backups/${row.id}`);
    ElMessage.success("删除成功");
    fetchBackups();
  } catch (e) {
    if (e !== "cancel") {
      ElMessage.error("删除失败");
    }
  }
};

onMounted(() => {
  fetchBackups();
});
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
