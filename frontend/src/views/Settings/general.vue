<template>
  <div class="general-settings">
    <el-card>
      <template #header>
        <span>⚙️ 通用设置</span>
      </template>

      <el-descriptions :column="1" border>
        <el-descriptions-item label="数据目录">
          <div class="path-display">
            <el-text class="path-text">{{
              systemInfo.hermes_root || "-"
            }}</el-text>
            <el-button
              text
              size="small"
              @click="copyPath(systemInfo.hermes_root)"
            >
              <el-icon><CopyDocument /></el-icon>
            </el-button>
            <el-button text size="small" @click="openInFinder">
              <el-icon><FolderOpened /></el-icon>
              在Finder中打开
            </el-button>
          </div>
        </el-descriptions-item>
        <el-descriptions-item label="版本">
          {{ systemInfo.dashboard_version || "1.0.0" }}
        </el-descriptions-item>
        <el-descriptions-item label="配置文件数">
          {{ systemInfo.config_count || 0 }} 个
        </el-descriptions-item>
      </el-descriptions>
    </el-card>

    <el-card style="margin-top: 20px">
      <template #header>
        <span>🎨 主题设置</span>
      </template>

      <el-form label-width="100px">
        <el-form-item label="当前主题">
          <el-radio-group
            v-model="themeStore.theme"
            @change="handleThemeChange"
          >
            <el-radio value="light">
              <div class="theme-option">
                <el-icon><Sunny /></el-icon>
                <span>亮色主题</span>
              </div>
            </el-radio>
            <el-radio value="dark">
              <div class="theme-option">
                <el-icon><Moon /></el-icon>
                <span>暗色主题</span>
              </div>
            </el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card style="margin-top: 20px">
      <template #header>
        <span>📊 目录统计</span>
      </template>

      <el-row :gutter="20">
        <el-col :span="8" v-for="dir in systemInfo.directories" :key="dir.name">
          <el-card shadow="hover">
            <div class="stat-card">
              <div
                class="stat-icon"
                :style="{ background: getDirColor(dir.name) }"
              >
                <el-icon v-if="dir.name === 'sessions'"><Message /></el-icon>
                <el-icon v-else-if="dir.name === 'skills'"
                  ><MagicStick
                /></el-icon>
                <el-icon v-else-if="dir.name === 'logs'"><Document /></el-icon>
                <el-icon v-else><Folder /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-name">{{ getDirDisplayName(dir.name) }}</div>
                <div class="stat-size">{{ dir.size_human }}</div>
                <div class="stat-percent">{{ dir.percent }}%</div>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { ElMessage } from "element-plus";
import { useThemeStore } from "@/stores/theme";
import api from "@/api";

const themeStore = useThemeStore();
const systemInfo = ref({
  hermes_root: "",
  dashboard_version: "1.0.0",
  config_count: 0,
  directories: [],
});

const getDirDisplayName = (name) => {
  const names = {
    sessions: "会话数据",
    skills: "技能配置",
    logs: "日志文件",
  };
  return names[name] || name;
};

const getDirColor = (name) => {
  const colors = {
    sessions: "#409EFF",
    skills: "#67C23A",
    logs: "#909399",
  };
  return colors[name] || "#409EFF";
};

const copyPath = async (path) => {
  try {
    await navigator.clipboard.writeText(path);
    ElMessage.success("已复制到剪贴板");
  } catch {
    ElMessage.error("复制失败");
  }
};

const openInFinder = async () => {
  try {
    await api.post("/system/open-finder", {
      path: systemInfo.value.hermes_root,
    });
    ElMessage.success("已打开Finder");
  } catch {
    ElMessage.info("请手动打开目录: " + systemInfo.value.hermes_root);
  }
};

const handleThemeChange = (val) => {
  themeStore.setTheme(val);
};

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
.path-display {
  display: flex;
  align-items: center;
  gap: 8px;
}

.path-text {
  max-width: 400px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-family: monospace;
}

.theme-option {
  display: flex;
  align-items: center;
  gap: 8px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 16px;
}

.stat-icon {
  width: 50px;
  height: 50px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 24px;
}

.stat-info {
  flex: 1;
}

.stat-name {
  font-size: 14px;
  color: var(--text-secondary);
}

.stat-size {
  font-size: 18px;
  font-weight: bold;
  color: var(--text-primary);
  margin-top: 4px;
}

.stat-percent {
  font-size: 12px;
  color: var(--text-secondary);
}
</style>
