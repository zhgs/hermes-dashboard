<template>
  <div class="skills-page">
    <div class="page-header">
      <h2>技能管理</h2>
      <el-button type="primary" @click="$router.push('/skills/new')">
        <el-icon><Plus /></el-icon>
        新建技能
      </el-button>
    </div>

    <el-card class="filter-card">
      <el-form :inline="true" :model="filterForm">
        <el-form-item label="搜索">
          <el-input
            v-model="filterForm.keyword"
            placeholder="搜索技能名称或描述..."
            clearable
            @keyup.enter="fetchSkills"
            style="width: 250px"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
        </el-form-item>
        <el-form-item label="状态">
          <el-select
            v-model="filterForm.status"
            placeholder="全部状态"
            clearable
            @change="fetchSkills"
            style="width: 120px"
          >
            <el-option label="启用" value="enabled" />
            <el-option label="禁用" value="disabled" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchSkills">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button @click="resetFilter">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card style="margin-top: 20px">
      <el-table :data="skills" v-loading="loading" stripe style="width: 100%">
        <el-table-column prop="name" label="技能名称" min-width="200">
          <template #default="{ row }">
            <div class="skill-name" @click="editSkill(row.id)">
              {{ row.name }}
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="描述" min-width="250">
          <template #default="{ row }">
            <span class="text-ellipsis">{{ row.description || "-" }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="filepath" label="文件路径" min-width="200">
          <template #default="{ row }">
            <div class="filepath-cell">
              <span class="filepath-text">{{
                formatFilepath(row.filepath)
              }}</span>
              <el-tooltip content="复制路径" placement="top">
                <el-button
                  type="primary"
                  link
                  size="small"
                  :icon="CopyDocument"
                  @click.stop="copyFilepath(row.filepath)"
                  class="copy-btn"
                />
              </el-tooltip>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag
              :type="row.status === 'enabled' ? 'success' : 'info'"
              style="cursor: pointer"
              @click="toggleStatus(row)"
            >
              {{ row.status === "enabled" ? "启用" : "禁用" }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column
          prop="triggers_count"
          label="触发词"
          width="100"
          align="center"
        >
          <template #default="{ row }">
            {{ row.triggers_count || 0 }}
          </template>
        </el-table-column>
        <el-table-column prop="updated_at" label="更新时间" width="170">
          <template #default="{ row }">
            {{ formatTime(row.updated_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="editSkill(row.id)">
              编辑
            </el-button>
            <el-button
              :type="row.status === 'enabled' ? 'warning' : 'success'"
              link
              @click="toggleStatus(row)"
            >
              {{ row.status === "enabled" ? "禁用" : "启用" }}
            </el-button>
            <el-button type="danger" link @click="deleteSkill(row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :page-sizes="[10, 20, 50]"
          :total="pagination.total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="fetchSkills"
          @current-change="fetchSkills"
        />
      </div>

      <el-empty v-if="skills.length === 0 && !loading" description="暂无技能">
        <template #description>
          <p>还没有创建任何技能</p>
          <el-button type="primary" @click="$router.push('/skills/new')">
            新建技能
          </el-button>
        </template>
      </el-empty>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from "vue";
import { useRouter } from "vue-router";
import { ElMessage, ElMessageBox } from "element-plus";
import { CopyDocument } from "@element-plus/icons-vue";
import api from "@/api";

const router = useRouter();
const loading = ref(false);
const skills = ref([]);

const filterForm = reactive({
  keyword: "",
  status: "",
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

const formatFilepath = (filepath) => {
  if (!filepath) return "-";
  const homeDir = "/Users/zhouguangsheng";
  if (filepath.startsWith(homeDir)) {
    return "~" + filepath.substring(homeDir.length);
  }
  return filepath;
};

const copyFilepath = async (filepath) => {
  if (!filepath) return;
  try {
    await navigator.clipboard.writeText(filepath);
    ElMessage.success("路径已复制到剪贴板");
  } catch (e) {
    ElMessage.error("复制失败");
  }
};

const fetchSkills = async () => {
  loading.value = true;
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize,
    };

    if (filterForm.keyword) {
      params.keyword = filterForm.keyword;
    }
    if (filterForm.status) {
      params.status = filterForm.status;
    }

    const data = await api.get("/skills", { params });
    skills.value = data.items || [];
    pagination.total = data.total || 0;
  } catch (e) {
    console.error("Failed to fetch skills:", e);
  } finally {
    loading.value = false;
  }
};

const resetFilter = () => {
  filterForm.keyword = "";
  filterForm.status = "";
  pagination.page = 1;
  fetchSkills();
};

const editSkill = (id) => {
  router.push(`/skills/${id}`);
};

const toggleStatus = async (row) => {
  const newStatus = row.status === "enabled" ? "disabled" : "enabled";
  try {
    await api.patch(`/skills/${row.id}/status`, { status: newStatus });
    ElMessage.success(`已${newStatus === "enabled" ? "启用" : "禁用"}`);
    row.status = newStatus;
  } catch (e) {
    ElMessage.error("操作失败");
  }
};

const deleteSkill = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除技能 "${row.name}" 吗？<br>此操作不可恢复。`,
      "删除确认",
      {
        confirmButtonText: "确认删除",
        cancelButtonText: "取消",
        type: "warning",
        dangerouslyUseHTMLString: true,
      }
    );

    await api.delete(`/skills/${row.id}`);
    ElMessage.success("删除成功");
    fetchSkills();
  } catch (e) {
    if (e !== "cancel") {
      ElMessage.error("删除失败");
    }
  }
};

onMounted(() => {
  fetchSkills();
});
</script>

<style scoped>
.skills-page {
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

.skill-name {
  cursor: pointer;
  color: #409eff;
}

.skill-name:hover {
  text-decoration: underline;
}

.text-ellipsis {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  text-overflow: ellipsis;
  color: var(--text-secondary);
}

.pagination-wrapper {
  display: flex;
  justify-content: flex-end;
  margin-top: 20px;
}

.filepath-cell {
  display: flex;
  align-items: center;
  gap: 8px;
}

.filepath-text {
  font-size: 12px;
  color: var(--text-secondary);
  font-family: "Menlo", "Monaco", "Courier New", monospace;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 150px;
}

.copy-btn {
  padding: 2px 6px;
  margin: 0;
}
</style>
