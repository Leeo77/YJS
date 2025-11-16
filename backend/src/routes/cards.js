const express = require('express');
const router = express.Router();
const { body, param, validationResult } = require('express-validator');
const db = require('../config/database');
const { authenticateToken } = require('../middleware/auth');

// 验证中间件
const validateCard = [
  body('title').trim().notEmpty().withMessage('标题不能为空'),
  body('content').trim().notEmpty().withMessage('内容不能为空'),
  body('tags').optional().isArray().withMessage('标签必须是数组')
];

// 获取当前用户的所有卡片
router.get('/', authenticateToken, async (req, res) => {
  try {
    const page = parseInt(req.query.page) || 1;
    const limit = parseInt(req.query.limit) || 20;
    const offset = (page - 1) * limit;
    const userId = req.user.userId;

    const [cards] = await db.query(
      `SELECT c.*, GROUP_CONCAT(t.name) as tags 
       FROM cards c 
       LEFT JOIN card_tags ct ON c.id = ct.card_id 
       LEFT JOIN tags t ON ct.tag_id = t.id 
       WHERE c.user_id = ?
       GROUP BY c.id 
       ORDER BY c.updated_at DESC 
       LIMIT ? OFFSET ?`,
      [userId, limit, offset]
    );

    const [countResult] = await db.query(
      'SELECT COUNT(*) as total FROM cards WHERE user_id = ?',
      [userId]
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
    console.error('Error fetching cards:', error);
    res.status(500).json({ error: 'Failed to fetch cards' });
  }
});

// 获取单个卡片
router.get('/:id', [authenticateToken, param('id').isInt()], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const [cards] = await db.query(
      `SELECT c.*, GROUP_CONCAT(t.name) as tags 
       FROM cards c 
       LEFT JOIN card_tags ct ON c.id = ct.card_id 
       LEFT JOIN tags t ON ct.tag_id = t.id 
       WHERE c.id = ? AND c.user_id = ?
       GROUP BY c.id`,
      [req.params.id, req.user.userId]
    );

    if (cards.length === 0) {
      return res.status(404).json({ error: 'Card not found' });
    }

    const card = cards[0];
    res.json({
      ...card,
      tags: card.tags ? card.tags.split(',') : []
    });
  } catch (error) {
    console.error('Error fetching card:', error);
    res.status(500).json({ error: 'Failed to fetch card' });
  }
});

// 创建卡片
router.post('/', [authenticateToken, ...validateCard], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const { title, content, tags } = req.body;
    const userId = req.user.userId;
    const connection = await db.getConnection();

    try {
      await connection.beginTransaction();

      // 插入卡片
      const [result] = await connection.query(
        'INSERT INTO cards (user_id, title, content, created_at, updated_at) VALUES (?, ?, ?, NOW(), NOW())',
        [userId, title, content]
      );

      const cardId = result.insertId;

      // 处理标签
      if (tags && tags.length > 0) {
        for (const tagName of tags) {
          // 插入或获取标签ID
          const [tagResult] = await connection.query(
            'INSERT INTO tags (name) VALUES (?) ON DUPLICATE KEY UPDATE id=LAST_INSERT_ID(id)',
            [tagName]
          );
          const tagId = tagResult.insertId;

          // 关联卡片和标签
          await connection.query(
            'INSERT INTO card_tags (card_id, tag_id) VALUES (?, ?)',
            [cardId, tagId]
          );
        }
      }

      await connection.commit();
      res.status(201).json({ id: cardId, message: 'Card created successfully' });
    } catch (error) {
      await connection.rollback();
      throw error;
    } finally {
      connection.release();
    }
  } catch (error) {
    console.error('Error creating card:', error);
    res.status(500).json({ error: 'Failed to create card' });
  }
});

// 更新卡片
router.put('/:id', [authenticateToken, param('id').isInt(), ...validateCard], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const { title, content, tags } = req.body;
    const cardId = req.params.id;
    const userId = req.user.userId;
    const connection = await db.getConnection();

    try {
      await connection.beginTransaction();

      // 更新卡片（仅允许更新自己的卡片）
      const [result] = await connection.query(
        'UPDATE cards SET title = ?, content = ?, updated_at = NOW() WHERE id = ? AND user_id = ?',
        [title, content, cardId, userId]
      );

      if (result.affectedRows === 0) {
        await connection.rollback();
        return res.status(404).json({ error: 'Card not found' });
      }

      // 删除旧的标签关联
      await connection.query('DELETE FROM card_tags WHERE card_id = ?', [cardId]);

      // 添加新的标签
      if (tags && tags.length > 0) {
        for (const tagName of tags) {
          const [tagResult] = await connection.query(
            'INSERT INTO tags (name) VALUES (?) ON DUPLICATE KEY UPDATE id=LAST_INSERT_ID(id)',
            [tagName]
          );
          const tagId = tagResult.insertId;

          await connection.query(
            'INSERT INTO card_tags (card_id, tag_id) VALUES (?, ?)',
            [cardId, tagId]
          );
        }
      }

      await connection.commit();
      res.json({ message: 'Card updated successfully' });
    } catch (error) {
      await connection.rollback();
      throw error;
    } finally {
      connection.release();
    }
  } catch (error) {
    console.error('Error updating card:', error);
    res.status(500).json({ error: 'Failed to update card' });
  }
});

// 删除卡片
router.delete('/:id', [authenticateToken, param('id').isInt()], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }

    const userId = req.user.userId;
    const connection = await db.getConnection();
    
    try {
      await connection.beginTransaction();

      // 删除标签关联
      await connection.query('DELETE FROM card_tags WHERE card_id = ?', [req.params.id]);

      // 删除卡片（仅允许删除自己的卡片）
      const [result] = await connection.query(
        'DELETE FROM cards WHERE id = ? AND user_id = ?',
        [req.params.id, userId]
      );

      if (result.affectedRows === 0) {
        await connection.rollback();
        return res.status(404).json({ error: 'Card not found' });
      }

      await connection.commit();
      res.json({ message: 'Card deleted successfully' });
    } catch (error) {
      await connection.rollback();
      throw error;
    } finally {
      connection.release();
    }
  } catch (error) {
    console.error('Error deleting card:', error);
    res.status(500).json({ error: 'Failed to delete card' });
  }
});

module.exports = router;
