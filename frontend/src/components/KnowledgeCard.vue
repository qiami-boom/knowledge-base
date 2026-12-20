<script setup>
import { computed } from 'vue'
import AppIcon from './AppIcon.vue'
import { getCategoryStyle } from '../utils/categoryStyle'

const props = defineProps({
  knowledge: {
    type: Object,
    required: true
  },
  condensing: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['condense'])

const categoryStyle = computed(() => getCategoryStyle(props.knowledge.category))

const scoreClass = computed(() => {
  const score = Number(props.knowledge.aiScore || 0)
  if (score >= 4.5) return 'high'
  if (score >= 3.5) return 'mid'
  return 'low'
})

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  if (Number.isNaN(date.getTime())) return dateStr.substring(0, 10)
  return new Intl.DateTimeFormat('zh-CN', {
    month: '2-digit',
    day: '2-digit'
  }).format(date)
}

// 把 Markdown 标记去掉，只保留适合卡片展示的纯文本
const stripMarkdown = (text) => text
  .replace(/```[\s\S]*?```/g, ' ')
  .replace(/`([^`]*)`/g, '$1')
  .replace(/!\[[^\]]*\]\([^)]*\)/g, '')
  .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1')
  .replace(/^#{1,6}\s+/gm, '')
  .replace(/^>\s?/gm, '')
  .replace(/^\s*[-*+]\s+/gm, '')
  .replace(/^\s*\d+\.\s+/gm, '')
  .replace(/\*/g, '')
  .replace(/\s+/g, ' ')
  .trim()

const excerpt = computed(() => {
  // 优先后端生成的摘要；没有摘要时再退化到剥离 Markdown 后的正文
  const summary = (props.knowledge.summary || '').replace(/\s+/g, ' ').trim()
  const raw = props.knowledge.content || props.knowledge.personalNote || ''
  const text = summary || stripMarkdown(raw) || '还没有正文内容'
  return text.length > 108 ? `${text.substring(0, 108)}…` : text
})
</script>

<template>
  <article class="knowledge-card">
    <header class="card-head">
      <span class="category-icon" :class="categoryStyle.tone">
        <AppIcon :name="categoryStyle.icon" :size="15" />
      </span>
      <span class="category-label">{{ knowledge.category || '未分类' }}</span>
      <span v-if="knowledge.status === 'DRAFT'" class="draft-chip">草稿</span>
      <time class="card-date">{{ formatDate(knowledge.createdAt) }}</time>
    </header>

    <router-link
        class="card-main"
        :to="`/detail/${knowledge.id}`"
        :aria-label="`打开知识：${knowledge.title}`"
    >
      <h3>{{ knowledge.title }}</h3>
      <p>{{ excerpt }}</p>
    </router-link>

    <div v-if="knowledge.tags" class="card-tags">
      <span v-for="tag in knowledge.tags.split(',').slice(0, 4)" :key="tag">#{{ tag.trim() }}</span>
    </div>

    <footer class="card-footer">
      <span class="score" :class="scoreClass"><i></i>AI {{ knowledge.aiScore || 0 }}</span>
      <div class="card-actions">
        <button
            class="ai-action"
            type="button"
            :disabled="condensing"
            @click="emit('condense', knowledge)"
        >
          {{ condensing ? '精简中…' : 'AI 精简' }}
        </button>
        <router-link class="detail-link" :to="`/detail/${knowledge.id}`">
          <span>查看</span>
          <AppIcon name="arrow-right" :size="14" />
        </router-link>
      </div>
    </footer>
  </article>
</template>

<style scoped>
.knowledge-card {
  min-width: 0;
  min-height: 224px;
  display: flex;
  flex-direction: column;
  padding: 17px 18px 14px;
  border: 1px solid #e5eaf2;
  border-radius: 10px;
  background: #ffffff;
  box-shadow: 0 1px 2px rgba(45, 63, 93, 0.04);
  transition: border-color 0.18s ease, box-shadow 0.18s ease, transform 0.18s ease;
}

.knowledge-card:hover,
.knowledge-card:focus-within {
  border-color: #cfdcf4;
  box-shadow: 0 10px 26px rgba(57, 83, 131, 0.08);
  transform: translateY(-2px);
}

.card-head {
  display: flex;
  align-items: center;
  gap: 8px;
}

.category-icon {
  width: 28px;
  height: 28px;
  display: grid;
  place-items: center;
  flex-shrink: 0;
  border-radius: 8px;
}

.category-icon.blue {
  background: #dce8ff;
  color: #356df3;
}

.category-icon.sky {
  background: #dff3ff;
  color: #2381b4;
}

.category-icon.indigo {
  background: #e4e8ff;
  color: #5363cd;
}

.category-icon.violet {
  background: #ece4ff;
  color: #7655c8;
}

.category-icon.amber {
  background: #fff0d8;
  color: #b47416;
}

.category-icon.rose {
  background: #ffe4e9;
  color: #c45670;
}

.category-icon.slate {
  background: #e9edf3;
  color: #657185;
}

.category-label {
  color: #566174;
  font-size: 12px;
  font-weight: 650;
}

.draft-chip {
  padding: 2px 6px;
  border-radius: 5px;
  background: #fff2df;
  color: #a66512;
  font-size: 11px;
  font-weight: 600;
}

.card-date {
  margin-left: auto;
  color: #9aa3b2;
  font-size: 11px;
  white-space: nowrap;
}

.card-main {
  display: block;
  margin-top: 13px;
  color: inherit;
  text-decoration: none;
}

h3 {
  display: -webkit-box;
  min-height: 46px;
  margin: 0;
  overflow: hidden;
  color: #222a37;
  font-size: 16px;
  font-weight: 650;
  line-height: 1.45;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
}

p {
  display: -webkit-box;
  margin: 7px 0 0;
  overflow: hidden;
  color: #727e90;
  font-size: 12px;
  line-height: 1.68;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 3;
}

.card-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 11px;
}

.card-tags span {
  padding: 2px 7px;
  border-radius: 6px;
  background: #f4f6fa;
  color: #7a8495;
  font-size: 11px;
}

.card-footer {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: auto;
  padding-top: 13px;
  border-top: 1px solid #edf0f5;
}

.card-tags + .card-footer {
  margin-top: 13px;
}

.score {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: #637085;
  font-size: 11px;
  font-weight: 600;
  white-space: nowrap;
}

.score i {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #aab4c2;
}

.score.high i {
  background: #356df3;
}

.score.mid i {
  background: #efa63f;
}

.score.low i {
  background: #b3bbc7;
}

.card-actions {
  display: flex;
  align-items: center;
  gap: 9px;
  margin-left: auto;
}

.ai-action {
  min-height: 28px;
  padding: 0 9px;
  border: 1px solid #d9e5fb;
  border-radius: 6px;
  background: #f5f8ff;
  color: #356df3;
  cursor: pointer;
  font-size: 11px;
  font-weight: 600;
}

.ai-action:hover:not(:disabled) {
  border-color: #b9d0fc;
  background: #eaf2ff;
}

.ai-action:disabled {
  cursor: not-allowed;
  opacity: 0.6;
}

.detail-link {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  color: #356df3;
  font-size: 11px;
  font-weight: 650;
  text-decoration: none;
  white-space: nowrap;
}

.detail-link:hover {
  color: #2558d4;
}

@media (max-width: 560px) {
  .knowledge-card {
    min-height: 0;
  }

  h3 {
    min-height: 0;
  }
}
</style>
