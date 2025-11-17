<template>
  <div id="app">
    <!-- 未登录状态：只显示路由内容 -->
    <router-view v-if="!authStore.isLoggedIn" />

    <!-- 已登录状态：显示完整布局 -->
    <el-container v-else>
      <el-header>
        <div class="header-content">
          <h1>📚 知识卡片管理系统</h1>
          <el-menu 
            :default-active="activeMenu" 
            mode="horizontal" 
            :ellipsis="false"
            router
          >
            <el-menu-item index="/">
              <el-icon><Document /></el-icon>
              <span>卡片列表</span>
            </el-menu-item>
            <el-menu-item index="/tags">
              <el-icon><CollectionTag /></el-icon>
              <span>标签管理</span>
            </el-menu-item>
            <el-menu-item index="/graph">
              <el-icon><Connection /></el-icon>
              <span>知识图谱</span>
            </el-menu-item>
            <el-menu-item index="/ai">
              <el-icon><MagicStick /></el-icon>
              <span>AI精灵</span>
            </el-menu-item>
          </el-menu>
          <div class="user-menu">
            <el-dropdown>
              <span class="user-dropdown">
                <el-icon><User /></el-icon>
                {{ authStore.user?.username || '用户' }}
                <el-icon class="el-icon--right"><ArrowDown /></el-icon>
              </span>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item disabled>
                    {{ authStore.user?.email }}
                  </el-dropdown-item>
                  <el-dropdown-item divided @click="handleLogout">
                    <el-icon><SwitchButton /></el-icon>
                    退出登录
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
        </div>
      </el-header>
      <el-main>
        <router-view />
      </el-main>
    </el-container>

    <!-- 主题控制按钮 -->
    <div v-if="authStore.isLoggedIn" class="theme-controls">
      <el-button 
        circle 
        size="large"
        :type="themeStore.musicEnabled ? 'primary' : 'info'"
        @click="themeStore.toggleMusic()"
        class="control-btn music-btn"
        title="音乐开关"
      >
        <el-icon :size="20">
          <component :is="themeStore.musicEnabled ? 'VideoPlay' : 'VideoPause'" />
        </el-icon>
      </el-button>
      
      <el-dropdown trigger="click" @command="themeStore.switchTheme">
        <el-button 
          circle 
          size="large"
          type="warning"
          class="control-btn theme-btn"
          title="切换主题"
        >
          <el-icon :size="20"><Brush /></el-icon>
        </el-button>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item command="theme1">🌿 清新自然</el-dropdown-item>
            <el-dropdown-item command="theme2">💎 科技蓝调</el-dropdown-item>
            <el-dropdown-item command="theme3">🌙 温暖夜色</el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </div>
  </div>
</template>

<script>
import { ref, watch, onMounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import { useAuthStore } from './stores/auth';
import { useThemeStore } from './stores/theme';

export default {
  name: 'App',
  setup() {
    const route = useRoute();
    const router = useRouter();
    const authStore = useAuthStore();
    const themeStore = useThemeStore();
    const activeMenu = ref(route.path);

    watch(() => route.path, (newPath) => {
      activeMenu.value = newPath;
    });

    const handleLogout = () => {
      authStore.logout();
      ElMessage.success('已退出登录');
      router.push('/login');
    };

    onMounted(() => {
      // 初始化认证状态
      authStore.initAuth();
      // 初始化主题
      themeStore.initTheme();
    });

    return {
      activeMenu,
      authStore,
      themeStore,
      handleLogout
    };
  }
};
</script>

<style>
:root {
  --primary-color: #409EFF;
  --bg-color: #f5f7fa;
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  background-size: cover;
  background-position: center;
  background-attachment: fixed;
  background-repeat: no-repeat;
  transition: background-image 0.5s ease-in-out;
}

#app {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  color: #2c3e50;
  height: 100vh;
}

.el-container {
  height: 100%;
}

.el-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 0 30px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  height: 70px;
}

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 100%;
  gap: 30px;
}

.header-content h1 {
  font-size: 28px;
  margin: 0;
  flex-shrink: 0;
  font-weight: 700;
  text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.2);
}

.user-menu {
  margin-left: auto;
  color: white;
}

.user-dropdown {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  padding: 10px 16px;
  border-radius: 8px;
  transition: all 0.3s ease;
  font-size: 16px;
  font-weight: 600;
  color: #ffffff;
  text-shadow: 1px 1px 2px rgba(0, 0, 0, 0.3);
}

.user-dropdown:hover {
  background-color: rgba(255, 255, 255, 0.25);
  transform: translateY(-2px);
}

.el-menu--horizontal {
  border-bottom: none;
  background-color: transparent;
}

.el-menu--horizontal .el-menu-item {
  color: white;
  border-bottom: 3px solid transparent;
  font-size: 16px;
  font-weight: 500;
  padding: 0 20px;
  transition: all 0.3s ease;
}

.el-menu--horizontal .el-menu-item:hover,
.el-menu--horizontal .el-menu-item.is-active {
  background-color: rgba(255, 255, 255, 0.2);
  border-bottom-color: white;
  transform: translateY(-2px);
}

.el-main {
  background-color: rgba(245, 247, 250, 0.95);
  padding: 20px;
  overflow-y: auto;
}

/* 主题控制按钮 */
.theme-controls {
  position: fixed;
  bottom: 30px;
  right: 30px;
  display: flex;
  flex-direction: column;
  gap: 15px;
  z-index: 1000;
}

.control-btn {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  transition: all 0.3s ease;
}

.control-btn:hover {
  transform: translateY(-3px);
  box-shadow: 0 6px 16px rgba(0, 0, 0, 0.2);
}

.music-btn {
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.05);
  }
}
</style>
