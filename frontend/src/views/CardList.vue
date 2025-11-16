<template>
  <div class="card-list">
    <el-row :gutter="20" class="toolbar">
      <el-col :span="12">
        <el-input
          v-model="searchQuery"
          placeholder="搜索卡片标题或内容..."
          clearable
          @keyup.enter="handleSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
          <template #append>
            <el-button @click="handleSearch" :icon="Search">搜索</el-button>
          </template>
        </el-input>
      </el-col>
      <el-col :span="12" style="text-align: right;">
        <el-button type="primary" @click="handleCreate" :icon="Plus">
          新建卡片
        </el-button>
      </el-col>
    </el-row>

    <el-row :gutter="20">
      <el-col 
        v-for="card in cards" 
        :key="card.id" 
        :xs="24" 
        :sm="12" 
        :md="8" 
        :lg="6"
      >
        <el-card class="card-item" shadow="hover">
          <template #header>
            <div class="card-header">
              <span class="card-title">{{ card.title }}</span>
              <div>
                <el-button 
                  type="primary" 
                  :icon="Edit" 
                  circle 
                  size="small"
                  @click="handleEdit(card)"
                />
                <el-button 
                  type="danger" 
                  :icon="Delete" 
                  circle 
                  size="small"
                  @click="handleDelete(card.id)"
                />
              </div>
            </div>
          </template>
          <div class="card-content">{{ truncateContent(card.content) }}</div>
          <div class="card-tags">
            <el-tag 
              v-for="tag in card.tags" 
              :key="tag" 
              size="small"
              style="margin-right: 5px; margin-top: 5px;"
            >
              {{ tag }}
            </el-tag>
          </div>
          <div class="card-meta">
            <span>更新于: {{ formatDate(card.updated_at) }}</span>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-pagination
      v-if="total > 0"
      background
      layout="prev, pager, next, total"
      :total="total"
      :page-size="pageSize"
      :current-page="currentPage"
      @current-change="handlePageChange"
      style="margin-top: 20px; text-align: center;"
    />

    <!-- 创建/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogMode === 'create' ? '新建卡片' : '编辑卡片'"
      width="600px"
    >
      <el-form :model="form" label-width="80px">
        <el-form-item label="标题" required>
          <el-input v-model="form.title" placeholder="请输入卡片标题" />
        </el-form-item>
        <el-form-item label="内容" required>
          <el-input
            v-model="form.content"
            type="textarea"
            :rows="8"
            placeholder="请输入卡片内容"
          />
        </el-form-item>
        <el-form-item label="标签">
          <el-select
            v-model="form.tags"
            multiple
            filterable
            allow-create
            placeholder="选择或创建标签"
            style="width: 100%;"
          >
            <el-option
              v-for="tag in allTags"
              :key="tag.name"
              :label="tag.name"
              :value="tag.name"
            />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSave" :loading="saving">
          保存
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue';
import { ElMessage, ElMessageBox } from 'element-plus';
import { Search, Plus, Edit, Delete } from '@element-plus/icons-vue';
import api from '../api';

export default {
  name: 'CardList',
  components: { Search, Plus, Edit, Delete },
  setup() {
    const cards = ref([]);
    const allTags = ref([]);
    const searchQuery = ref('');
    const currentPage = ref(1);
    const pageSize = ref(8);
    const total = ref(0);
    const dialogVisible = ref(false);
    const dialogMode = ref('create');
    const saving = ref(false);
    const form = ref({
      id: null,
      title: '',
      content: '',
      tags: []
    });

    const loadCards = async (page = 1) => {
      try {
        const response = await api.getCards(page, 8); // 每页显示8张卡片
        cards.value = response.data;
        total.value = response.pagination.total;
        currentPage.value = page;
      } catch (error) {
        ElMessage.error('加载卡片失败');
      }
    };

    const loadTags = async () => {
      try {
        allTags.value = await api.getTags();
      } catch (error) {
        console.error('加载标签失败:', error);
      }
    };

    const handleSearch = async () => {
      if (!searchQuery.value.trim()) {
        loadCards();
        return;
      }

      try {
        const response = await api.searchCards(searchQuery.value);
        cards.value = response.data;
        total.value = response.pagination.total;
        currentPage.value = 1;
      } catch (error) {
        ElMessage.error('搜索失败');
      }
    };

    const handleCreate = () => {
      dialogMode.value = 'create';
      form.value = {
        id: null,
        title: '',
        content: '',
        tags: []
      };
      dialogVisible.value = true;
    };

    const handleEdit = (card) => {
      dialogMode.value = 'edit';
      form.value = {
        id: card.id,
        title: card.title,
        content: card.content,
        tags: card.tags || []
      };
      dialogVisible.value = true;
    };

    const handleSave = async () => {
      if (!form.value.title || !form.value.content) {
        ElMessage.warning('请填写标题和内容');
        return;
      }

      saving.value = true;
      try {
        if (dialogMode.value === 'create') {
          await api.createCard(form.value);
          ElMessage.success('创建成功');
        } else {
          await api.updateCard(form.value.id, form.value);
          ElMessage.success('更新成功');
        }
        dialogVisible.value = false;
        loadCards(currentPage.value);
        loadTags();
      } catch (error) {
        ElMessage.error('保存失败');
      } finally {
        saving.value = false;
      }
    };

    const handleDelete = (id) => {
      ElMessageBox.confirm('确定要删除这张卡片吗？', '确认删除', {
        confirmButtonText: '删除',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(async () => {
        try {
          await api.deleteCard(id);
          ElMessage.success('删除成功');
          loadCards(currentPage.value);
        } catch (error) {
          ElMessage.error('删除失败');
        }
      }).catch(() => {});
    };

    const handlePageChange = (page) => {
      loadCards(page);
    };

    const truncateContent = (content) => {
      return content.length > 100 ? content.substring(0, 100) + '...' : content;
    };

    const formatDate = (dateString) => {
      const date = new Date(dateString);
      return date.toLocaleDateString('zh-CN');
    };

    onMounted(() => {
      loadCards();
      loadTags();
    });

    return {
      cards,
      allTags,
      searchQuery,
      currentPage,
      pageSize,
      total,
      dialogVisible,
      dialogMode,
      saving,
      form,
      handleSearch,
      handleCreate,
      handleEdit,
      handleSave,
      handleDelete,
      handlePageChange,
      truncateContent,
      formatDate,
      Search,
      Plus,
      Edit,
      Delete
    };
  }
};
</script>

<style scoped>
.card-list {
  max-width: 1600px;
  margin: 0 auto;
}

.toolbar {
  margin-bottom: 30px;
}

:deep(.el-input__inner) {
  font-size: 15px;
}

:deep(.el-button) {
  font-size: 15px;
  padding: 12px 20px;
}

.card-item {
  margin-bottom: 24px;
  height: 320px;
  display: flex;
  flex-direction: column;
  transition: all 0.3s ease;
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.95);
}

.card-item:hover {
  transform: translateY(-8px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
}

.card-title {
  font-weight: 600;
  font-size: 18px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1;
  color: #303133;
}

.card-content {
  margin-bottom: 12px;
  line-height: 1.8;
  color: #606266;
  flex: 1;
  overflow: hidden;
  font-size: 15px;
}

.card-tags {
  min-height: 32px;
  margin-bottom: 10px;
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.card-meta {
  font-size: 13px;
  color: #909399;
  border-top: 1px solid #ebeef5;
  padding-top: 10px;
}

:deep(.el-card__header) {
  padding: 16px 20px;
  background: linear-gradient(135deg, rgba(64, 158, 255, 0.05) 0%, rgba(103, 194, 58, 0.05) 100%);
}

:deep(.el-card__body) {
  padding: 20px;
  display: flex;
  flex-direction: column;
  flex: 1;
}

:deep(.el-pagination) {
  justify-content: center;
  margin-top: 30px;
}

:deep(.el-pager li) {
  font-size: 15px;
  min-width: 36px;
  height: 36px;
  line-height: 36px;
}
</style>
