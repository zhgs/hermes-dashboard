<template>
  <div class="logs-settings">
    <el-card>
      <template #header>
        <span>📋 日志文件列表</span>
      </template>

      <el-table
        :data="logFiles"
        v-loading="loading"
        stripe
        style="width: 100%"
        @row-click="viewLog"
        :row-class-name="getRowClassName"
      >
        <el-table-column prop="filename" label="文件名" min-width="250">
          <template #default="{ row }">
            <span class="log-filename">{{ row.filename }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="size_human" label="大小" width="100" />
        <el-table-column label="错误/警告" width="120">
          <template #default="{ row }">
            <el-tag v-if="row.error_count > 0" type="danger" size="small">
              {{ row.error_count }} 错误
            </el-tag>
            <el-tag v-else-if="row.warn_count > 0" type="warning" size="small">
              {{ row.warn_count }} 警告
            </el-tag>
            <span v-else class="text-secondary">无</span>
          </template>
        </el-table-column>
        <el-table-column prop="modified_at" label="修改时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.modified_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click.stop="viewLog(row)">
              查看
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-empty
        v-if="logFiles.length === 0 && !loading"
        description="暂无日志文件"
      />
    </el-card>

    <el-dialog
      v-model="showLogViewer"
      :title="currentLogFile?.filename"
      width="80%"
      top="5vh"
      destroy-on-close
    >
      <div class="log-viewer">
        <div class="log-filter">
          <el-form :inline="true" size="small">
            <el-form-item label="搜索">
              <el-input
                v-model="filterForm.keyword"
                placeholder="搜索日志内容..."
                clearable
                @keyup.enter="fetchLogContent"
                style="width: 200px"
              />
            </el-form-item>
            <el-form-item label="级别">
              <el-select
                v-model="filterForm.level"
                placeholder="全部级别"
                clearable
                @change="fetchLogContent"
                style="width: 120px"
              >
                <el-option label="INFO" value="INFO" />
                <el-option label="WARN" value="WARN" />
                <el-option label="ERROR" value="ERROR" />
              </el-select>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="fetchLogContent">
                <el-icon><Search /></el-icon>
                搜索
              </el-button>
            </el-form-item>
          </el-form>
        </div>

        <div class="log-content" v-loading="logLoading">
          <div
            class="log-line"
            :class="'level-' + line.level.toLowerCase()"
            v-for="line in logLines"
            :key="line.line_number"
          >
            <span class="line-num">{{ line.line_number }}</span>
            <span class="line-time">{{ line.timestamp }}</span>
            <el-tag
              :type="getLogLevelType(line.level)"
              size="small"
              class="line-level"
            >
              {{ line.level }}
            </el-tag>
            <span class="line-message">{{ line.message }}</span>
          </div>
          <el-empty
            v-if="logLines.length === 0 && !logLoading"
            description="暂无日志内容"
          />
        </div>

        <div class="log-pagination">
          <el-pagination
            v-model:current-page="pagination.page"
            v-model:page-size="pagination.pageSize"
            :page-sizes="[50, 100, 200]"
            :total="pagination.total"
            layout="total, sizes, prev, pager, next, jumper"
            @size-change="fetchLogContent"
            @current-change="fetchLogContent"
          />
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from "vue";
import { ElMessage } from "element-plus";
import api from "@/api";

const loading = ref(false);
const logFiles = ref([]);
const showLogViewer = ref(false);
const currentLogFile = ref(null);
const logLoading = ref(false);
const logLines = ref([]);

const filterForm = reactive({
  keyword: "",
  level: "",
});

const pagination = reactive({
  page: 1,
  pageSize: 100,
  total: 0,
});

const formatTime = (time) => {
  if (!time) return "-";
  const d = new Date(time);
  return d.toLocaleString("zh-CN");
};

const getRowClassName = ({ row }) => {
  if (row.error_count > 0) return "has-errors";
  if (row.warn_count > 0) return "has-warnings";
  return "";
};

const getLogLevelType = (level) => {
  const types = {
    ERROR: "danger",
    WARN: "warning",
    INFO: "info",
  };
  return types[level] || "info";
};

const fetchLogFiles = async () => {
  loading.value = true;
  try {
    const data = await api.get("/system/logs");
    logFiles.value = data.logs || [];
  } catch (e) {
    console.error("Failed to fetch log files:", e);
  } finally {
    loading.value = false;
  }
};

const viewLog = (row) => {
  currentLogFile.value = row;
  pagination.page = 1;
  filterForm.keyword = "";
  filterForm.level = "";
  showLogViewer.value = true;
  fetchLogContent();
};

const fetchLogContent = async () => {
  if (!currentLogFile.value) return;

  logLoading.value = true;
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize,
    };

    if (filterForm.keyword) {
      params.keyword = filterForm.keyword;
    }
    if (filterForm.level) {
      params.level = filterForm.level;
    }

    const data = await api.get(
      `/system/logs/${encodeURIComponent(currentLogFile.value.filename)}`,
      { params }
    );
    logLines.value = data.lines || [];
    pagination.total = data.total_lines || 0;
  } catch (e) {
    console.error("Failed to fetch log content:", e);
    ElMessage.error("获取日志内容失败");
  } finally {
    logLoading.value = false;
  }
};

onMounted(() => {
  fetchLogFiles();
});
</script>

<style scoped>
.log-filename {
  font-family: monospace;
  cursor: pointer;
}

:deep(.has-errors) {
  background-color: rgba(245, 108, 108, 0.1) !important;
}

:deep(.has-warnings) {
  background-color: rgba(230, 162, 60, 0.1) !important;
}

.text-secondary {
  color: var(--text-secondary);
}

.log-viewer {
  display: flex;
  flex-direction: column;
  height: 70vh;
}

.log-filter {
  padding: 10px 0;
  border-bottom: 1px solid var(--border-color);
}

.log-content {
  flex: 1;
  overflow-y: auto;
  padding: 10px 0;
  font-family: "Menlo", "Monaco", "Courier New", monospace;
  font-size: 13px;
}

.log-line {
  display: flex;
  align-items: flex-start;
  padding: 4px 8px;
  border-bottom: 1px solid var(--border-color);
  line-height: 1.5;
}

.log-line:hover {
  background-color: var(--bg-secondary);
}

.line-num {
  width: 50px;
  color: var(--text-secondary);
  text-align: right;
  padding-right: 10px;
  user-select: none;
}

.line-time {
  width: 180px;
  color: var(--text-secondary);
  padding-right: 10px;
}

.line-level {
  margin-right: 10px;
  min-width: 50px;
  text-align: center;
}

.line-message {
  flex: 1;
  word-break: break-all;
}

.level-error {
  background-color: rgba(245, 108, 108, 0.15);
}

.level-warn {
  background-color: rgba(230, 162, 60, 0.15);
}

.log-pagination {
  padding: 10px 0 0 0;
  border-top: 1px solid var(--border-color);
  display: flex;
  justify-content: flex-end;
}
</style>
