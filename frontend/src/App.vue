<script setup>
import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import AppIcon from './components/AppIcon.vue'
import { logout as logoutApi } from './api/auth'
import { markLoggedOut } from './utils/authState'

const route = useRoute()
const router = useRouter()
const loggingOut = ref(false)
const viewKey = ref(0)

const navigation = [
  { name: 'chat', label: '对话', icon: 'chat', tone: 'blue', to: '/chat' },
  { name: 'list', label: '知识库', icon: 'library', tone: 'violet', to: '/' },
  { name: 'review', label: '今日复习', icon: 'review', tone: 'orange', to: '/review' }
]

watch(() => route.name, (name) => {
  if (name === 'login') viewKey.value++
})

const logout = async () => {
  if (loggingOut.value) return
  loggingOut.value = true
  try {
    await logoutApi()
  } catch (error) {
    console.warn('退出接口调用失败，仍清除本地登录态', error)
  } finally {
    markLoggedOut()
    loggingOut.value = false
    router.replace({ name: 'login' })
  }
}
</script>

<template>
  <div
      class="app-shell"
      :class="{ 'app-shell-public': route.meta.hideHeader }"
  >
    <aside v-if="!route.meta.hideHeader" class="app-sidebar">
      <router-link class="app-brand" to="/">
        <span class="app-brand-name">个人知识库</span>
      </router-link>

      <div class="nav-label">工作区</div>
      <nav class="sidebar-nav" aria-label="主要导航">
        <router-link
            v-for="item in navigation"
            :key="item.name"
            :to="item.to"
            class="nav-item"
        >
          <span class="nav-icon" :class="item.tone"><AppIcon :name="item.icon" :size="17" /></span>
          <span>{{ item.label }}</span>
        </router-link>
      </nav>

      <div class="sidebar-context">
        <span class="context-label">当前空间</span>
        <strong>我的知识工作台</strong>
      </div>

      <div class="sidebar-footer">
        <div class="sidebar-user">
          <span class="avatar">我</span>
          <span>
            <strong>个人空间</strong>
            <small>已安全登录</small>
          </span>
        </div>
        <button class="logout-btn" type="button" :disabled="loggingOut" @click="logout">
          <AppIcon name="logout" :size="17" />
          {{ loggingOut ? '退出中' : '退出' }}
        </button>
      </div>
    </aside>

    <div v-if="!route.meta.hideHeader" class="mobile-topbar">
      <router-link to="/" class="mobile-brand">个人知识库</router-link>
      <button class="mobile-logout" type="button" :disabled="loggingOut" @click="logout">
        {{ loggingOut ? '退出中' : '退出' }}
      </button>
    </div>

    <main class="app-main" :class="{ 'app-main-public': route.meta.hideHeader }">
      <router-view v-slot="{ Component }">
        <keep-alive include="AgentChat" :max="1">
          <component :is="Component" :key="viewKey" />
        </keep-alive>
      </router-view>
    </main>

    <nav v-if="!route.meta.hideHeader" class="mobile-nav" aria-label="移动端导航">
      <router-link
          v-for="item in navigation"
          :key="item.name"
          :to="item.to"
          class="mobile-nav-item"
      >
        <span class="mobile-nav-icon" :class="item.tone"><AppIcon :name="item.icon" :size="17" /></span>
        <span>{{ item.label }}</span>
      </router-link>
    </nav>
  </div>
</template>

<style scoped>
.app-shell {
  min-height: 100vh;
  display: flex;
  background: var(--color-surface);
  color: var(--color-ink);
}

.app-sidebar {
  position: sticky;
  top: 0;
  width: 236px;
  height: 100vh;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  padding: 24px 14px 18px;
  border-right: 1px solid rgba(93, 105, 125, 0.1);
  background: var(--color-sidebar);
  color: var(--color-ink-soft);
}

.app-brand {
  display: flex;
  align-items: center;
  padding: 4px 12px 24px;
  text-decoration: none;
}

.app-brand-name {
  color: #232a36;
  font-size: 16px;
  font-weight: 700;
}

.nav-label {
  padding: 0 12px;
  margin: 10px 0 8px;
  color: #929baa;
  font-size: 11px;
  font-weight: 600;
}

.sidebar-nav {
  display: grid;
  gap: 4px;
}

.nav-item {
  min-height: 42px;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 0 10px;
  border-radius: 8px;
  color: #626c7c;
  font-size: 13px;
  font-weight: 550;
  text-decoration: none;
  transition: background 0.16s ease, color 0.16s ease, box-shadow 0.16s ease;
}

.nav-item:hover {
  background: rgba(255, 255, 255, 0.6);
  color: #364050;
}

.nav-item.router-link-active {
  background: #ffffff;
  color: #263144;
  font-weight: 650;
  box-shadow: 0 1px 3px rgba(50, 65, 92, 0.09), 0 0 0 1px rgba(100, 113, 136, 0.06);
}

.nav-icon {
  width: 26px;
  height: 26px;
  display: grid;
  place-items: center;
  flex-shrink: 0;
  border-radius: 7px;
}

.nav-icon.blue {
  background: #dce8ff;
  color: #356df3;
}

.nav-icon.violet {
  background: #eae4ff;
  color: #6c55ca;
}

.nav-icon.orange {
  background: #ffe7d1;
  color: #bd7118;
}

.sidebar-context {
  display: grid;
  gap: 4px;
  margin-top: 24px;
  padding: 0 12px;
  color: #8b95a5;
  font-size: 11px;
  line-height: 1.5;
}

.sidebar-context strong {
  color: #5e6878;
  font-size: 12px;
  font-weight: 600;
}

.context-label {
  color: #99a1af;
  font-size: 11px;
  font-weight: 600;
}

.sidebar-footer {
  margin-top: auto;
  padding-top: 14px;
  border-top: 1px solid rgba(92, 104, 124, 0.12);
}

.sidebar-user {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 0 8px 11px;
}

.sidebar-user strong,
.sidebar-user small {
  display: block;
}

.sidebar-user strong {
  color: #3e4859;
  font-size: 12px;
  font-weight: 650;
}

.sidebar-user small {
  margin-top: 1px;
  color: #8b95a5;
  font-size: 11px;
}

.avatar {
  width: 32px;
  height: 32px;
  display: grid;
  place-items: center;
  flex-shrink: 0;
  border-radius: 50%;
  background: #dbe7ff;
  color: #315bc9;
  font-size: 11px;
  font-weight: 700;
}

.logout-btn {
  width: 100%;
  min-height: 36px;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 0 10px;
  border: 0;
  border-radius: 7px;
  background: transparent;
  color: #808a99;
  cursor: pointer;
  font-size: 12px;
}

.logout-btn:hover {
  background: rgba(255, 255, 255, 0.62);
  color: #3b4556;
}

.app-main {
  flex: 1;
  min-width: 0;
  min-height: 100vh;
  padding: 30px 34px 42px;
  background: var(--color-surface);
}

.app-main-public {
  min-height: 100vh;
  padding: 0;
}

.mobile-topbar,
.mobile-nav {
  display: none;
}

@media (max-width: 760px) {
  .app-shell {
    display: block;
    padding-top: 56px;
  }

  .app-sidebar {
    display: none;
  }

  .mobile-topbar {
    position: fixed;
    inset: 0 0 auto;
    z-index: 30;
    height: 56px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 18px;
    border-bottom: 1px solid var(--color-line);
    background: rgba(255, 255, 255, 0.95);
    backdrop-filter: blur(12px);
  }

  .mobile-brand {
    color: var(--color-ink);
    font-size: 15px;
    font-weight: 700;
    text-decoration: none;
  }

  .mobile-logout {
    border: 0;
    background: transparent;
    color: var(--color-muted);
    font-size: 12px;
  }

  .app-main {
    min-height: calc(100vh - 56px);
    padding: 20px 16px 88px;
  }

  .app-main-public {
    min-height: 100vh;
    padding: 0;
  }

  .mobile-nav {
    position: fixed;
    inset: auto 0 0;
    z-index: 30;
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    padding: 7px 10px calc(7px + env(safe-area-inset-bottom));
    border-top: 1px solid var(--color-line);
    background: rgba(255, 255, 255, 0.97);
    backdrop-filter: blur(14px);
  }

  .mobile-nav-item {
    min-height: 48px;
    display: grid;
    place-items: center;
    gap: 3px;
    color: var(--color-muted);
    font-size: 11px;
    text-decoration: none;
  }

  .mobile-nav-item.router-link-active {
    color: var(--color-primary);
    font-weight: 650;
  }

  .mobile-nav-icon {
    width: 25px;
    height: 25px;
    display: grid;
    place-items: center;
    border-radius: 7px;
  }

  .mobile-nav-icon.blue {
    background: #dce8ff;
    color: #356df3;
  }

  .mobile-nav-icon.violet {
    background: #eae4ff;
    color: #6c55ca;
  }

  .mobile-nav-icon.orange {
    background: #ffe7d1;
    color: #bd7118;
  }
}
</style>
