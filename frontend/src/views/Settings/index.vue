<template>
  <div class="settings-page">
    <div class="page-header">
      <h2>系统设置</h2>
    </div>

    <el-row :gutter="20">
      <el-col :span="5">
        <el-card>
          <el-menu
            :default-active="activeMenu"
            router
            background-color="transparent"
            text-color="var(--text-primary)"
            active-text-color="#409EFF"
          >
            <el-menu-item index="/settings/general">
              <el-icon><Setting /></el-icon>
              <span>通用设置</span>
            </el-menu-item>
            <el-menu-item index="/settings/backup">
              <el-icon><Download /></el-icon>
              <span>备份管理</span>
            </el-menu-item>
            <el-menu-item index="/settings/logs">
              <el-icon><Document /></el-icon>
              <span>日志查看</span>
            </el-menu-item>
            <el-menu-item index="/settings/about">
              <el-icon><InfoFilled /></el-icon>
              <span>关于</span>
            </el-menu-item>
          </el-menu>
        </el-card>
      </el-col>
      <el-col :span="19">
        <router-view />
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { computed } from "vue";
import { useRoute } from "vue-router";

const route = useRoute();

const activeMenu = computed(() => route.path);
</script>

<style scoped>
.settings-page {
  height: 100%;
}

.page-header {
  margin-bottom: 20px;
}

.page-header h2 {
  margin: 0;
  color: var(--text-primary);
}
</style>
