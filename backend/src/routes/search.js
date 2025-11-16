const express = require('express');
const router = express.Router();
const { query, validationResult } = require('express-validator');
const db = require('../config/database');
const { authenticateToken } = require('../middleware/auth');

// 全文搜索当前用户的卡片
router.get('/', [authenticateToken, query('q').trim().notEmpty().withMessage('搜索关键词不能为空')], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const searchQuery = req.query.q;
    const page = parseInt(req.query.page) || 1;
    const limit = parseInt(req.query.limit) || 20;
    const offset = (page - 1) * limit;
    const userId = req.user.userId;

    // 使用LIKE进行模糊搜索（生产环境建议使用全文索引或Elasticsearch）
    const searchPattern = `%${searchQuery}%`;

    const [cards] = await db.query(
      `SELECT c.*, GROUP_CONCAT(t.name) as tags,
       CASE 
         WHEN c.title LIKE ? THEN 2
         WHEN c.content LIKE ? THEN 1
         ELSE 0
       END as relevance
       FROM cards c 
       LEFT JOIN card_tags ct ON c.id = ct.card_id 
       LEFT JOIN tags t ON ct.tag_id = t.id 
       WHERE (c.title LIKE ? OR c.content LIKE ? OR t.name LIKE ?) AND c.user_id = ?
       GROUP BY c.id 
       ORDER BY relevance DESC, c.updated_at DESC 
       LIMIT ? OFFSET ?`,
      [searchPattern, searchPattern, searchPattern, searchPattern, searchPattern, userId, limit, offset]
    );

    const [countResult] = await db.query(
      `SELECT COUNT(DISTINCT c.id) as total 
       FROM cards c 
       LEFT JOIN card_tags ct ON c.id = ct.card_id 
       LEFT JOIN tags t ON ct.tag_id = t.id 
       WHERE (c.title LIKE ? OR c.content LIKE ? OR t.name LIKE ?) AND c.user_id = ?`,
      [searchPattern, searchPattern, searchPattern, userId]
    );

    res.json({
      query: searchQuery,
      data: cards.map(card => ({
        ...card,
        tags: card.tags ? card.tags.split(',') : []
      })),
      pagination: {
        page,
        limit,
        total: countResult[0].total
      }
    });
  } catch (error) {
    console.error('Error searching cards:', error);
    res.status(500).json({ error: 'Failed to search cards' });
  }
});

module.exports = router;
