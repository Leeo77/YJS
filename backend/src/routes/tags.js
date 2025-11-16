const express = require('express');
const router = express.Router();
const db = require('../config/database');
const { authenticateToken } = require('../middleware/auth');

// 获取当前用户的所有标签及其卡片数量
router.get('/', authenticateToken, async (req, res) => {
  try {
    const userId = req.user.userId;
    const [tags] = await db.query(
      `SELECT t.id, t.name, COUNT(DISTINCT ct.card_id) as count 
       FROM tags t 
       LEFT JOIN card_tags ct ON t.id = ct.tag_id 
       LEFT JOIN cards c ON ct.card_id = c.id AND c.user_id = ?
       GROUP BY t.id, t.name 
       HAVING count > 0
       ORDER BY count DESC, t.name ASC`,
      [userId]
    );

    res.json(tags);
  } catch (error) {
    console.error('Error fetching tags:', error);
    res.status(500).json({ error: 'Failed to fetch tags' });
  }
});

// 根据标签获取当前用户的卡片
router.get('/:tagName/cards', authenticateToken, async (req, res) => {
  try {
    const page = parseInt(req.query.page) || 1;
    const limit = parseInt(req.query.limit) || 20;
    const offset = (page - 1) * limit;
    const userId = req.user.userId;

    const [cards] = await db.query(
      `SELECT c.*, GROUP_CONCAT(t.name) as tags 
       FROM cards c 
       INNER JOIN card_tags ct ON c.id = ct.card_id 
       INNER JOIN tags t ON ct.tag_id = t.id 
       WHERE t.name = ? AND c.user_id = ?
       GROUP BY c.id 
       ORDER BY c.updated_at DESC 
       LIMIT ? OFFSET ?`,
      [req.params.tagName, userId, limit, offset]
    );

    const [countResult] = await db.query(
      `SELECT COUNT(DISTINCT c.id) as total 
       FROM cards c 
       INNER JOIN card_tags ct ON c.id = ct.card_id 
       INNER JOIN tags t ON ct.tag_id = t.id 
       WHERE t.name = ? AND c.user_id = ?`,
      [req.params.tagName, userId]
    );

    res.json({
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
    console.error('Error fetching cards by tag:', error);
    res.status(500).json({ error: 'Failed to fetch cards by tag' });
  }
});

module.exports = router;
