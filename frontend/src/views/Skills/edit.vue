<template>
  <div class="skill-edit-page">
    <div class="page-header">
      <el-button text @click="$router.back()">
        <el-icon><ArrowLeft /></el-icon>
        返回列表
      </el-button>
      <div class="header-actions">
        <el-button type="primary" @click="saveSkill" :loading="saving">
          <el-icon><Check /></el-icon>
          保存
        </el-button>
      </div>
    </div>

    <el-card v-loading="loading">
      <template #header>
        <div class="card-header">
          <el-tabs v-model="editMode" type="card">
            <el-tab-pane label="表单模式" name="form" />
            <el-tab-pane label="代码模式" name="code" />
            <el-tab-pane label="原文预览" name="raw" />
          </el-tabs>
          <div class="filepath-info" v-if="skillData.filepath">
            <span class="filepath-label">文件路径：</span>
            <span class="filepath-value">{{ skillData.filepath }}</span>
            <el-tooltip content="复制路径" placement="top">
              <el-button
                type="primary"
                link
                size="small"
                :icon="CopyDocument"
                @click="copyFilepath(skillData.filepath)"
                class="copy-btn"
              />
            </el-tooltip>
          </div>
        </div>
      </template>

      <div v-if="editMode === 'form'" class="form-mode">
        <el-form :model="formData" label-width="100px" label-position="left">
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="技能名称" required>
                <el-input
                  v-model="formData.name"
                  placeholder="请输入技能名称"
                />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="状态">
                <el-radio-group v-model="formData.status">
                  <el-radio value="enabled">启用</el-radio>
                  <el-radio value="disabled">禁用</el-radio>
                </el-radio-group>
              </el-form-item>
            </el-col>
          </el-row>

          <el-form-item label="描述">
            <el-input
              v-model="formData.description"
              type="textarea"
              :rows="2"
              placeholder="请输入技能描述"
            />
          </el-form-item>

          <el-form-item label="触发关键词">
            <el-select
              v-model="formData.triggers"
              multiple
              filterable
              allow-create
              default-first-option
              placeholder="输入关键词后按回车添加"
              style="width: 100%"
            >
              <el-option
                v-for="item in formData.triggers"
                :key="item"
                :label="item"
                :value="item"
              />
            </el-select>
          </el-form-item>

          <el-form-item label="系统提示词">
            <el-input
              v-model="formData.prompt"
              type="textarea"
              :rows="8"
              placeholder="请输入系统提示词..."
            />
          </el-form-item>

          <el-form-item label="执行规则">
            <div class="rules-list">
              <div
                class="rule-item"
                v-for="(rule, index) in formData.rules"
                :key="index"
              >
                <el-input
                  v-model="formData.rules[index]"
                  placeholder="规则内容..."
                  style="flex: 1"
                />
                <el-button
                  type="danger"
                  text
                  @click="formData.rules.splice(index, 1)"
                >
                  <el-icon><Delete /></el-icon>
                </el-button>
              </div>
              <el-button type="primary" text @click="formData.rules.push('')">
                <el-icon><Plus /></el-icon>
                添加规则
              </el-button>
            </div>
          </el-form-item>
        </el-form>
      </div>

      <div v-else-if="editMode === 'code'" class="code-mode">
        <div class="editor-toolbar">
          <el-button type="primary" size="small" @click="validateCode">
            <el-icon><Check /></el-icon>
            语法校验
          </el-button>
          <el-button size="small" @click="formatCode">
            <el-icon><MagicStick /></el-icon>
            格式化
          </el-button>
        </div>

        <textarea
          v-model="codeContent"
          class="code-editor"
          spellcheck="false"
          placeholder="在此输入YAML配置..."
        ></textarea>

        <div class="validation-result" v-if="validationResult">
          <el-alert
            :title="validationResult.valid ? '语法正确' : '语法错误'"
            :type="validationResult.valid ? 'success' : 'error'"
            :closable="false"
            show-icon
          >
            <template v-if="validationResult.errors.length > 0">
              <div
                v-for="(error, index) in validationResult.errors"
                :key="index"
                class="error-item"
              >
                <el-tag type="danger" size="small">错误</el-tag>
                <span>{{ error.message }}</span>
              </div>
            </template>
            <template v-if="validationResult.warnings.length > 0">
              <div
                v-for="(warning, index) in validationResult.warnings"
                :key="index"
                class="warning-item"
              >
                <el-tag type="warning" size="small">警告</el-tag>
                <span>{{ warning.message }}</span>
              </div>
            </template>
          </el-alert>
        </div>
      </div>

      <div v-else class="raw-mode">
        <div class="raw-toolbar">
          <span class="raw-label">原始文件内容：</span>
          <el-button
            type="primary"
            size="small"
            :icon="CopyDocument"
            @click="copyRawContent"
          >
            复制原文
          </el-button>
        </div>
        <pre class="raw-content">{{ skillData.raw_content || "暂无内容" }}</pre>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed, watch, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import { ElMessage, ElMessageBox } from "element-plus";
import { CopyDocument } from "@element-plus/icons-vue";
import api from "@/api";

const route = useRoute();
const router = useRouter();

const loading = ref(false);
const saving = ref(false);
const editMode = ref("form");
const codeContent = ref("");
const validationResult = ref(null);
const isNewSkill = ref(false);

const skillData = reactive({
  filepath: "",
  raw_content: "",
});

const formData = reactive({
  name: "",
  description: "",
  status: "enabled",
  triggers: [],
  prompt: "",
  rules: [],
});

const defaultTemplate = `name: 新技能
description: 技能描述
status: enabled

triggers:
  - 关键词

prompt: |
  系统提示词

rules:
  - 规则1

metadata:
  author: Hermes Dashboard
  version: 1.0.0
`;

const syncFormToCode = () => {
  const config = {
    name: formData.name,
    description: formData.description,
    status: formData.status,
    triggers: formData.triggers.length > 0 ? formData.triggers : undefined,
    prompt: formData.prompt || undefined,
    rules:
      formData.rules.filter((r) => r.trim()).length > 0
        ? formData.rules.filter((r) => r.trim())
        : undefined,
    metadata: {
      author: "Hermes Dashboard",
      version: "1.0.0",
    },
  };

  const yaml = require("js-yaml");
  codeContent.value = yaml.dump(config, {
    skipInvalid: true,
    noRefs: true,
    sortKeys: false,
    lineWidth: -1,
  });
};

const syncCodeToForm = () => {
  try {
    const yaml = require("js-yaml");
    const config = yaml.load(codeContent.value) || {};

    formData.name = config.name || "";
    formData.description = config.description || "";
    formData.status = config.status || "enabled";
    formData.triggers = config.triggers || [];
    formData.prompt = config.prompt || "";
    formData.rules = config.rules || [];
  } catch (e) {
    console.error("Failed to parse YAML:", e);
  }
};

watch(editMode, (newVal) => {
  if (newVal === "code") {
    syncFormToCode();
  } else {
    syncCodeToForm();
  }
});

const formatTime = (time) => {
  if (!time) return "-";
  const d = new Date(time);
  return d.toLocaleString("zh-CN");
};

const fetchSkill = async () => {
  const id = route.params.id;
  if (!id || id === "new") {
    isNewSkill.value = true;
    codeContent.value = defaultTemplate;
    return;
  }

  loading.value = true;
  try {
    const data = await api.get(`/skills/${id}`);
    codeContent.value = data.raw_content || "";
    formData.name = data.name || "";
    formData.description = data.description || "";
    formData.status = data.status || "enabled";
    formData.triggers = data.triggers || [];
    formData.prompt = data.prompt || "";
    formData.rules = data.rules || [];

    skillData.filepath = data.filepath || "";
    skillData.raw_content = data.raw_content || "";
  } catch (e) {
    console.error("Failed to fetch skill:", e);
    ElMessage.error("获取技能信息失败");
  } finally {
    loading.value = false;
  }
};

const validateCode = async () => {
  try {
    const data = await api.post("/skills/validate", {
      content:
        editMode.value === "code"
          ? codeContent.value
          : (() => {
              syncFormToCode();
              return codeContent.value;
            })(),
      format: "yaml",
    });
    validationResult.value = data;

    if (data.valid) {
      ElMessage.success("语法正确");
    } else {
      ElMessage.error("存在语法错误");
    }
  } catch (e) {
    ElMessage.error("校验失败");
  }
};

const formatCode = async () => {
  try {
    const data = await api.post(`/skills/${route.params.id || "temp"}/format`, {
      content: codeContent.value,
      type: "yaml",
    });
    codeContent.value = data.formatted;
    ElMessage.success("格式化完成");
  } catch (e) {
    ElMessage.error("格式化失败");
  }
};

const saveSkill = async () => {
  if (editMode.value === "form") {
    syncFormToCode();
  }

  if (!formData.name && !isNewSkill.value) {
    ElMessage.warning("技能名称不能为空");
    return;
  }

  saving.value = true;
  try {
    const id = isNewSkill.value
      ? formData.name.toLowerCase().replace(/\s+/g, "_")
      : route.params.id;

    if (isNewSkill.value) {
      await api.post("/skills", {
        name: formData.name,
        id: id,
        content: codeContent.value,
      });
      ElMessage.success("创建成功");
    } else {
      await api.put(`/skills/${id}`, {
        content: codeContent.value,
        format: "yaml",
      });
      ElMessage.success("保存成功");
    }

    router.push("/skills");
  } catch (e) {
    ElMessage.error("保存失败");
  } finally {
    saving.value = false;
  }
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

const copyRawContent = async () => {
  if (!skillData.raw_content) return;
  try {
    await navigator.clipboard.writeText(skillData.raw_content);
    ElMessage.success("原文已复制到剪贴板");
  } catch (e) {
    ElMessage.error("复制失败");
  }
};

onMounted(() => {
  fetchSkill();
});
</script>

<style scoped>
.skill-edit-page {
  height: 100%;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.form-mode {
  padding: 10px 0;
}

.rules-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.rule-item {
  display: flex;
  align-items: center;
  gap: 10px;
}

.code-mode {
  padding: 10px 0;
}

.editor-toolbar {
  display: flex;
  gap: 10px;
  margin-bottom: 10px;
}

.code-editor {
  width: 100%;
  min-height: 500px;
  padding: 16px;
  font-family: "Menlo", "Monaco", "Courier New", monospace;
  font-size: 14px;
  line-height: 1.6;
  border: 1px solid var(--border-color);
  border-radius: 4px;
  resize: vertical;
  background-color: var(--bg-card);
  color: var(--text-primary);
  white-space: pre;
}

.code-editor:focus {
  outline: none;
  border-color: #409eff;
}

.validation-result {
  margin-top: 16px;
}

.error-item,
.warning-item {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 8px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
}

.filepath-info {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: var(--text-secondary);
}

.filepath-label {
  color: var(--text-secondary);
}

.filepath-value {
  font-family: "Menlo", "Monaco", "Courier New", monospace;
  font-size: 12px;
  color: var(--text-primary);
  background-color: var(--bg-soft);
  padding: 2px 8px;
  border-radius: 4px;
  max-width: 400px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.copy-btn {
  padding: 2px 6px;
  margin: 0;
}

.raw-mode {
  padding: 10px 0;
}

.raw-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.raw-label {
  font-weight: 500;
  color: var(--text-primary);
}

.raw-content {
  width: 100%;
  max-height: 600px;
  padding: 16px;
  font-family: "Menlo", "Monaco", "Courier New", monospace;
  font-size: 13px;
  line-height: 1.6;
  border: 1px solid var(--border-color);
  border-radius: 4px;
  background-color: var(--bg-card);
  color: var(--text-primary);
  white-space: pre-wrap;
  word-wrap: break-word;
  overflow-y: auto;
  margin: 0;
}
</style>
