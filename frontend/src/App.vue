<script setup lang="ts">
import { RouterView } from 'vue-router'
import { ref } from 'vue'

const activeTab = ref('home')

const tabs = [
  { key: 'home', label: '数据概览', path: '/' },
  { key: 'spatiotemporal', label: '时空分析', path: '/spatiotemporal' },
  { key: 'univariate', label: '单变量分析', path: '/univariate' },
  { key: 'multivariate', label: '多变量分析', path: '/multivariate' }
]

const setActiveTab = (key: string) => {
  activeTab.value = key
}
</script>

<template>
  <div id="app">
    <!-- 导航栏 -->
    <nav class="navbar">
      <div class="nav-container">
        <div class="nav-brand">
          <h1>广告违规数据va系统</h1>
        </div>
        <div class="nav-tabs">
          <router-link 
            v-for="tab in tabs" 
            :key="tab.key"
            :to="tab.path"
            :class="['nav-tab', { active: activeTab === tab.key }]"
            @click="setActiveTab(tab.key)"
          >
            {{ tab.label }}
          </router-link>
        </div>
      </div>
    </nav>

    <!-- 主内容区域 -->
    <main class="main-content">
      <RouterView />
    </main>
  </div>
</template>

<style>
/* 全局重置样式 - 强制稳定显示 */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html {
  height: 100%;
  width: 100%;
  overflow-x: hidden;
  overflow-y: auto;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Helvetica Neue', Arial, sans-serif;
  background: #ffffff;
  color: #000000;
  position: relative;
}

body {
  margin: 0;
  padding: 0;
  width: 100%;
  min-height: 100vh;
  overflow-x: hidden;
  overflow-y: auto;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Helvetica Neue', Arial, sans-serif;
  background: #ffffff;
  color: #000000;
  position: relative;
}

#app {
  width: 100%;
  min-height: 100vh;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  position: relative;
  overflow-x: hidden;
  overflow-y: visible;
}

/* 导航栏样式 */
.navbar {
  background: #000000;
  color: #ffffff;
  width: 100%;
  position: relative;
  z-index: 1000;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  height: 64px;
}

.nav-container {
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 24px;
  height: 64px;
}

.nav-brand h1 {
  font-size: 1.5rem;
  font-weight: 700;
  color: #ffffff;
  margin: 0;
  letter-spacing: -0.025em;
}

.nav-tabs {
  display: flex;
  gap: 0;
}

.nav-tab {
  color: #ffffff;
  text-decoration: none;
  padding: 16px 24px;
  font-weight: 500;
  font-size: 0.875rem;
  transition: all 0.2s ease;
  border-bottom: 3px solid transparent;
  position: relative;
}

.nav-tab:hover {
  background: #1a1a1a;
  color: #ffffff;
}

.nav-tab.active {
  background: #1a1a1a;
  border-bottom-color: #ffffff;
  color: #ffffff;
}

/* 主内容区域 */
.main-content {
  width: 100%;
  background: #ffffff;
  flex: 1;
  display: flex;
  flex-direction: column;
  position: relative;
  z-index: 1;
  min-height: 0;
  overflow-x: hidden;
  overflow-y: visible;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .nav-container {
    max-width: 100%;
    padding: 0 20px;
  }
}

@media (max-width: 768px) {
  .navbar {
    height: 56px;
  }
  
  .nav-container {
    padding: 0 16px;
    height: 56px;
  }
  
  .main-content {
    flex: 1;
  }
  
  .nav-brand h1 {
    font-size: 1.25rem;
  }
  
  .nav-tabs {
    gap: 0;
  }
  
  .nav-tab {
    padding: 12px 16px;
    font-size: 0.8rem;
  }
}

@media (max-width: 480px) {
  .navbar {
    height: 48px;
  }
  
  .nav-container {
    padding: 0 12px;
    height: 48px;
  }
  
  .main-content {
    flex: 1;
  }
  
  .nav-brand h1 {
    font-size: 1.125rem;
  }
  
  .nav-tab {
    padding: 10px 12px;
    font-size: 0.75rem;
  }
}
</style>
