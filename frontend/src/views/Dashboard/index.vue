<template>
  <div class="dashboard-page">
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6" v-for="stat in stats" :key="stat.key">
        <el-card
          class="stat-card"
          :style="{ '--stat-color': stat.color }"
          shadow="hover"
        >
          <div class="stat-content">
            <div class="stat-icon">
              <el-icon :size="32"><component :is="stat.icon" /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stat.value }}</div>
              <div class="stat-label">{{ stat.label }}</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="content-row">
      <el-col :span="12">
        <el-card class="storage-card same-height-card">
          <template #header>
            <div class="card-header">
              <span>📁 目录占用</span>
              <span class="total-size"
                >总计: {{ storageInfo.total_size_human || "0 B" }}</span
              >
            </div>
          </template>

          <div class="storage-content">
            <div class="storage-progress">
              <el-progress
                :percentage="storageInfo.disk_used_percent || 0"
                :color="
                  storageInfo.disk_used_percent > 80 ? '#F56C6C' : '#409EFF'
                "
              />
              <div class="disk-info">
                <span>已使用: {{ storageInfo.disk_used_percent || 0 }}%</span>
                <span>可用: {{ storageInfo.disk_free_human || "0 B" }}</span>
              </div>
            </div>

            <div class="subdirs-list">
              <div
                class="subdir-item"
                v-for="dir in storageInfo.subdirs"
                :key="dir.name"
              >
                <div class="subdir-info">
                  <el-icon v-if="dir.name === 'sessions'"><Message /></el-icon>
                  <el-icon v-else-if="dir.name === 'skills'"
                    ><MagicStick
                  /></el-icon>
                  <el-icon v-else-if="dir.name === 'logs'"
                    ><Document
                  /></el-icon>
                  <el-icon v-else><Folder /></el-icon>
                  <span class="dir-name">{{
                    getDirDisplayName(dir.name)
                  }}</span>
                </div>
                <div class="subdir-progress">
                  <el-progress
                    :percentage="dir.percent"
                    :stroke-width="8"
                    :show-text="false"
                  />
                  <span class="dir-size"
                    >{{ dir.size_human }} ({{ dir.percent }}%)</span
                  >
                </div>
              </div>
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="12">
        <div class="right-panel">
          <el-card class="quick-actions-card right-card">
            <template #header>
              <span>⚡ 快捷操作</span>
            </template>

            <div class="quick-actions-grid">
              <el-button
                type="primary"
                class="action-btn"
                @click="$router.push('/sessions')"
              >
                <el-icon class="btn-icon"><Message /></el-icon>
                <span class="btn-text">会话管理</span>
              </el-button>
              <el-button
                type="success"
                class="action-btn"
                @click="$router.push('/skills')"
              >
                <el-icon class="btn-icon"><MagicStick /></el-icon>
                <span class="btn-text">技能管理</span>
              </el-button>
              <el-button
                type="warning"
                class="action-btn"
                @click="goToMainConfig"
              >
                <el-icon class="btn-icon"><Setting /></el-icon>
                <span class="btn-text">编辑配置</span>
              </el-button>
              <el-button
                type="info"
                class="action-btn"
                @click="$router.push('/settings/backup')"
              >
                <el-icon class="btn-icon"><Download /></el-icon>
                <span class="btn-text">目录备份</span>
              </el-button>
            </div>
          </el-card>

          <el-card class="info-card right-card">
            <template #header>
              <span>ℹ️ 系统信息</span>
            </template>

            <div class="info-list">
              <div class="info-item">
                <span class="info-label">数据目录</span>
                <div class="info-value">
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
                </div>
              </div>
              <div class="info-item">
                <span class="info-label">配置文件</span>
                <span class="info-value"
                  >{{ systemInfo.config_count || 0 }} 个</span
                >
              </div>
              <div class="info-item">
                <span class="info-label">版本</span>
                <span class="info-value">{{
                  systemInfo.dashboard_version || "1.0.0"
                }}</span>
              </div>
            </div>
          </el-card>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="recent-row" style="margin-top: 20px">
      <el-col :span="12">
        <el-card class="same-height-card">
          <template #header>
            <div class="card-header">
              <span>📝 最近会话</span>
              <el-button text size="small" @click="$router.push('/sessions')"
                >查看全部</el-button
              >
            </div>
          </template>

          <div class="card-content-wrapper">
            <el-table
              :data="recentSessions"
              v-loading="loading"
              style="width: 100%"
              max-height="300"
            >
              <el-table-column prop="title" label="标题" min-width="180">
                <template #default="{ row }">
                  <div class="session-title" @click="viewSession(row.id)">
                    {{ row.title }}
                  </div>
                </template>
              </el-table-column>
              <el-table-column
                prop="turn_count"
                label="轮次"
                width="70"
                align="center"
              />
              <el-table-column prop="updated_at" label="更新时间" width="150">
                <template #default="{ row }">
                  {{ formatTime(row.updated_at) }}
                </template>
              </el-table-column>
            </el-table>

            <el-empty
              v-if="recentSessions.length === 0 && !loading"
              description="暂无会话记录"
              class="empty-placeholder"
            />
          </div>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card class="same-height-card">
          <template #header>
            <div class="card-header">
              <span>✨ 最近技能</span>
              <el-button text size="small" @click="$router.push('/skills')"
                >查看全部</el-button
              >
            </div>
          </template>

          <div class="card-content-wrapper">
            <div class="skills-list" v-if="recentSkills.length > 0">
              <div
                class="skill-item"
                v-for="skill in recentSkills"
                :key="skill.id"
                @click="viewSkill(skill.id)"
              >
                <div class="skill-header">
                  <span class="skill-name">{{ skill.name }}</span>
                  <el-tag
                    :type="skill.status === 'enabled' ? 'success' : 'info'"
                    size="small"
                  >
                    {{ skill.status === "enabled" ? "启用" : "禁用" }}
                  </el-tag>
                </div>
                <div class="skill-time">{{ formatTime(skill.updated_at) }}</div>
              </div>
            </div>

            <el-empty v-if="recentSkills.length === 0" description="暂无技能" class="empty-placeholder" />
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import { ElMessage } from "element-plus";
import api from "@/api";

const router = useRouter();
const loading = ref(false);
const dashboardStats = ref({});
const storageInfo = ref({});
const systemInfo = ref({});
const recentSessions = ref([]);
const recentSkills = ref([]);

const stats = ref([
  {
    key: "sessions",
    label: "总会话数",
    value: 0,
    icon: "Message",
    color: "#409EFF",
  },
  {
    key: "skills",
    label: "技能总数",
    value: 0,
    icon: "MagicStick",
    color: "#67C23A",
  },
  {
    key: "enabled_skills",
    label: "启用技能",
    value: 0,
    icon: "Checked",
    color: "#E6A23C",
  },
  {
    key: "logs",
    label: "日志文件",
    value: 0,
    icon: "Document",
    color: "#909399",
  },
]);

const getDirDisplayName = (name) => {
  const names = {
    sessions: "会话数据",
    skills: "技能配置",
    logs: "日志文件",
  };
  return names[name] || name;
};

const formatTime = (time) => {
  if (!time) return "-";
  const d = new Date(time);
  return d.toLocaleString("zh-CN", {
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
  });
};

const copyPath = async (path) => {
  try {
    await navigator.clipboard.writeText(path);
    ElMessage.success("已复制到剪贴板");
  } catch {
    ElMessage.error("复制失败");
  }
};

const goToMainConfig = () => {
  router.push({
    path: "/configs/edit",
    query: { filename: "config.yaml" },
  });
};

const viewSession = (id) => {
  router.push(`/sessions/${id}`);
};

const viewSkill = (id) => {
  router.push(`/skills/${id}`);
};

const fetchData = async () => {
  loading.value = true;
  try {
    const [statsData, storageData, systemData, recentData] = await Promise.all([
      api.get("/dashboard/stats"),
      api.get("/dashboard/storage"),
      api.get("/system/info"),
      api.get("/dashboard/recent"),
    ]);

    dashboardStats.value = statsData;
    storageInfo.value = storageData;
    systemInfo.value = systemData;
    recentSessions.value = recentData.recent_sessions || [];
    recentSkills.value = recentData.recent_skills || [];

    stats.value[0].value = statsData.session_count;
    stats.value[1].value = statsData.skill_count;
    stats.value[2].value = statsData.enabled_skill_count;
    stats.value[3].value = statsData.log_count;
  } catch (e) {
    console.error("Failed to fetch dashboard data:", e);
  } finally {
    loading.value = false;
  }
};

onMounted(() => {
  fetchData();
});
</script>

<style scoped>
.dashboard-page {
  padding: 0;
}

.stats-row {
  margin-bottom: 20px;
}

.stat-card {
  cursor: pointer;
  transition: all 0.3s;
}

.stat-card:hover {
  transform: translateY(-2px);
}

.stat-content {
  display: flex;
  align-items: center;
  gap: 16px;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(
    135deg,
    var(--stat-color) 0%,
    var(--stat-color) 88 100%
  );
  color: white;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: var(--text-primary);
}

.stat-label {
  font-size: 14px;
  color: var(--text-secondary);
  margin-top: 4px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.total-size {
  color: var(--text-secondary);
  font-size: 14px;
}

.content-row > .el-col {
  display: flex;
  flex-direction: column;
}

.storage-card {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.storage-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  padding: 10px 0;
  min-height: 180px;
}

.storage-progress {
  margin-bottom: 20px;
}

.disk-info {
  display: flex;
  justify-content: space-between;
  margin-top: 8px;
  font-size: 14px;
  color: var(--text-secondary);
}

.subdirs-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.subdir-item {
  display: flex;
  align-items: center;
  gap: 12px;
}

.subdir-info {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 100px;
  color: var(--text-primary);
}

.dir-name {
  font-size: 14px;
}

.subdir-progress {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 12px;
}

.dir-size {
  font-size: 13px;
  color: var(--text-secondary);
  min-width: 100px;
  text-align: right;
}

.right-panel {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.right-card {
  display: flex;
  flex-direction: column;
}

.right-card :deep(.el-card__body) {
  display: flex;
  flex-direction: column;
}

.quick-actions-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  grid-auto-rows: 56px;
  gap: 10px;
}

.action-btn {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 4px;
  margin: 0;
  padding: 6px;
  box-sizing: border-box;
  border-radius: 6px;
}

.btn-icon {
  font-size: 18px;
  line-height: 1;
}

.btn-text {
  font-size: 12px;
  line-height: 1;
}

.info-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.info-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 2px 0;
}

.info-label {
  color: var(--text-secondary);
  font-size: 13px;
  flex-shrink: 0;
}

.info-value {
  color: var(--text-primary);
  font-size: 13px;
  display: flex;
  align-items: center;
  gap: 6px;
  justify-content: flex-end;
}

.path-text {
  max-width: 120px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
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

.card-content-wrapper {
  min-height: 300px;
  display: flex;
  flex-direction: column;
}

.skills-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  flex: 1;
}

.skill-item {
  padding: 14px 16px;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.skill-item:hover {
  border-color: #409eff;
  background-color: rgba(64, 158, 255, 0.02);
}

.skill-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.skill-name {
  font-weight: 500;
  color: var(--text-primary);
  font-size: 14px;
}

.skill-time {
  font-size: 12px;
  color: var(--text-secondary);
}

.empty-placeholder {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px 0;
}

.same-height-card :deep(.el-card__body) {
  display: flex;
  flex-direction: column;
  height: 100%;
}
</style>
