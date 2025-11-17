<template>
  <div class="ai-assistant">
    <div class="assistant-header">
      <h2>🤖 AI 精灵助手</h2>
      <p>让 AI 帮你创建知识卡片和总结标签内容</p>
    </div>

    <el-row :gutter="30">
      <!-- 知识卡片生成 -->
      <el-col :xs="24" :lg="12">
        <el-card class="feature-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <el-icon class="header-icon" :size="24"><MagicStick /></el-icon>
              <span class="header-title">知识卡片生成</span>
            </div>
          </template>

          <div class="feature-content">
            <el-form :model="generateForm" label-position="top">
              <el-form-item label="输入你想了解的知识关键词或描述">
                <el-input
                  v-model="generateForm.query"
                  type="textarea"
                  :rows="6"
                  placeholder="例如：Vue3 响应式原理、Docker 容器化技术、JavaScript 闭包等..."
                  :disabled="generating"
                />
              </el-form-item>

              <el-form-item label="生成卡片数量">
                <el-radio-group v-model="generateForm.count" :disabled="generating">
                  <el-radio :label="1">1张</el-radio>
                  <el-radio :label="3">3张</el-radio>
                  <el-radio :label="5">5张</el-radio>
                </el-radio-group>
              </el-form-item>

              <el-button
                type="primary"
                size="large"
                :loading="generating"
                :disabled="!generateForm.query.trim()"
                @click="handleGenerateCard"
                style="width: 100%"
              >
                <el-icon v-if="!generating"><StarFilled /></el-icon>
                {{ generating ? '正在生成中...' : '开始生成' }}
              </el-button>
            </el-form>

            <!-- 生成结果预览 -->
            <div v-if="generatedCards.length > 0" class="result-preview">
              <el-divider content-position="left">生成结果预览</el-divider>
              <div v-for="(card, index) in generatedCards" :key="index" class="preview-card">
                <div class="preview-header">
                  <el-icon><Document /></el-icon>
                  <span>{{ card.title }}</span>
                </div>
                <div class="preview-content">{{ card.content }}</div>
                <div class="preview-tags">
                  <el-tag v-for="tag in card.tags" :key="tag" size="small">{{ tag }}</el-tag>
                </div>
              </div>
              <el-button
                type="success"
                size="large"
                @click="handleSaveCards"
                style="width: 100%; margin-top: 15px"
              >
                <el-icon><CircleCheck /></el-icon>
                保存所有卡片
              </el-button>
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- 标签内容总结 -->
      <el-col :xs="24" :lg="12">
        <el-card class="feature-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <el-icon class="header-icon" :size="24"><Reading /></el-icon>
              <span class="header-title">标签内容总结</span>
            </div>
          </template>

          <div class="feature-content">
            <el-form :model="summaryForm" label-position="top">
              <el-form-item label="选择要总结的标签">
                <el-select
                  v-model="summaryForm.tagId"
                  placeholder="请选择标签"
                  size="large"
                  style="width: 100%"
                  :disabled="summarizing"
                >
                  <el-option
                    v-for="tag in tags"
                    :key="tag.id"
                    :label="`${tag.name} (${tag.count || 0}张卡片)`"
                    :value="tag.id"
                  />
                </el-select>
              </el-form-item>

              <el-button
                type="primary"
                size="large"
                :loading="summarizing"
                :disabled="!summaryForm.tagId"
                @click="handleSummarize"
                style="width: 100%"
              >
                <el-icon v-if="!summarizing"><Document /></el-icon>
                {{ summarizing ? '正在总结中...' : '生成总结' }}
              </el-button>
            </el-form>

            <!-- 总结结果 -->
            <div v-if="summaryResult" class="summary-result">
              <el-divider content-position="left">总结结果</el-divider>
              <div class="summary-content">
                <div class="summary-header">
                  <el-icon><Ticket /></el-icon>
                  <span>{{ summaryResult.tagName }}</span>
                </div>
                <div class="summary-text">{{ summaryResult.summary }}</div>
                <div class="summary-meta">
                  <el-icon><DataLine /></el-icon>
                  <span>共总结 {{ summaryResult.cardCount }} 张卡片</span>
                </div>
              </div>
              <el-button
                type="success"
                size="large"
                @click="handleCopySummary"
                style="width: 100%; margin-top: 15px"
              >
                <el-icon><CopyDocument /></el-icon>
                复制总结内容
              </el-button>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import {
  MagicStick,
  Reading,
  StarFilled,
  Document,
  CircleCheck,
  Ticket,
  DataLine,
  CopyDocument
} from '@element-plus/icons-vue'
import api from '../api'

const generateForm = ref({
  query: '',
  count: 1
})

const summaryForm = ref({
  tagId: null
})

const tags = ref([])
const generating = ref(false)
const summarizing = ref(false)
const generatedCards = ref([])
const summaryResult = ref(null)

// 加载所有标签
const loadTags = async () => {
  try {
    tags.value = await api.getTags()
  } catch (error) {
    ElMessage.error('加载标签失败')
  }
}

// 生成知识卡片
const handleGenerateCard = async () => {
  if (!generateForm.value.query.trim()) {
    ElMessage.warning('请输入知识关键词或描述')
    return
  }

  generating.value = true
  generatedCards.value = []

  try {
    const response = await api.generateKnowledgeCard({
      query: generateForm.value.query,
      count: generateForm.value.count
    })

    generatedCards.value = response.cards
    ElMessage.success(`成功生成 ${response.cards.length} 张卡片`)
  } catch (error) {
    ElMessage.error(error.response?.data?.error || '生成失败，请稍后重试')
  } finally {
    generating.value = false
  }
}

// 保存生成的卡片
const handleSaveCards = async () => {
  try {
    for (const card of generatedCards.value) {
      await api.createCard({
        title: card.title,
        content: card.content,
        tags: card.tags
      })
    }
    ElMessage.success('所有卡片已保存')
    generatedCards.value = []
    generateForm.value.query = ''
  } catch (error) {
    ElMessage.error('保存卡片失败')
  }
}

// 生成标签总结
const handleSummarize = async () => {
  if (!summaryForm.value.tagId) {
    ElMessage.warning('请选择要总结的标签')
    return
  }

  summarizing.value = true
  summaryResult.value = null

  try {
    const response = await api.summarizeTagContent(summaryForm.value.tagId)
    summaryResult.value = response
    ElMessage.success('总结生成成功')
  } catch (error) {
    ElMessage.error(error.response?.data?.error || '总结失败，请稍后重试')
  } finally {
    summarizing.value = false
  }
}

// 复制总结内容
const handleCopySummary = () => {
  if (!summaryResult.value) return

  navigator.clipboard.writeText(summaryResult.value.summary).then(() => {
    ElMessage.success('已复制到剪贴板')
  }).catch(() => {
    ElMessage.error('复制失败')
  })
}

onMounted(() => {
  loadTags()
})
</script>

<style scoped>
.ai-assistant {
  max-width: 1600px;
  margin: 0 auto;
}

.assistant-header {
  text-align: center;
  margin-bottom: 40px;
  padding: 30px;
  background: linear-gradient(135deg, rgba(103, 194, 58, 0.1) 0%, rgba(64, 158, 255, 0.1) 100%);
  border-radius: 16px;
  backdrop-filter: blur(10px);
}

.assistant-header h2 {
  font-size: 36px;
  margin: 0 0 10px 0;
  background: linear-gradient(135deg, #67c23a 0%, #409eff 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  font-weight: 700;
}

.assistant-header p {
  font-size: 16px;
  color: #606266;
  margin: 0;
}

.feature-card {
  margin-bottom: 30px;
  border-radius: 16px;
  transition: all 0.3s ease;
  background: rgba(255, 255, 255, 0.95);
  min-height: 600px;
}

.feature-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.15);
}

.card-header {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 20px;
  font-weight: 600;
}

.header-icon {
  color: #409eff;
}

.header-title {
  color: #303133;
}

.feature-content {
  padding: 10px 0;
}

:deep(.el-form-item__label) {
  font-size: 15px;
  font-weight: 600;
  color: #303133;
}

:deep(.el-textarea__inner) {
  font-size: 15px;
  line-height: 1.8;
}

:deep(.el-button) {
  font-size: 16px;
  padding: 14px 24px;
  border-radius: 10px;
  font-weight: 600;
}

.result-preview {
  margin-top: 30px;
  animation: fadeIn 0.5s ease-in;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.preview-card {
  background: linear-gradient(135deg, rgba(103, 194, 58, 0.05) 0%, rgba(64, 158, 255, 0.05) 100%);
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 15px;
  border: 2px solid rgba(64, 158, 255, 0.2);
  transition: all 0.3s ease;
}

.preview-card:hover {
  border-color: rgba(64, 158, 255, 0.5);
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.1);
}

.preview-header {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 12px;
}

.preview-content {
  font-size: 15px;
  line-height: 1.8;
  color: #606266;
  margin-bottom: 12px;
}

.preview-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.summary-result {
  margin-top: 30px;
  animation: fadeIn 0.5s ease-in;
}

.summary-content {
  background: linear-gradient(135deg, rgba(103, 194, 58, 0.05) 0%, rgba(64, 158, 255, 0.05) 100%);
  border-radius: 12px;
  padding: 20px;
  border: 2px solid rgba(103, 194, 58, 0.2);
}

.summary-header {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 18px;
  font-weight: 600;
  color: #67c23a;
  margin-bottom: 15px;
}

.summary-text {
  font-size: 15px;
  line-height: 1.8;
  color: #303133;
  margin-bottom: 15px;
  white-space: pre-wrap;
}

.summary-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: #909399;
  padding-top: 10px;
  border-top: 1px solid rgba(0, 0, 0, 0.1);
}

:deep(.el-card__header) {
  padding: 20px 24px;
  background: linear-gradient(135deg, rgba(64, 158, 255, 0.05) 0%, rgba(103, 194, 58, 0.05) 100%);
}

:deep(.el-card__body) {
  padding: 24px;
}

:deep(.el-divider__text) {
  font-size: 16px;
  font-weight: 600;
  color: #409eff;
}
</style>
