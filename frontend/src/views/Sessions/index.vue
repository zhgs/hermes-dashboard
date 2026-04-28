<template>
  <div class="sessions-page">
    <div class="page-header">
      <h2>会话管理</h2>
    </div>

    <el-card class="filter-card">
      <el-form :inline="true" :model="filterForm">
        <el-form-item label="搜索">
          <el-input
            v-model="filterForm.keyword"
            placeholder="搜索会话标题或内容..."
            clearable
            @keyup.enter="fetchSessions"
            style="width: 250px"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
        </el-form-item>
        <el-form-item label="模型">
          <el-select
            v-model="filterForm.model"
            placeholder="全部模型"
            clearable
            @change="fetchSessions"
            style="width: 150px"
          >
            <el-option v-for="m in modelList" :key="m" :label="m" :value="m" />
          </el-select>
        </el-form-item>
        <el-form-item label="时间">
          <el-select
            v-model="filterForm.timeRange"
            placeholder="全部时间"
            @change="fetchSessions"
            style="width: 120px"
          >
            <el-option label="今天" value="today" />
            <el-option label="昨天" value="yesterday" />
            <el-option label="最近7天" value="week" />
            <el-option label="最近30天" value="month" />
            <el-option label="全部" value="" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchSessions">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button @click="resetFilter">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card style="margin-top: 20px">
      <el-table :data="sessions" v-loading="loading" stripe style="width: 100%">
        <el-table-column prop="title" label="会话标题" min-width="280">
          <template #default="{ row }">
            <div class="session-title" @click="viewSession(row.id)">
              {{ row.title }}
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="model" label="模型" width="140">
          <template #default="{ row }">
            <el-tag size="small">{{ row.model }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="skills" label="关联技能" width="160">
          <template #default="{ row }">
            <template v-if="row.skills && row.skills.length > 0">
              <el-tag
                v-for="(skill, index) in row.skills.slice(0, 2)"
                :key="skill"
                size="small"
                type="info"
                class="mr-1"
              >
                {{ skill }}
              </el-tag>
              <el-tag v-if="row.skills.length > 2" size="small" type="info">
                +{{ row.skills.length - 2 }}
              </el-tag>
            </template>
            <span v-else class="text-secondary">-</span>
          </template>
        </el-table-column>
        <el-table-column
          prop="turn_count"
          label="轮次"
          width="80"
          align="center"
        />
        <el-table-column prop="updated_at" label="更新时间" width="170">
          <template #default="{ row }">
            {{ formatTime(row.updated_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="viewSession(row.id)">
              查看
            </el-button>
            <el-button type="primary" link @click="exportSession(row)">
              导出
            </el-button>
            <el-button type="danger" link @click="deleteSession(row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="pagination.total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="fetchSessions"
          @current-change="fetchSessions"
        />
      </div>

      <el-empty
        v-if="sessions.length === 0 && !loading"
        description="暂无会话记录"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from "vue";
import { useRouter } from "vue-router";
import { ElMessage, ElMessageBox } from "element-plus";
import api from "@/api";

const router = useRouter();
const loading = ref(false);
const sessions = ref([]);
const modelList = ref([]);

const filterForm = reactive({
  keyword: "",
  model: "",
  timeRange: "",
});

const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0,
});

const formatTime = (time) => {
  if (!time) return "-";
  const d = new Date(time);
  return d.toLocaleString("zh-CN");
};

const fetchModelList = async () => {
  try {
    const data = await api.get("/sessions/models");
    modelList.value = data.models || [];
  } catch (e) {
    console.error("Failed to fetch model list:", e);
  }
};

const fetchSessions = async () => {
  loading.value = true;
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize,
    };

    if (filterForm.keyword) {
      params.keyword = filterForm.keyword;
    }
    if (filterForm.model) {
      params.model = filterForm.model;
    }

    const data = await api.get("/sessions", { params });
    sessions.value = data.items || [];
    pagination.total = data.total || 0;
  } catch (e) {
    console.error("Failed to fetch sessions:", e);
  } finally {
    loading.value = false;
  }
};

const resetFilter = () => {
  filterForm.keyword = "";
  filterForm.model = "";
  filterForm.timeRange = "";
  pagination.page = 1;
  fetchSessions();
};

const viewSession = (id) => {
  router.push(`/sessions/${id}`);
};

const exportSession = async (row) => {
  try {
    const response = await api.get(`/sessions/${row.id}/export`, {
      params: { format: "markdown" },
      responseType: "blob",
    });

    const blob = new Blob([response], { type: "text/markdown" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${row.id || "session"}.md`;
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

const deleteSession = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除会话 "${row.title}" 吗？<br>此操作不可恢复。`,
      "删除确认",
      {
        confirmButtonText: "确认删除",
        cancelButtonText: "取消",
        type: "warning",
        dangerouslyUseHTMLString: true,
      }
    );

    await api.delete(`/sessions/${row.id}`);
    ElMessage.success("删除成功");
    fetchSessions();
  } catch (e) {
    if (e !== "cancel") {
      ElMessage.error("删除失败");
    }
  }
};

onMounted(() => {
  fetchModelList();
  fetchSessions();
});
</script>

<style scoped>
.sessions-page {
  height: 100%;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.page-header h2 {
  margin: 0;
  color: var(--text-primary);
}

.filter-card {
  margin-bottom: 20px;
}

.session-title {
  cursor: pointer;
  color: #409eff;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.session-title:hover {
  text-decoration: underline;
}

.pagination-wrapper {
  display: flex;
  justify-content: flex-end;
  margin-top: 20px;
}

.text-secondary {
  color: var(--text-secondary);
}

.mr-1 {
  margin-right: 4px;
}
</style>
