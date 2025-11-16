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
  </div>
</template>

<script>
import { ref, watch, onMounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import { useAuthStore } from './stores/auth';

export default {
  name: 'App',
  setup() {
    const route = useRoute();
    const router = useRouter();
    const authStore = useAuthStore();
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
    });

    return {
      activeMenu,
      authStore,
      handleLogout
    };
  }
};
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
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
  background-color: #409eff;
  color: white;
  padding: 0 20px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 100%;
  gap: 20px;
}

.header-content h1 {
  font-size: 24px;
  margin: 0;
  flex-shrink: 0;
}

.user-menu {
  margin-left: auto;
  color: white;
}

.user-dropdown {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  padding: 8px 12px;
  border-radius: 4px;
  transition: background-color 0.3s;
}

.user-dropdown:hover {
  background-color: rgba(255, 255, 255, 0.2);
}

.el-menu--horizontal {
  border-bottom: none;
  background-color: transparent;
}

.el-menu--horizontal .el-menu-item {
  color: white;
  border-bottom: 2px solid transparent;
}

.el-menu--horizontal .el-menu-item:hover,
.el-menu--horizontal .el-menu-item.is-active {
  background-color: rgba(255, 255, 255, 0.2);
  border-bottom-color: white;
}

.el-main {
  background-color: #f5f7fa;
  padding: 20px;
  overflow-y: auto;
}
</style>
