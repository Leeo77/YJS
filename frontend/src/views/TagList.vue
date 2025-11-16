<template>
  <div class="tag-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <h2>标签管理</h2>
          <span>共 {{ tags.length }} 个标签</span>
        </div>
      </template>

      <div class="tag-cloud">
        <el-tag
          v-for="tag in tags"
          :key="tag.id"
          :size="getTagSize(tag.count)"
          :type="getTagType(tag.count)"
          class="tag-item"
          @click="handleTagClick(tag)"
          style="cursor: pointer;"
        >
          {{ tag.name }} ({{ tag.count }})
        </el-tag>
      </div>
    </el-card>

    <el-card v-if="selectedTag" style="margin-top: 20px;">
      <template #header>
        <div class="card-header">
          <h3>
            标签 "{{ selectedTag.name }}" 的卡片
            <el-button 
              text 
              @click="clearSelection" 
              :icon="Close"
              style="margin-left: 10px;"
            >
              清除筛选
            </el-button>
          </h3>
        </div>
      </template>

      <el-row :gutter="20">
        <el-col 
          v-for="card in filteredCards" 
          :key="card.id" 
          :xs="24" 
          :sm="12" 
          :md="8"
        >
          <el-card class="card-item" shadow="hover">
            <template #header>
              <span class="card-title">{{ card.title }}</span>
            </template>
            <div class="card-content">{{ truncateContent(card.content) }}</div>
            <div class="card-tags">
              <el-tag 
                v-for="tag in card.tags" 
                :key="tag" 
                size="small"
                style="margin-right: 5px;"
              >
                {{ tag }}
              </el-tag>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <el-pagination
        v-if="totalFiltered > 0"
        background
        layout="prev, pager, next, total"
        :total="totalFiltered"
        :page-size="pageSize"
        :current-page="currentPage"
        @current-change="handlePageChange"
        style="margin-top: 20px; text-align: center;"
      />
    </el-card>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue';
import { ElMessage } from 'element-plus';
import { Close } from '@element-plus/icons-vue';
import api from '../api';

export default {
  name: 'TagList',
  components: { Close },
  setup() {
    const tags = ref([]);
    const selectedTag = ref(null);
    const filteredCards = ref([]);
    const currentPage = ref(1);
    const pageSize = ref(20);
    const totalFiltered = ref(0);

    const loadTags = async () => {
      try {
        tags.value = await api.getTags();
      } catch (error) {
        ElMessage.error('加载标签失败');
      }
    };

    const handleTagClick = async (tag) => {
      selectedTag.value = tag;
      currentPage.value = 1;
      await loadCardsByTag(tag.name);
    };

    const loadCardsByTag = async (tagName, page = 1) => {
      try {
        const response = await api.getCardsByTag(tagName, page, pageSize.value);
        filteredCards.value = response.data;
        totalFiltered.value = response.pagination.total;
        currentPage.value = page;
      } catch (error) {
        ElMessage.error('加载卡片失败');
      }
    };

    const clearSelection = () => {
      selectedTag.value = null;
      filteredCards.value = [];
      totalFiltered.value = 0;
    };

    const handlePageChange = (page) => {
      if (selectedTag.value) {
        loadCardsByTag(selectedTag.value.name, page);
      }
    };

    const getTagSize = (count) => {
      if (count >= 10) return 'large';
      if (count >= 5) return 'default';
      return 'small';
    };

    const getTagType = (count) => {
      if (count >= 10) return 'danger';
      if (count >= 5) return 'warning';
      return 'info';
    };

    const truncateContent = (content) => {
      return content.length > 80 ? content.substring(0, 80) + '...' : content;
    };

    onMounted(() => {
      loadTags();
    });

    return {
      tags,
      selectedTag,
      filteredCards,
      currentPage,
      pageSize,
      totalFiltered,
      handleTagClick,
      clearSelection,
      handlePageChange,
      getTagSize,
      getTagType,
      truncateContent,
      Close
    };
  }
};
</script>

<style scoped>
.tag-list {
  max-width: 1200px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header h2,
.card-header h3 {
  margin: 0;
  display: flex;
  align-items: center;
}

.tag-cloud {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  padding: 10px;
}

.tag-item {
  transition: all 0.3s;
}

.tag-item:hover {
  transform: scale(1.1);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

.card-item {
  margin-bottom: 20px;
  height: 200px;
}

.card-title {
  font-weight: bold;
  font-size: 16px;
}

.card-content {
  margin-bottom: 10px;
  line-height: 1.6;
  color: #606266;
}

.card-tags {
  margin-top: 10px;
}
</style>
