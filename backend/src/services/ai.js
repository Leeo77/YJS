const axios = require('axios');

const DEEPSEEK_API_KEY = process.env.DEEPSEEK_API_KEY;
const DEEPSEEK_API_URL = process.env.DEEPSEEK_API_URL || 'https://api.deepseek.com/v1/chat/completions';

// 调用 DeepSeek API
async function callDeepSeekAPI(messages, maxTokens = 1000) {
  try {
    const response = await axios.post(
      DEEPSEEK_API_URL,
      {
        model: 'deepseek-chat',
        messages: messages,
        max_tokens: maxTokens,
        temperature: 0.7
      },
      {
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${DEEPSEEK_API_KEY}`
        },
        timeout: 30000
      }
    );

    return response.data.choices[0].message.content;
  } catch (error) {
    console.error('DeepSeek API Error:', error.response?.data || error.message);
    throw new Error('AI服务调用失败，请稍后重试');
  }
}

// 生成知识卡片
async function generateKnowledgeCards(query, count = 1) {
  const prompt = `你是一个知识管理助手。用户想了解关于"${query}"的知识。

请生成 ${count} 张知识卡片，每张卡片包含：
1. 标题（简洁明了，10-20字）
2. 内容（核心知识点，100-200字，要准确、实用）
3. 标签（3-5个相关标签，用逗号分隔）

请严格按照以下JSON格式返回（不要添加任何其他文字）：
[
  {
    "title": "卡片标题",
    "content": "卡片内容",
    "tags": ["标签1", "标签2", "标签3"]
  }
]`;

  const messages = [
    {
      role: 'system',
      content: '你是一个专业的知识管理助手，擅长整理和提炼知识要点。'
    },
    {
      role: 'user',
      content: prompt
    }
  ];

  const response = await callDeepSeekAPI(messages, 2000);
  
  try {
    // 提取 JSON 内容
    const jsonMatch = response.match(/\[[\s\S]*\]/);
    if (!jsonMatch) {
      throw new Error('返回格式错误');
    }
    
    const cards = JSON.parse(jsonMatch[0]);
    
    // 验证卡片格式
    if (!Array.isArray(cards) || cards.length === 0) {
      throw new Error('生成的卡片数据格式错误');
    }
    
    return cards.map(card => ({
      title: card.title || '未命名卡片',
      content: card.content || '',
      tags: Array.isArray(card.tags) ? card.tags : []
    }));
  } catch (error) {
    console.error('Parse error:', error);
    throw new Error('AI返回数据解析失败');
  }
}

// 总结标签内容
async function summarizeTagContent(tagName, cards) {
  if (!cards || cards.length === 0) {
    throw new Error('该标签下没有卡片');
  }

  // 整合所有卡片内容
  const allContent = cards.map((card, index) => 
    `卡片${index + 1}：${card.title}\n${card.content}`
  ).join('\n\n');

  const prompt = `你是一个知识总结专家。以下是标签"${tagName}"下的所有知识卡片内容：

${allContent}

请对以上内容进行总结，要求：
1. 提取核心要点（3-5个）
2. 概括整体知识框架
3. 指出内容之间的关联
4. 字数控制在300-500字

请直接返回总结内容，不要添加额外的说明文字。`;

  const messages = [
    {
      role: 'system',
      content: '你是一个专业的知识总结专家，擅长从多个知识点中提炼核心要点和知识框架。'
    },
    {
      role: 'user',
      content: prompt
    }
  ];

  const summary = await callDeepSeekAPI(messages, 1500);
  
  return {
    tagName,
    cardCount: cards.length,
    summary: summary.trim()
  };
}

module.exports = {
  generateKnowledgeCards,
  summarizeTagContent
};
