import apiClient from './client';

export default {
  // 获取所有卡片
  getCards(page = 1, limit = 20) {
    return apiClient.get('/cards', { params: { page, limit } });
  },

  // 获取单个卡片
  getCard(id) {
    return apiClient.get(`/cards/${id}`);
  },

  // 创建卡片
  createCard(data) {
    return apiClient.post('/cards', data);
  },

  // 更新卡片
  updateCard(id, data) {
    return apiClient.put(`/cards/${id}`, data);
  },

  // 删除卡片
  deleteCard(id) {
    return apiClient.delete(`/cards/${id}`);
  },

  // 获取所有标签
  getTags() {
    return apiClient.get('/tags');
  },

  // 根据标签获取卡片
  getCardsByTag(tagName, page = 1, limit = 20) {
    return apiClient.get(`/tags/${tagName}/cards`, { params: { page, limit } });
  },

  // 搜索卡片
  searchCards(query, page = 1, limit = 20) {
    return apiClient.get('/search', { params: { q: query, page, limit } });
  },

  // 获取知识图谱数据
  getGraphData() {
    return apiClient.get('/graph');
  },

  // 获取指定卡片的关联图谱
  getCardGraph(cardId) {
    return apiClient.get(`/graph/card/${cardId}`);
  },

  // AI精灵 - 生成知识卡片
  generateKnowledgeCard(data) {
    return apiClient.post('/ai/generate-card', data);
  },

  // AI精灵 - 总结标签内容
  summarizeTagContent(tagId) {
    return apiClient.post(`/ai/summarize-tag/${tagId}`);
  }
};
