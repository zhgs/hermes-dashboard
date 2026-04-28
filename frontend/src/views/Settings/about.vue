<template>
  <div class="about-page">
    <el-card>
      <template #header>
        <span>ℹ️ 关于 Hermes Dashboard</span>
      </template>

      <div class="about-content">
        <div class="logo-section">
          <div class="logo-icon">
            <el-icon :size="80" color="#409EFF"><Cpu /></el-icon>
          </div>
          <h1 class="app-name">Hermes Dashboard</h1>
          <p class="app-version">
            版本 {{ systemInfo.dashboard_version || "1.0.0" }}
          </p>
        </div>

        <el-divider />

        <el-descriptions :column="1" border>
          <el-descriptions-item label="项目说明">
            <p>
              Hermes Dashboard 是一个本地 Web 可视化管理面板，用于管理本地
              Hermes 环境。
            </p>
            <p>
              这是一个前后端分离的应用，提供会话管理、技能管理、配置管理等功能。
            </p>
          </el-descriptions-item>
          <el-descriptions-item label="技术栈">
            <div class="tech-stack">
              <el-tag>Vue 3</el-tag>
              <el-tag>Element Plus</el-tag>
              <el-tag>Pinia</el-tag>
              <el-tag>FastAPI</el-tag>
              <el-tag>Python</el-tag>
              <el-tag>Uvicorn</el-tag>
            </div>
          </el-descriptions-item>
          <el-descriptions-item label="数据目录">
            <code class="data-path">{{
              systemInfo.hermes_root || "~/.hermes"
            }}</code>
          </el-descriptions-item>
        </el-descriptions>

        <el-divider />

        <div class="features">
          <h3>主要功能</h3>
          <el-row :gutter="20">
            <el-col :span="6" v-for="feature in features" :key="feature.name">
              <div class="feature-card">
                <el-icon :size="32" :color="feature.color">
                  <component :is="feature.icon" />
                </el-icon>
                <h4>{{ feature.name }}</h4>
                <p>{{ feature.description }}</p>
              </div>
            </el-col>
          </el-row>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from "vue";
import api from "@/api";

const systemInfo = ref({
  hermes_root: "",
  dashboard_version: "1.0.0",
});

const features = reactive([
  {
    name: "仪表盘",
    icon: "House",
    color: "#409EFF",
    description: "数据统计与快捷入口",
  },
  {
    name: "会话管理",
    icon: "Message",
    color: "#67C23A",
    description: "查看和管理历史会话",
  },
  {
    name: "技能管理",
    icon: "MagicStick",
    color: "#E6A23C",
    description: "创建和编辑技能配置",
  },
  {
    name: "配置管理",
    icon: "Setting",
    color: "#909399",
    description: "编辑和备份配置文件",
  },
]);

const fetchSystemInfo = async () => {
  try {
    const data = await api.get("/system/info");
    systemInfo.value = data;
  } catch (e) {
    console.error("Failed to fetch system info:", e);
  }
};

onMounted(() => {
  fetchSystemInfo();
});
</script>

<style scoped>
.about-content {
  padding: 20px;
}

.logo-section {
  text-align: center;
  padding: 20px 0;
}

.logo-icon {
  margin-bottom: 16px;
}

.app-name {
  margin: 0 0 8px 0;
  font-size: 28px;
  color: var(--text-primary);
}

.app-version {
  margin: 0;
  color: var(--text-secondary);
  font-size: 14px;
}

.data-path {
  background-color: var(--bg-secondary);
  padding: 4px 8px;
  border-radius: 4px;
  font-family: monospace;
  color: #409eff;
}

.tech-stack {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.features h3 {
  margin-bottom: 20px;
  color: var(--text-primary);
}

.feature-card {
  text-align: center;
  padding: 20px;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  transition: all 0.2s;
}

.feature-card:hover {
  border-color: #409eff;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.feature-card h4 {
  margin: 12px 0 8px 0;
  color: var(--text-primary);
}

.feature-card p {
  margin: 0;
  color: var(--text-secondary);
  font-size: 13px;
}
</style>
