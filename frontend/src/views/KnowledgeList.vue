<script setup>
import { ref, onMounted, computed, watch } from 'vue'
import { getAllKnowledge, addKnowledge, importKnowledge, condenseKnowledge, exportKnowledge, generateKnowledgeTags } from '../api/knowledge'
import { getStats } from '../api/review'
import { describeError } from '../utils/error'
import { CATEGORY_ORDER, getCategoryStyle } from '../utils/categoryStyle'
import KnowledgeCard from '../components/KnowledgeCard.vue'
import ReviewBanner from '../components/ReviewBanner.vue'
import AppIcon from '../components/AppIcon.vue'
import CondenseDialog from '../components/CondenseDialog.vue'

const loadError = ref('')
const list = ref([])
const loading = ref(true)
const stats = ref(null)
const searchQuery = ref('')
const activeFilter = ref('all')
const activeCategory = ref('all')
const currentPage = ref(1)
// 宽屏下知识卡片是四列布局，每页 12 条正好铺满三行，避免最后一行留下空位。
const pageSize = 12

const showForm = ref(false)
const fileInput = ref(null)
const importing = ref(false)
const exporting = ref(false)
const saving = ref(false)
const condensingId = ref(null)
const condenseTarget = ref(null)
const condenseDialogOpen = ref(false)
const aiClassifying = ref(false)
const aiProgress = ref({ done: 0, total: 0, failed: 0 })
const form = ref(emptyForm())

function emptyForm() {
  return {
    title: '',
    content: '',
    source: 'MANUAL',
    category: '',
    tags: '',
    starRating: 0,
    personalNote: ''
  }
}

const segments = computed(() => {
  if (!stats.value) return []
  const source = stats.value
  return [
    { key: 'initial', label: '初记 1-2 阶', value: source.initial, cls: 'initial' },
    { key: 'strengthen', label: '强化 3-4 阶', value: source.strengthen, cls: 'strengthen' },
    { key: 'consolidate', label: '巩固 5-6 阶', value: source.consolidate, cls: 'consolidate' },
    { key: 'mastered', label: '熟识 7 阶', value: source.mastered, cls: 'mastered' }
  ]
})

const categoryTabs = computed(() => {
  const counts = new Map()
  for (const item of list.value) {
    const name = item.category || '未分类'
    counts.set(name, (counts.get(name) || 0) + 1)
  }
  const known = new Set(CATEGORY_ORDER)
  const extraNames = [...counts.keys()].filter((name) => !known.has(name))
  const orderedNames = [...CATEGORY_ORDER, ...extraNames].filter((name) => counts.has(name))
  return [
    { name: 'all', label: '全部', count: list.value.length, tone: '', icon: '' },
    ...orderedNames.map((name) => ({
      name,
      label: name,
      count: counts.get(name),
      ...getCategoryStyle(name)
    }))
  ]
})

const isUncategorized = (item) => {
  const category = String(item.category || '').trim()
  return !category || category === '未分类'
}

const uncategorizedItems = computed(() => list.value.filter(isUncategorized))
const uncategorizedCount = computed(() => uncategorizedItems.value.length)

const filteredList = computed(() => {
  const keyword = searchQuery.value.trim().toLowerCase()
  return list.value.filter((item) => {
    if (activeCategory.value !== 'all' && (item.category || '未分类') !== activeCategory.value) {
      return false
    }
    if (activeFilter.value === 'high' && Number(item.aiScore || 0) < 4) return false
    if (!keyword) return true
    return [item.title, item.content, item.category, item.tags, item.personalNote]
        .filter(Boolean)
        .some((value) => String(value).toLowerCase().includes(keyword))
  })
})

const totalPages = computed(() => {
  return Math.max(1, Math.ceil(filteredList.value.length / pageSize))
})

const pagedList = computed(() => {
  const start = (currentPage.value - 1) * pageSize
  return filteredList.value.slice(start, start + pageSize)
})

const pageNumbers = computed(() => {
  const total = totalPages.value
  if (total <= 7) {
    return Array.from({ length: total }, (_, index) => index + 1)
  }
  let start = Math.max(1, currentPage.value - 3)
  const end = Math.min(total, start + 6)
  start = Math.max(1, end - 6)
  return Array.from({ length: end - start + 1 }, (_, index) => start + index)
})

watch([searchQuery, activeFilter, activeCategory], () => {
  currentPage.value = 1
})

watch(totalPages, (total) => {
  if (currentPage.value > total) currentPage.value = total
})

const goToPage = (page) => {
  const target = Math.min(Math.max(1, page), totalPages.value)
  if (target === currentPage.value) return
  currentPage.value = target
  requestAnimationFrame(() => {
    document.querySelector('.knowledge-section')?.scrollIntoView({
      behavior: 'smooth',
      block: 'start'
    })
  })
}

const pct = (value) => {
  const total = stats.value?.total || 0
  if (total === 0) return '0%'
  return Math.round((value / total) * 100) + '%'
}

const loadStats = async () => {
  try {
    stats.value = await getStats()
  } catch (error) {
    console.warn('掌握现状加载失败', error)
  }
}

const loadList = async () => {
  loading.value = true
  loadError.value = ''
  try {
    list.value = (await getAllKnowledge()) || []
  } catch (error) {
    console.error('获取列表失败:', error)
    loadError.value = describeError(error, '加载知识列表失败')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadStats()
  loadList()
})

const handleAdd = async () => {
  if (saving.value) return
  saving.value = true
  try {
    await addKnowledge(form.value)
    currentPage.value = 1
    await Promise.all([loadList(), loadStats()])
    form.value = emptyForm()
    showForm.value = false
  } catch (error) {
    console.error('新增失败:', error)
    alert(`新增失败：${describeError(error, '请检查输入后重试')}`)
  } finally {
    saving.value = false
  }
}

const handleImport = async (event) => {
  const file = event.target.files[0]
  if (!file) return
  importing.value = true
  try {
    const result = await importKnowledge(file)
    currentPage.value = 1
    await Promise.all([loadList(), loadStats()])
    alert(
        `导入完成：共 ${result.total} 条，` +
        `成功评分 ${result.scoredCount} 条，` +
        `入库 ${result.importedCount} 条`
    )
  } catch (error) {
    console.error('导入失败:', error)
    alert(`导入失败：${describeError(error, '文件格式不正确')}`)
  } finally {
    importing.value = false
    event.target.value = ''
  }
}

const handleExport = async () => {
  if (exporting.value) return
  exporting.value = true
  try {
    const response = await exportKnowledge()
    const disposition = response.headers?.['content-disposition'] || ''
    const matched = disposition.match(/filename\*?=(?:UTF-8'')?"?([^";]+)"?/i)
    const filename = matched ? decodeURIComponent(matched[1]) : 'knowledge-base.zip'
    const url = URL.createObjectURL(response.data)
    const link = document.createElement('a')
    link.href = url
    link.download = filename
    document.body.appendChild(link)
    link.click()
    link.remove()
    URL.revokeObjectURL(url)
  } catch (error) {
    console.error('导出失败:', error)
    alert(`导出失败：${describeError(error, '请稍后重试')}`)
  } finally {
    exporting.value = false
  }
}

/**
 * 批量整理历史遗留的未分类知识。
 * 逐个调用后端已有的 AI 标签接口；同一轮 AI 调用现在会同时返回大分类和标签。
 */
const handleAiClassify = async () => {
  if (aiClassifying.value) return
  const targets = uncategorizedItems.value.slice()
  if (targets.length === 0) {
    alert('当前没有未分类的知识需要整理。')
    return
  }
  if (!window.confirm(`将调用 AI 为 ${targets.length} 条未分类知识补全大分类和标签，可能耗时较长，是否继续？`)) {
    return
  }

  aiClassifying.value = true
  aiProgress.value = { done: 0, total: targets.length, failed: 0 }
  let success = 0
  let failed = 0

  for (let index = 0; index < targets.length; index += 1) {
    const item = targets[index]
    try {
      const updated = await generateKnowledgeTags(item.id)
      if (updated && (updated.category || updated.tags)) {
        const position = list.value.findIndex((entry) => entry.id === item.id)
        if (position >= 0) list.value[position] = updated
        success += 1
      } else {
        failed += 1
      }
    } catch (error) {
      console.error(`AI 补全分类失败（id=${item.id}）:`, error)
      failed += 1
    }
    aiProgress.value = { done: index + 1, total: targets.length, failed }
  }

  aiClassifying.value = false
  if (activeCategory.value === '未分类') {
    activeCategory.value = 'all'
  }
  if (failed === 0) {
    alert(`AI 分类完成：已为 ${success} 条知识补全大分类和标签。`)
  } else if (success > 0) {
    alert(`AI 分类部分完成：成功 ${success} 条，失败 ${failed} 条。失败的仍保留在未分类中，可以稍后重试。`)
  } else {
    alert(`AI 分类失败：${failed} 条知识都没有补全，请检查后端 AI 服务或密钥是否可用。`)
  }
}

const handleCondense = (item) => {
  if (condensingId.value) return
  condenseTarget.value = item
  condenseDialogOpen.value = true
}

const confirmCondense = async (keepOriginal) => {
  const item = condenseTarget.value
  if (!item || condensingId.value) return
  condensingId.value = item.id
  try {
    const updated = await condenseKnowledge(item.id, keepOriginal)
    list.value = list.value.map((knowledge) =>
        knowledge.id === updated.id ? updated : knowledge
    )
    condenseDialogOpen.value = false
    condenseTarget.value = null
    alert(`AI 精简完成：${updated.title}`)
  } catch (error) {
    console.error('AI 精简知识卡失败:', error)
    condenseDialogOpen.value = false
    condenseTarget.value = null
    alert(`AI 精简失败：${describeError(error, '请稍后重试')}`)
  } finally {
    condensingId.value = null
  }
}

const cancelCondense = () => {
  if (condensingId.value) return
  condenseDialogOpen.value = false
  condenseTarget.value = null
}
</script>

<template>
  <div class="library-page">
    <header class="library-header">
      <div class="library-heading">
        <h1 class="page-title">知识库</h1>
        <p class="page-subtitle">
          {{ list.length }} 条知识
          <template v-if="stats"> · {{ stats.total }} 张复习卡</template>
        </p>
      </div>

      <div class="page-actions library-actions">
        <label class="search-box">
          <AppIcon name="search" :size="16" />
          <input v-model="searchQuery" type="search" placeholder="搜索标题、标签或内容" />
        </label>
        <button class="btn btn-ghost btn-compact" type="button" :disabled="exporting" @click="handleExport">
          <AppIcon name="download" :size="15" />
          <span>{{ exporting ? '导出中' : '导出' }}</span>
        </button>
        <button class="btn btn-ghost btn-compact" type="button" :disabled="importing" @click="fileInput.click()">
          <AppIcon name="file" :size="15" />
          <span>{{ importing ? '导入中' : '导入' }}</span>
        </button>
        <button class="btn btn-primary" type="button" @click="showForm = true">
          <AppIcon name="plus" :size="16" />
          新增知识
        </button>
        <input
            ref="fileInput"
            class="hidden-input"
            type="file"
            accept=".md,.jsonl,.docx"
            @change="handleImport"
        />
      </div>
    </header>

    <ReviewBanner />

    <section v-if="stats" class="overview-band" aria-label="学习概览">
      <div class="overview-metrics">
        <div class="overview-metric">
          <span>知识总量</span>
          <strong>{{ list.length }}<small>条</small></strong>
        </div>
        <div class="overview-metric">
          <span>复习卡片</span>
          <strong>{{ stats.total }}<small>张</small></strong>
        </div>
        <div class="overview-metric">
          <span>正在强化</span>
          <strong>{{ stats.strengthen + stats.consolidate }}<small>张</small></strong>
        </div>
        <div class="overview-metric">
          <span>已经熟识</span>
          <strong>{{ stats.mastered }}<small>张</small></strong>
        </div>
      </div>

      <div class="mastery-panel">
        <div class="mastery-copy">
          <span>掌握进度</span>
          <strong>{{ pct(stats.consolidate + stats.mastered) }}</strong>
          <small>进入巩固阶段</small>
        </div>
        <div class="mastery-bars">
          <div v-for="segment in segments" :key="segment.key" class="mastery-item">
            <span>{{ segment.label }}</span>
            <div class="segment-track">
              <i :class="segment.cls" :style="{ width: pct(segment.value) }"></i>
            </div>
            <b>{{ segment.value }}</b>
          </div>
        </div>
      </div>
    </section>

    <section class="knowledge-section">
      <div class="knowledge-toolbar">
        <div class="category-tabs" role="tablist" aria-label="知识分类">
          <button
              v-for="tab in categoryTabs"
              :key="tab.name"
              type="button"
              class="category-tab"
              :class="{ active: activeCategory === tab.name }"
              @click="activeCategory = tab.name"
          >
            <span v-if="tab.name !== 'all'" class="tab-icon" :class="tab.tone">
              <AppIcon :name="tab.icon" :size="14" />
            </span>
            <span>{{ tab.label }}</span>
            <b>{{ tab.count }}</b>
          </button>
        </div>

        <div class="toolbar-right">
          <button
              v-if="uncategorizedCount > 0 || aiClassifying"
              class="ai-classify-btn"
              type="button"
              :disabled="aiClassifying"
              @click="handleAiClassify"
          >
            <AppIcon name="sparkles" :size="14" />
            <span>{{ aiClassifying ? `AI 分类中 ${aiProgress.done}/${aiProgress.total}` : `AI 补全未分类 ${uncategorizedCount}` }}</span>
          </button>
          <span class="result-count">{{ filteredList.length }} 条结果</span>
          <div class="filter-tabs" role="tablist" aria-label="知识筛选">
            <button
                type="button"
                :class="{ active: activeFilter === 'all' }"
                @click="activeFilter = 'all'"
            >全部</button>
            <button
                type="button"
                :class="{ active: activeFilter === 'high' }"
                @click="activeFilter = 'high'"
            >高价值</button>
          </div>
        </div>
      </div>

      <p v-if="loading" class="loading-state">正在加载知识…</p>
      <p v-else-if="loadError" class="error-state">{{ loadError }}</p>
      <div v-else-if="filteredList.length === 0" class="empty-state">
        {{ searchQuery ? '没有匹配的知识' : '还没有知识，先记录第一条吧。' }}
      </div>
      <div v-else class="knowledge-grid">
        <KnowledgeCard
            v-for="item in pagedList"
            :key="item.id"
            :knowledge="item"
            :condensing="condensingId === item.id"
            @condense="handleCondense"
        />
      </div>

      <nav v-if="!loading && !loadError && filteredList.length > 0" class="pagination" aria-label="知识分页">
        <span class="page-summary">
          第 {{ currentPage }} / {{ totalPages }} 页 · 每页 {{ pageSize }} 条
        </span>
        <div class="page-controls">
          <button
              type="button"
              class="page-step"
              :disabled="currentPage === 1"
              @click="goToPage(currentPage - 1)"
          >上一页</button>
          <button
              v-for="page in pageNumbers"
              :key="page"
              type="button"
              class="page-number"
              :class="{ active: page === currentPage }"
              :aria-current="page === currentPage ? 'page' : undefined"
              @click="goToPage(page)"
          >{{ page }}</button>
          <button
              type="button"
              class="page-step"
              :disabled="currentPage === totalPages"
              @click="goToPage(currentPage + 1)"
          >下一页</button>
        </div>
      </nav>
    </section>

    <div
        v-if="showForm"
        class="modal-overlay"
        role="dialog"
        aria-modal="true"
        aria-labelledby="add-knowledge-title"
        tabindex="-1"
        @click.self="showForm = false"
        @keydown.esc="showForm = false"
    >
      <form class="modal" @submit.prevent="handleAdd">
        <div class="modal-head">
          <div>
            <h2 id="add-knowledge-title">新增知识</h2>
            <p>记录一条新知识，保存后会立刻出现在知识卡片里。</p>
          </div>
          <button class="close-btn" type="button" aria-label="关闭" @click="showForm = false">×</button>
        </div>

        <label class="form-group">
          <span class="field-label">标题 *</span>
          <input v-model="form.title" class="text-input" type="text" placeholder="给这条知识取个标题" />
        </label>
        <label class="form-group">
          <span class="field-label">内容</span>
          <textarea v-model="form.content" class="text-area" rows="9" placeholder="支持 Markdown"></textarea>
        </label>
        <label class="form-group">
          <span class="field-label">个人备注</span>
          <textarea v-model="form.personalNote" class="text-area" rows="3" placeholder="你的理解、感悟或踩坑记录"></textarea>
        </label>
        <div class="form-row">
          <label class="form-group">
            <span class="field-label">分类</span>
            <input v-model="form.category" class="text-input" type="text" placeholder="如：编程" />
          </label>
          <label class="form-group">
            <span class="field-label">标签</span>
            <input v-model="form.tags" class="text-input" type="text" placeholder="逗号分隔" />
          </label>
          <label class="form-group">
            <span class="field-label">我的评分</span>
            <select v-model="form.starRating" class="select-input">
              <option :value="0">未评分</option>
              <option v-for="score in 5" :key="score" :value="score">{{ score }} 星</option>
            </select>
          </label>
        </div>

        <div class="modal-actions">
          <button class="btn btn-ghost" type="button" @click="showForm = false">取消</button>
          <button class="btn btn-primary" type="submit" :disabled="saving">
            {{ saving ? '保存中…' : '保存知识' }}
          </button>
        </div>
      </form>
    </div>

    <CondenseDialog
        :open="condenseDialogOpen"
        :target-title="condenseTarget?.title || ''"
        :processing="Boolean(condensingId)"
        @cancel="cancelCondense"
        @confirm="confirmCondense"
    />
  </div>
</template>

<style scoped>
.library-page {
  max-width: 1280px;
  margin: 0 auto;
}

.library-header {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 24px;
  margin-bottom: 22px;
}

.library-heading {
  min-width: 0;
}

.library-actions {
  flex-wrap: wrap;
  justify-content: flex-end;
}

.search-box {
  width: min(280px, 24vw);
  height: 40px;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 0 11px;
  border: 1px solid #e1e7f0;
  border-radius: 8px;
  background: #f7f9fc;
  color: #8792a4;
  transition: border-color 0.16s ease, background 0.16s ease, box-shadow 0.16s ease;
}

.search-box:focus-within {
  border-color: #9db9f7;
  background: #ffffff;
  box-shadow: 0 0 0 3px rgba(53, 109, 243, 0.1);
}

.search-box input {
  width: 100%;
  border: 0;
  outline: 0;
  background: transparent;
  color: var(--color-ink);
  font-size: 12px;
}

.search-box input::placeholder {
  color: #9da6b4;
}

.btn-compact {
  padding: 0 12px;
}

.hidden-input {
  display: none;
}

.overview-band {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 360px;
  gap: 24px;
  align-items: center;
  margin: 18px 0 24px;
  padding: 16px 20px;
  border: 1px solid #e7ecf4;
  border-radius: 10px;
  background: #f8fafd;
}

.overview-metrics {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
}

.overview-metric {
  min-width: 0;
  padding: 0 16px;
  border-right: 1px solid #e5eaf2;
}

.overview-metric:first-child {
  padding-left: 0;
}

.overview-metric:last-child {
  border-right: 0;
}

.overview-metric span {
  display: block;
  color: #8590a1;
  font-size: 11px;
}

.overview-metric strong {
  display: flex;
  align-items: baseline;
  gap: 4px;
  margin-top: 4px;
  color: #293244;
  font-size: 21px;
  font-weight: 650;
  line-height: 1.25;
}

.overview-metric small {
  color: #98a2b1;
  font-size: 11px;
  font-weight: 400;
}

.mastery-panel {
  padding-left: 22px;
  border-left: 1px solid #e5eaf2;
}

.mastery-copy {
  display: flex;
  align-items: baseline;
  gap: 7px;
}

.mastery-copy span {
  color: #8590a1;
  font-size: 11px;
}

.mastery-copy strong {
  color: #356df3;
  font-size: 22px;
  font-weight: 700;
  line-height: 1.2;
}

.mastery-copy small {
  color: #929cac;
  font-size: 11px;
}

.mastery-bars {
  display: grid;
  gap: 6px;
  margin-top: 9px;
}

.mastery-item {
  display: grid;
  grid-template-columns: 76px minmax(60px, 1fr) 18px;
  align-items: center;
  gap: 8px;
  color: #8792a3;
  font-size: 10.5px;
}

.segment-track {
  height: 5px;
  overflow: hidden;
  border-radius: 999px;
  background: #e6ecf6;
}

.segment-track i {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: #a8c1ff;
}

.segment-track i.strengthen {
  background: #7da3fb;
}

.segment-track i.consolidate {
  background: #4e7ff1;
}

.segment-track i.mastered {
  background: #2c5bd5;
}

.mastery-item b {
  color: #5f6b7d;
  font-size: 11px;
  font-weight: 600;
  text-align: right;
}

.knowledge-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 16px;
}

.category-tabs {
  display: flex;
  align-items: center;
  gap: 6px;
  min-width: 0;
  overflow-x: auto;
  scrollbar-width: none;
}

.category-tabs::-webkit-scrollbar {
  display: none;
}

.category-tab {
  min-height: 34px;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  flex-shrink: 0;
  padding: 0 9px;
  border: 1px solid transparent;
  border-radius: 8px;
  background: transparent;
  color: #6d788a;
  cursor: pointer;
  font-size: 12px;
  font-weight: 550;
  transition: background 0.15s ease, border-color 0.15s ease, color 0.15s ease;
}

.category-tab:hover {
  background: #f5f7fb;
  color: #354052;
}

.category-tab.active {
  border-color: #dbe6fb;
  background: #f3f7ff;
  color: #2f5fd8;
  font-weight: 650;
}

.category-tab b {
  color: #9aa4b3;
  font-size: 10.5px;
  font-weight: 500;
}

.category-tab.active b {
  color: #6f8cd5;
}

.tab-icon {
  width: 20px;
  height: 20px;
  display: grid;
  place-items: center;
  border-radius: 6px;
}

.tab-icon.blue {
  background: #dce8ff;
  color: #356df3;
}

.tab-icon.sky {
  background: #dff3ff;
  color: #2381b4;
}

.tab-icon.indigo {
  background: #e4e8ff;
  color: #5363cd;
}

.tab-icon.violet {
  background: #ece4ff;
  color: #7655c8;
}

.tab-icon.amber {
  background: #fff0d8;
  color: #b47416;
}

.tab-icon.rose {
  background: #ffe4e9;
  color: #c45670;
}

.tab-icon.slate {
  background: #e9edf3;
  color: #657185;
}

.toolbar-right {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
  flex-shrink: 0;
}

.ai-classify-btn {
  min-height: 30px;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 0 10px;
  border: 1px solid #cdddfb;
  border-radius: 7px;
  background: #f3f7ff;
  color: #356df3;
  cursor: pointer;
  font-size: 11.5px;
  font-weight: 600;
  white-space: nowrap;
}

.ai-classify-btn:hover:not(:disabled) {
  border-color: #a8c1f6;
  background: #e9f1ff;
}

.ai-classify-btn:disabled {
  cursor: wait;
  opacity: 0.72;
}

.result-count {
  color: #929cab;
  font-size: 11px;
  white-space: nowrap;
}

.filter-tabs {
  display: flex;
  gap: 2px;
  padding: 3px;
  border-radius: 8px;
  background: #f0f3f8;
}

.filter-tabs button {
  min-height: 28px;
  padding: 0 10px;
  border: 0;
  border-radius: 6px;
  background: transparent;
  color: #788498;
  cursor: pointer;
  font-size: 11px;
  font-weight: 550;
}

.filter-tabs button.active {
  background: #ffffff;
  color: #2f3a4d;
  font-weight: 650;
  box-shadow: 0 1px 3px rgba(52, 68, 98, 0.1);
}

.knowledge-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
}

.loading-state,
.empty-state {
  padding: 64px 20px;
  border: 1px dashed #dbe2ed;
  border-radius: 10px;
  color: #8a95a6;
  font-size: 13px;
  text-align: center;
}

.error-state {
  padding: 18px;
  border: 1px solid #f0d5d2;
  border-radius: 8px;
  background: var(--color-danger-soft);
  color: var(--color-danger);
  font-size: 12px;
}

.pagination {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 22px 2px 4px;
}

.page-summary {
  color: #929cac;
  font-size: 11px;
}

.page-controls {
  display: flex;
  align-items: center;
  gap: 5px;
}

.page-step,
.page-number {
  min-width: 32px;
  height: 32px;
  padding: 0 9px;
  border: 1px solid #e1e7f0;
  border-radius: 7px;
  background: #ffffff;
  color: #667286;
  cursor: pointer;
  font-size: 11px;
}

.page-number {
  min-width: 32px;
  padding: 0;
}

.page-step:hover:not(:disabled),
.page-number:hover {
  border-color: #b9cdf8;
  color: #356df3;
}

.page-number.active {
  border-color: #356df3;
  background: #356df3;
  color: #ffffff;
  font-weight: 650;
}

.page-step:disabled {
  cursor: not-allowed;
  opacity: 0.45;
}

.modal-overlay {
  position: fixed;
  inset: 0;
  z-index: 100;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  background: rgba(30, 41, 59, 0.42);
  backdrop-filter: blur(3px);
}

.modal {
  width: min(720px, 100%);
  max-height: 88vh;
  overflow-y: auto;
  padding: 24px;
  border: 1px solid var(--color-line);
  border-radius: 12px;
  background: var(--color-surface);
  box-shadow: 0 24px 70px rgba(25, 39, 66, 0.22);
}

.modal-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  margin-bottom: 20px;
}

.modal-head h2 {
  margin: 0;
  color: var(--color-ink);
  font-size: 20px;
  font-weight: 700;
}

.modal-head p {
  margin: 6px 0 0;
  color: var(--color-muted);
  font-size: 12px;
}

.close-btn {
  width: 30px;
  height: 30px;
  border: 0;
  border-radius: 7px;
  background: #f1f4f8;
  color: #7e8998;
  cursor: pointer;
  font-size: 20px;
  line-height: 1;
}

.form-group {
  display: block;
  margin-bottom: 15px;
}

.form-row {
  display: grid;
  grid-template-columns: 1.2fr 1.5fr 0.8fr;
  gap: 12px;
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 9px;
  margin-top: 8px;
}

@media (max-width: 1080px) {
  .overview-band {
    grid-template-columns: minmax(0, 1fr);
    gap: 16px;
  }

  .mastery-panel {
    padding-top: 14px;
    padding-left: 0;
    border-top: 1px solid #e5eaf2;
    border-left: 0;
  }
}

@media (max-width: 860px) {
  .library-header {
    align-items: flex-start;
    flex-direction: column;
    gap: 16px;
  }

  .library-actions {
    width: 100%;
    justify-content: flex-start;
  }

  .search-box {
    width: 100%;
    flex-basis: 100%;
    order: -1;
  }

  .knowledge-toolbar {
    align-items: flex-start;
    flex-direction: column;
    gap: 10px;
  }

  .category-tabs {
    width: 100%;
    padding-bottom: 2px;
  }

  .toolbar-right {
    width: 100%;
    justify-content: space-between;
  }
}

@media (max-width: 620px) {
  .ai-classify-btn {
    width: 100%;
    justify-content: center;
  }

  .overview-band {
    display: none;
  }

  .pagination {
    align-items: flex-start;
    flex-direction: column;
  }

  .page-controls {
    width: 100%;
    overflow-x: auto;
    padding-bottom: 2px;
  }

  .form-row {
    grid-template-columns: 1fr;
    gap: 0;
  }

  .modal {
    padding: 20px 18px;
  }
}
</style>
