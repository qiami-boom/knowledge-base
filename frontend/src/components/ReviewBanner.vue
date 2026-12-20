<script setup>
import { ref, onMounted } from 'vue'
import { getDueCards } from '../api/review'
import { describeError } from '../utils/error'
import AppIcon from './AppIcon.vue'

const count = ref(0)
const loading = ref(true)
const errorMsg = ref('')

const load = async () => {
  loading.value = true
  errorMsg.value = ''
  try {
    const cards = await getDueCards()
    count.value = cards.length
  } catch (error) {
    console.error('获取待复习数量失败:', error)
    errorMsg.value = describeError(error, '复习数据加载失败')
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<template>
  <section
      class="review-banner"
      :class="{ done: !loading && !errorMsg && count === 0 }"
  >
    <span class="review-icon"><AppIcon name="review" :size="20" /></span>

    <div class="review-copy">
      <div class="review-title-row">
        <h2>{{ count > 0 ? '今天有知识需要复习' : '今天的复习已经完成' }}</h2>
        <span v-if="!loading && !errorMsg && count > 0" class="review-count">{{ count }} 张待复习</span>
      </div>
      <p v-if="loading" class="sub">正在统计待复习卡片…</p>
      <p v-else-if="errorMsg" class="sub error">
        {{ errorMsg }}
        <button class="retry" type="button" @click="load">重试</button>
      </p>
      <p v-else-if="count > 0" class="sub">先主动回忆，再翻看答案；每次自评都会决定下次出现的时间。</p>
      <p v-else class="sub">可以继续整理新知识，或者再回看一轮。</p>
    </div>

    <div class="review-progress" aria-hidden="true">
      <span v-for="index in 7" :key="index" :class="{ active: index <= 3, current: index === 4 }"></span>
    </div>

    <router-link
        v-if="!loading && !errorMsg"
        to="/review"
        class="review-link"
    >
      {{ count > 0 ? '开始复习' : '再看看' }}
      <AppIcon name="arrow-right" :size="15" />
    </router-link>
  </section>
</template>

<style scoped>
.review-banner {
  min-height: 94px;
  display: flex;
  align-items: center;
  gap: 18px;
  padding: 18px 20px;
  border: 1px solid #dbe7ff;
  border-radius: 10px;
  background: #f3f7ff;
  color: var(--color-ink);
}

.review-banner.done {
  border-color: var(--color-line);
  background: var(--color-surface-soft);
}

.review-icon {
  width: 40px;
  height: 40px;
  display: grid;
  place-items: center;
  flex-shrink: 0;
  border-radius: 10px;
  background: #dce8ff;
  color: #356df3;
}

.review-banner.done .review-icon {
  background: #e8edf4;
  color: #748096;
}

.review-copy {
  flex: 1;
  min-width: 0;
}

.review-title-row {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

h2 {
  margin: 0;
  color: #263044;
  font-size: 16px;
  font-weight: 650;
  line-height: 1.4;
}

.review-count {
  padding: 2px 8px;
  border-radius: 999px;
  background: #ffffff;
  color: #356df3;
  font-size: 11px;
  font-weight: 650;
}

.sub {
  margin: 5px 0 0;
  color: #6d7a8d;
  font-size: 12px;
  line-height: 1.55;
}

.sub.error {
  color: var(--color-danger);
}

.retry {
  margin-left: 8px;
  padding: 2px 8px;
  border: 1px solid #d8e4fb;
  border-radius: 6px;
  background: #ffffff;
  color: #356df3;
  cursor: pointer;
  font-size: 11px;
  font-weight: 600;
}

.review-progress {
  width: 180px;
  display: flex;
  gap: 6px;
  flex-shrink: 0;
}

.review-progress span {
  flex: 1;
  height: 6px;
  border-radius: 999px;
  background: #dfe7f5;
}

.review-progress span.active {
  background: #9ab8ff;
}

.review-progress span.current {
  background: #f4b35e;
}

.review-banner.done .review-progress span {
  background: #dfe5ee;
}

.review-link {
  min-height: 38px;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 0 15px;
  border-radius: 8px;
  background: #356df3;
  color: #ffffff;
  font-size: 12px;
  font-weight: 650;
  text-decoration: none;
  white-space: nowrap;
  box-shadow: 0 6px 14px rgba(53, 109, 243, 0.18);
}

.review-link:hover {
  background: #2558d4;
}

.review-banner.done .review-link {
  border: 1px solid var(--color-line-strong);
  background: #ffffff;
  color: var(--color-ink-soft);
  box-shadow: none;
}

@media (max-width: 900px) {
  .review-banner {
    align-items: flex-start;
    flex-wrap: wrap;
  }

  .review-copy {
    flex-basis: calc(100% - 60px);
  }

  .review-progress {
    width: 100%;
    order: 3;
  }

  .review-link {
    margin-left: auto;
  }
}

@media (max-width: 560px) {
  .review-banner {
    gap: 14px;
    padding: 16px;
  }

  .review-progress {
    min-width: 0;
  }

  .review-link {
    width: 100%;
    justify-content: center;
    order: 4;
  }
}
</style>
