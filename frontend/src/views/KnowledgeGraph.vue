<template>
  <div class="knowledge-graph">
    <el-card>
      <template #header>
        <div class="card-header">
          <h2>知识图谱</h2>
          <el-button @click="loadGraph" :icon="Refresh" :loading="loading">
            刷新
          </el-button>
        </div>
      </template>

      <div class="graph-controls">
        <el-radio-group v-model="viewMode" @change="handleViewModeChange">
          <el-radio-button label="all">全局视图</el-radio-button>
          <el-radio-button label="card">卡片关联</el-radio-button>
        </el-radio-group>

        <el-select
          v-if="viewMode === 'card'"
          v-model="selectedCardId"
          placeholder="选择卡片"
          filterable
          @change="handleCardSelect"
          style="width: 300px; margin-left: 20px;"
        >
          <el-option
            v-for="card in cardOptions"
            :key="card.id"
            :label="card.title"
            :value="card.id"
          />
        </el-select>
      </div>

      <div ref="graphContainer" class="graph-container"></div>

      <div class="graph-legend">
        <div class="legend-item">
          <span class="legend-color" style="background-color: #409eff;"></span>
          <span>卡片</span>
        </div>
        <div class="legend-item">
          <span class="legend-color" style="background-color: #67c23a;"></span>
          <span>标签</span>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script>
import { ref, onMounted, nextTick } from 'vue';
import { ElMessage } from 'element-plus';
import { Refresh } from '@element-plus/icons-vue';
import * as d3 from 'd3';
import api from '../api';

export default {
  name: 'KnowledgeGraph',
  components: { Refresh },
  setup() {
    const graphContainer = ref(null);
    const loading = ref(false);
    const viewMode = ref('all');
    const selectedCardId = ref(null);
    const cardOptions = ref([]);
    let simulation = null;

    const loadCardOptions = async () => {
      try {
        const response = await api.getCards(1, 1000);
        cardOptions.value = response.data.map(card => ({
          id: card.id,
          title: card.title
        }));
      } catch (error) {
        console.error('加载卡片选项失败:', error);
      }
    };

    const loadGraph = async () => {
      loading.value = true;
      try {
        let data;
        if (viewMode.value === 'all') {
          data = await api.getGraphData();
        } else if (selectedCardId.value) {
          data = await api.getCardGraph(selectedCardId.value);
        } else {
          ElMessage.warning('请先选择一个卡片');
          loading.value = false;
          return;
        }

        await nextTick();
        renderGraph(data);
      } catch (error) {
        ElMessage.error('加载图谱数据失败');
      } finally {
        loading.value = false;
      }
    };

    const renderGraph = (data) => {
      if (!graphContainer.value) return;

      // 清空容器
      d3.select(graphContainer.value).selectAll('*').remove();

      const width = graphContainer.value.clientWidth;
      const height = 600;

      const svg = d3.select(graphContainer.value)
        .append('svg')
        .attr('width', width)
        .attr('height', height)
        .attr('viewBox', [0, 0, width, height]);

      // 创建力导向图
      simulation = d3.forceSimulation(data.nodes)
        .force('link', d3.forceLink(data.edges).id(d => d.id).distance(100))
        .force('charge', d3.forceManyBody().strength(-300))
        .force('center', d3.forceCenter(width / 2, height / 2))
        .force('collision', d3.forceCollide().radius(d => d.size + 10));

      // 添加缩放功能
      const g = svg.append('g');
      svg.call(d3.zoom()
        .scaleExtent([0.1, 4])
        .on('zoom', (event) => {
          g.attr('transform', event.transform);
        }));

      // 绘制连线
      const link = g.append('g')
        .selectAll('line')
        .data(data.edges)
        .join('line')
        .attr('stroke', '#999')
        .attr('stroke-opacity', 0.6)
        .attr('stroke-width', 2);

      // 绘制节点
      const node = g.append('g')
        .selectAll('g')
        .data(data.nodes)
        .join('g')
        .call(drag(simulation));

      node.append('circle')
        .attr('r', d => d.size || 20)
        .attr('fill', d => d.type === 'card' ? '#409eff' : '#67c23a')
        .attr('stroke', d => d.center ? '#ff6b6b' : '#fff')
        .attr('stroke-width', d => d.center ? 4 : 2);

      // 添加标签
      node.append('text')
        .text(d => d.label)
        .attr('x', 0)
        .attr('y', d => (d.size || 20) + 15)
        .attr('text-anchor', 'middle')
        .attr('font-size', '12px')
        .attr('fill', '#333');

      // 添加提示
      node.append('title')
        .text(d => `${d.type === 'card' ? '卡片' : '标签'}: ${d.label}`);

      // 更新位置
      simulation.on('tick', () => {
        link
          .attr('x1', d => d.source.x)
          .attr('y1', d => d.source.y)
          .attr('x2', d => d.target.x)
          .attr('y2', d => d.target.y);

        node.attr('transform', d => `translate(${d.x},${d.y})`);
      });
    };

    const drag = (simulation) => {
      function dragstarted(event) {
        if (!event.active) simulation.alphaTarget(0.3).restart();
        event.subject.fx = event.subject.x;
        event.subject.fy = event.subject.y;
      }

      function dragged(event) {
        event.subject.fx = event.x;
        event.subject.fy = event.y;
      }

      function dragended(event) {
        if (!event.active) simulation.alphaTarget(0);
        event.subject.fx = null;
        event.subject.fy = null;
      }

      return d3.drag()
        .on('start', dragstarted)
        .on('drag', dragged)
        .on('end', dragended);
    };

    const handleViewModeChange = () => {
      if (viewMode.value === 'all') {
        selectedCardId.value = null;
        loadGraph();
      }
    };

    const handleCardSelect = () => {
      loadGraph();
    };

    onMounted(() => {
      loadCardOptions();
      loadGraph();
    });

    return {
      graphContainer,
      loading,
      viewMode,
      selectedCardId,
      cardOptions,
      loadGraph,
      handleViewModeChange,
      handleCardSelect,
      Refresh
    };
  }
};
</script>

<style scoped>
.knowledge-graph {
  max-width: 1400px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header h2 {
  margin: 0;
}

.graph-controls {
  margin-bottom: 20px;
  display: flex;
  align-items: center;
}

.graph-container {
  width: 100%;
  height: 600px;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  background-color: #fafafa;
  overflow: hidden;
}

.graph-legend {
  display: flex;
  justify-content: center;
  gap: 30px;
  margin-top: 20px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.legend-color {
  width: 20px;
  height: 20px;
  border-radius: 50%;
  border: 2px solid #fff;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}
</style>
