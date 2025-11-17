const express = require('express');
const router = express.Router();
const { authenticateToken } = require('../middleware/auth');
const db = require('../config/database');
const aiService = require('../services/ai');

// 生成知识卡片
router.post('/generate-card', authenticateToken, async (req, res) => {
  try {
    const { query, count = 1 } = req.body;

    if (!query || !query.trim()) {
      return res.status(400).json({ error: '请输入知识关键词或描述' });
    }

    if (count < 1 || count > 10) {
      return res.status(400).json({ error: '生成数量必须在1-10之间' });
    }

    // 调用 AI 服务生成卡片
    const cards = await aiService.generateKnowledgeCards(query.trim(), count);

    res.json({ cards });
  } catch (error) {
    console.error('Generate card error:', error);
    res.status(500).json({ error: error.message || 'AI生成失败' });
  }
});

// 总结标签内容
router.post('/summarize-tag/:tagId', authenticateToken, async (req, res) => {
  try {
    const { tagId } = req.params;
    const userId = req.user.userId || req.user.id;

    // 获取标签信息
    const [tagRows] = await db.query(
      'SELECT name FROM tags WHERE id = ?',
      [tagId]
    );

    if (tagRows.length === 0) {
      return res.status(404).json({ error: '标签不存在' });
    }

    const tagName = tagRows[0].name;

    // 获取该标签下所有卡片（仅限当前用户）
    console.log('Query params:', { tagId, userId });
    const [cards] = await db.query(`
      SELECT c.id, c.title, c.content
      FROM cards c
      INNER JOIN card_tags ct ON c.id = ct.card_id
      WHERE ct.tag_id = ? AND c.user_id = ?
      ORDER BY c.updated_at DESC
    `, [tagId, userId]);

    console.log('Found cards:', cards.length);

    if (cards.length === 0) {
      return res.status(400).json({ error: '该标签下没有卡片' });
    }

    // 调用 AI 服务生成总结
    console.log('Calling AI service with:', { tagName, cardCount: cards.length });
    const summary = await aiService.summarizeTagContent(tagName, cards);
    console.log('AI service returned:', summary);

    res.json(summary);
  } catch (error) {
    console.error('Summarize tag error:', error);
    console.error('Error stack:', error.stack);
    res.status(500).json({ error: error.message || '生成总结失败' });
  }
});

module.exports = router;
