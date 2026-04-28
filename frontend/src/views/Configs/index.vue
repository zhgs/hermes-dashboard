<template>
  <div class="configs-page">
    <div class="page-header">
      <h2>配置管理</h2>
    </div>

    <el-card class="filter-card">
      <el-form :inline="true" :model="filterForm">
        <el-form-item label="搜索">
          <el-input
            v-model="filterForm.keyword"
            placeholder="搜索配置文件名..."
            clearable
            @keyup.enter="fetchConfigs"
            style="width: 250px"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
        </el-form-item>
        <el-form-item label="类型">
          <el-select
            v-model="filterForm.type"
            placeholder="全部类型"
            clearable
            @change="fetchConfigs"
            style="width: 120px"
          >
            <el-option label="YAML" value="yaml" />
            <el-option label="JSON" value="json" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchConfigs">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card style="margin-top: 20px" v-loading="loading">
      <template v-if="configs.length > 0">
        <div class="config-section" v-if="mainConfig">
          <div class="section-title">
            <el-icon><Star /></el-icon>
            <span>主配置</span>
          </div>
          <div class="config-item main-config" @click="editConfig(mainConfig)">
            <div class="config-info">
              <div class="config-name">
                <el-icon color="#E6A23C"><Document /></el-icon>
                <span>{{ mainConfig.filename }}</span>
              </div>
              <div class="config-meta">
                <el-tag size="small" type="warning">主配置</el-tag>
                <el-tag size="small">{{
                  mainConfig.type.toUpperCase()
                }}</el-tag>
                <span class="config-path">路径: {{ mainConfig.path }}</span>
              </div>
            </div>
            <div class="config-stats">
              <span>{{ mainConfig.size_human }}</span>
              <span class="config-time">{{
                formatTime(mainConfig.modified_at)
              }}</span>
            </div>
          </div>
        </div>

        <div class="config-section" v-if="otherConfigs.length > 0">
          <div class="section-title">
            <el-icon><FolderOpened /></el-icon>
            <span>其他配置</span>
          </div>
          <div
            class="config-item"
            v-for="config in otherConfigs"
            :key="config.path"
            @click="editConfig(config)"
          >
            <div class="config-info">
              <div class="config-name">
                <el-icon><Document /></el-icon>
                <span>{{ config.filename }}</span>
              </div>
              <div class="config-meta">
                <el-tag size="small">{{ config.type.toUpperCase() }}</el-tag>
                <span class="config-path">路径: {{ config.path }}</span>
              </div>
            </div>
            <div class="config-stats">
              <span>{{ config.size_human }}</span>
              <span class="config-time">{{
                formatTime(config.modified_at)
              }}</span>
            </div>
          </div>
        </div>
      </template>

      <el-empty v-else description="暂无配置文件" />
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from "vue";
import { useRouter } from "vue-router";
import { ElMessage } from "element-plus";
import api from "@/api";

const router = useRouter();
const loading = ref(false);
const configs = ref([]);

const filterForm = reactive({
  keyword: "",
  type: "",
});

const mainConfig = computed(() => {
  return configs.value.find((c) => c.is_main);
});

const otherConfigs = computed(() => {
  return configs.value.filter((c) => !c.is_main);
});

const formatTime = (time) => {
  if (!time) return "-";
  const d = new Date(time);
  return d.toLocaleString("zh-CN");
};

const fetchConfigs = async () => {
  loading.value = true;
  try {
    const params = {};
    if (filterForm.keyword) {
      params.keyword = filterForm.keyword;
    }
    if (filterForm.type) {
      params.type = filterForm.type;
    }

    const data = await api.get("/configs", { params });
    configs.value = data.items || [];
  } catch (e) {
    console.error("Failed to fetch configs:", e);
  } finally {
    loading.value = false;
  }
};

const editConfig = (config) => {
  router.push({
    path: "/configs/edit",
    query: { filename: config.path },
  });
};

onMounted(() => {
  fetchConfigs();
});
</script>

<style scoped>
.configs-page {
  height: 100%;
}

.page-header {
  margin-bottom: 20px;
}

.page-header h2 {
  margin: 0;
  color: var(--text-primary);
}

.filter-card {
  margin-bottom: 20px;
}

.config-section {
  margin-bottom: 20px;
}

.section-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: 12px;
  padding-left: 4px;
}

.config-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
  margin-bottom: 12px;
}

.config-item:hover {
  border-color: #409eff;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.main-config {
  border-color: #e6a23c;
  background-color: rgba(230, 162, 60, 0.05);
}

.main-config:hover {
  border-color: #e6a23c;
  box-shadow: 0 2px 12px 0 rgba(230, 162, 60, 0.2);
}

.config-info {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.config-name {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 16px;
  font-weight: 500;
  color: var(--text-primary);
}

.config-meta {
  display: flex;
  align-items: center;
  gap: 12px;
}

.config-path {
  font-size: 13px;
  color: var(--text-secondary);
}

.config-stats {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 4px;
  color: var(--text-secondary);
  font-size: 13px;
}

.config-time {
  font-size: 12px;
}
</style>
