<template>
  <el-config-provider :locale="zhCn">
    <div class="app-container" :class="{ 'dark-theme': isDark }">
      <el-container class="main-container">
        <el-aside width="200px" class="sidebar">
          <div class="logo">
            <el-icon size="28" color="#409EFF"><Cpu /></el-icon>
            <span class="logo-text">Hermes</span>
          </div>

          <el-menu
            :default-active="activeMenu"
            router
            background-color="transparent"
            text-color="var(--text-primary)"
            active-text-color="#409EFF"
            class="sidebar-menu"
          >
            <el-menu-item index="/">
              <el-icon><House /></el-icon>
              <span>仪表盘</span>
            </el-menu-item>
            <el-menu-item index="/sessions">
              <el-icon><Message /></el-icon>
              <span>会话管理</span>
            </el-menu-item>
            <el-menu-item index="/skills">
              <el-icon><MagicStick /></el-icon>
              <span>技能管理</span>
            </el-menu-item>
            <el-menu-item index="/configs">
              <el-icon><Setting /></el-icon>
              <span>配置管理</span>
            </el-menu-item>
            <el-menu-item index="/settings">
              <el-icon><Tools /></el-icon>
              <span>系统设置</span>
            </el-menu-item>
          </el-menu>
        </el-aside>

        <el-container>
          <el-header class="header">
            <div class="header-left">
              <el-breadcrumb separator="/">
                <el-breadcrumb-item
                  v-for="item in breadcrumbs"
                  :key="item.path"
                >
                  <router-link v-if="item.path" :to="item.path">{{
                    item.name
                  }}</router-link>
                  <span v-else>{{ item.name }}</span>
                </el-breadcrumb-item>
              </el-breadcrumb>
            </div>
            <div class="header-right">
              <el-tooltip :content="isDark ? '切换亮色主题' : '切换暗色主题'">
                <el-button text @click="toggleTheme" style="margin-right: 10px">
                  <el-icon :size="20">
                    <Sunny v-if="isDark" />
                    <Moon v-else />
                  </el-icon>
                </el-button>
              </el-tooltip>
            </div>
          </el-header>

          <el-main class="main-content">
            <router-view />
          </el-main>
        </el-container>
      </el-container>
    </div>
  </el-config-provider>
</template>

<script setup>
import { computed, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import zhCn from "element-plus/dist/locale/zh-cn.mjs";
import { useThemeStore } from "@/stores/theme";

const route = useRoute();
const router = useRouter();
const themeStore = useThemeStore();

const isDark = computed(() => themeStore.isDark);

const activeMenu = computed(() => {
  const path = route.path;
  if (path === "/") return "/";
  if (path.startsWith("/sessions")) return "/sessions";
  if (path.startsWith("/skills")) return "/skills";
  if (path.startsWith("/configs")) return "/configs";
  if (path.startsWith("/settings")) return "/settings";
  return "/";
});

const breadcrumbs = computed(() => {
  const crumbs = [{ name: "首页", path: "/" }];

  const pathMap = {
    "/sessions": { name: "会话管理", path: "/sessions" },
    "/skills": { name: "技能管理", path: "/skills" },
    "/configs": { name: "配置管理", path: "/configs" },
    "/settings": { name: "系统设置", path: "/settings" },
  };

  const path = route.path;
  for (const [key, value] of Object.entries(pathMap)) {
    if (path.startsWith(key) && path !== "/") {
      crumbs.push(value);
    }
  }

  return crumbs;
});

const toggleTheme = () => {
  themeStore.toggleTheme();
};
</script>

<style>
:root {
  --bg-primary: #ffffff;
  --bg-secondary: #f5f7fa;
  --bg-card: #ffffff;
  --text-primary: #303133;
  --text-secondary: #606266;
  --border-color: #dcdfe6;
  --sidebar-bg: #ffffff;
  --header-bg: #ffffff;
}

.dark-theme {
  --bg-primary: #1e1e1e;
  --bg-secondary: #252526;
  --bg-card: #2d2d2d;
  --text-primary: #e0e0e0;
  --text-secondary: #a0a0a0;
  --border-color: #3c3c3c;
  --sidebar-bg: #252526;
  --header-bg: #2d2d2d;
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html,
body,
#app {
  height: 100%;
  width: 100%;
}

.app-container {
  height: 100%;
  background-color: var(--bg-secondary);
  color: var(--text-primary);
}

.main-container {
  height: 100%;
}

.sidebar {
  background-color: var(--sidebar-bg);
  border-right: 1px solid var(--border-color);
  display: flex;
  flex-direction: column;
}

.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  border-bottom: 1px solid var(--border-color);
}

.logo-text {
  font-size: 20px;
  font-weight: bold;
  color: var(--text-primary);
}

.sidebar-menu {
  border-right: none !important;
}

.sidebar-menu .el-menu-item {
  height: 50px;
  line-height: 50px;
}

.header {
  background-color: var(--header-bg);
  border-bottom: 1px solid var(--border-color);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
}

.header-left,
.header-right {
  display: flex;
  align-items: center;
}

.main-content {
  background-color: var(--bg-secondary);
  padding: 20px;
  overflow-y: auto;
}

.el-card {
  background-color: var(--bg-card);
  border-color: var(--border-color);
}

.el-card__header {
  border-bottom-color: var(--border-color);
  color: var(--text-primary);
}

.el-table {
  --el-table-bg-color: var(--bg-card);
  --el-table-tr-bg-color: var(--bg-card);
  --el-table-header-bg-color: var(--bg-secondary);
  --el-table-border-color: var(--border-color);
  --el-table-text-color: var(--text-primary);
  --el-table-header-text-color: var(--text-secondary);
}

.el-input__wrapper {
  background-color: var(--bg-card);
  box-shadow: 0 0 0 1px var(--border-color) inset;
}

.el-input__inner {
  color: var(--text-primary);
}

.el-select .el-input__wrapper {
  background-color: var(--bg-card);
}

.el-select-dropdown {
  background-color: var(--bg-card);
  border-color: var(--border-color);
}

.el-select-dropdown__item {
  color: var(--text-primary);
}

.el-select-dropdown__item.hover,
.el-select-dropdown__item:hover {
  background-color: var(--bg-secondary);
}

.el-pagination {
  --el-pagination-bg-color: var(--bg-card);
  --el-pagination-text-color: var(--text-primary);
  --el-pagination-button-color: var(--text-primary);
  --el-pagination-hover-color: #409eff;
}

.el-dialog {
  --el-dialog-bg-color: var(--bg-card);
  --el-dialog-title-font-size: 16px;
}

.el-dialog__title {
  color: var(--text-primary);
}

.el-form-item__label {
  color: var(--text-primary);
}

.el-textarea__inner {
  background-color: var(--bg-card);
  border-color: var(--border-color);
  color: var(--text-primary);
}

.el-tag {
  --el-tag-text-color: var(--text-primary);
}

.el-breadcrumb__inner {
  color: var(--text-secondary);
}

.el-breadcrumb__inner a {
  color: var(--text-primary);
}

.el-message-box {
  --el-messagebox-title-color: var(--text-primary);
  --el-messagebox-content-color: var(--text-secondary);
  background-color: var(--bg-card);
}

::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

::-webkit-scrollbar-track {
  background: var(--bg-secondary);
}

::-webkit-scrollbar-thumb {
  background: var(--border-color);
  border-radius: 4px;
}

::-webkit-scrollbar-thumb:hover {
  background: var(--text-secondary);
}
</style>
