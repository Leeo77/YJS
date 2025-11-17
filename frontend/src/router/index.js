import { createRouter, createWebHistory } from 'vue-router';
import { useAuthStore } from '../stores/auth';
import CardList from '../views/CardList.vue';
import TagList from '../views/TagList.vue';
import KnowledgeGraph from '../views/KnowledgeGraph.vue';
import AIAssistant from '../views/AIAssistant.vue';
import Login from '../views/Login.vue';
import Register from '../views/Register.vue';

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: { public: true }
  },
  {
    path: '/register',
    name: 'Register',
    component: Register,
    meta: { public: true }
  },
  {
    path: '/',
    name: 'CardList',
    component: CardList,
    meta: { requiresAuth: true }
  },
  {
    path: '/tags',
    name: 'TagList',
    component: TagList,
    meta: { requiresAuth: true }
  },
  {
    path: '/graph',
    name: 'KnowledgeGraph',
    component: KnowledgeGraph,
    meta: { requiresAuth: true }
  },
  {
    path: '/ai',
    name: 'AIAssistant',
    component: AIAssistant,
    meta: { requiresAuth: true }
  }
];

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes
});

// 路由守卫
router.beforeEach((to, from, next) => {
  const authStore = useAuthStore();
  
  if (to.meta.requiresAuth && !authStore.isLoggedIn) {
    // 需要登录但未登录，跳转到登录页
    next({ name: 'Login' });
  } else if (to.meta.public && authStore.isLoggedIn) {
    // 已登录但访问登录/注册页，跳转到首页
    next({ name: 'CardList' });
  } else {
    next();
  }
});

export default router;
