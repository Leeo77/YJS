const express = require('express');
const router = express.Router();
const db = require('../config/database');
const { authenticateToken } = require('../middleware/auth');

// 获取当前用户的知识图谱数据
router.get('/', authenticateToken, async (req, res) => {
  try {
    const userId = req.user.userId;
    
    // 获取当前用户的所有卡片和标签
    const [cards] = await db.query('SELECT id, title FROM cards WHERE user_id = ?', [userId]);
    
    const [tags] = await db.query(`
      SELECT DISTINCT t.id, t.name 
      FROM tags t
      INNER JOIN card_tags ct ON t.id = ct.tag_id
      INNER JOIN cards c ON ct.card_id = c.id
      WHERE c.user_id = ?
    `, [userId]);
    
    const [relations] = await db.query(`
      SELECT ct.card_id, ct.tag_id 
      FROM card_tags ct
      INNER JOIN cards c ON ct.card_id = c.id
      WHERE c.user_id = ?
    `, [userId]);

    // 构建节点
    const nodes = [
      ...cards.map(card => ({
        id: `card-${card.id}`,
        label: card.title,
        type: 'card',
        size: 30
      })),
      ...tags.map(tag => ({
        id: `tag-${tag.id}`,
        label: tag.name,
        type: 'tag',
        size: 20
      }))
    ];

    // 构建边
    const edges = relations.map((rel, index) => ({
      id: `edge-${index}`,
      source: `card-${rel.card_id}`,
      target: `tag-${rel.tag_id}`
    }));

    res.json({
      nodes,
      edges
    });
  } catch (error) {
    console.error('Error fetching graph data:', error);
    res.status(500).json({ error: 'Failed to fetch graph data' });
  }
});

// 获取指定卡片的关联图谱
router.get('/card/:id', authenticateToken, async (req, res) => {
  try {
    const cardId = req.params.id;
    const userId = req.user.userId;

    // 获取该卡片的标签（验证所有权）
    const [cardTags] = await db.query(
      `SELECT t.id, t.name 
       FROM tags t 
       INNER JOIN card_tags ct ON t.id = ct.tag_id 
       INNER JOIN cards c ON ct.card_id = c.id
       WHERE ct.card_id = ? AND c.user_id = ?`,
      [cardId, userId]
    );

    if (cardTags.length === 0) {
      return res.json({ nodes: [], edges: [] });
    }

    const tagIds = cardTags.map(t => t.id);

    // 获取拥有相同标签的当前用户的其他卡片
    const [relatedCards] = await db.query(
      `SELECT DISTINCT c.id, c.title 
       FROM cards c 
       INNER JOIN card_tags ct ON c.id = ct.card_id 
       WHERE ct.tag_id IN (?) AND c.id != ? AND c.user_id = ?`,
      [tagIds, cardId, userId]
    );

    // 获取中心卡片信息
    const [centerCard] = await db.query(
      'SELECT id, title FROM cards WHERE id = ? AND user_id = ?',
      [cardId, userId]
    );

    // 构建节点
    const nodes = [
      {
        id: `card-${centerCard[0].id}`,
        label: centerCard[0].title,
        type: 'card',
        size: 40,
        center: true
      },
      ...cardTags.map(tag => ({
        id: `tag-${tag.id}`,
        label: tag.name,
        type: 'tag',
        size: 25
      })),
      ...relatedCards.map(card => ({
        id: `card-${card.id}`,
        label: card.title,
        type: 'card',
        size: 30
      }))
    ];

    // 构建边（中心卡片到标签）
    const edges = cardTags.map((tag, index) => ({
      id: `edge-center-${index}`,
      source: `card-${centerCard[0].id}`,
      target: `tag-${tag.id}`
    }));

    // 添加关联卡片到标签的边
    for (const card of relatedCards) {
      const [cardTagRels] = await db.query(
        `SELECT tag_id FROM card_tags WHERE card_id = ? AND tag_id IN (?)`,
        [card.id, tagIds]
      );
      
      cardTagRels.forEach((rel, index) => {
        edges.push({
          id: `edge-${card.id}-${rel.tag_id}-${index}`,
          source: `card-${card.id}`,
          target: `tag-${rel.tag_id}`
        });
      });
    }

    res.json({ nodes, edges });
  } catch (error) {
    console.error('Error fetching card graph:', error);
    res.status(500).json({ error: 'Failed to fetch card graph' });
  }
});

module.exports = router;
