/**
 * 分类视觉映射：把业务里的分类名映射成统一的色调与图标。
 * 页面和卡片共用这一份配置，避免同一个“编程”在列表里是蓝色、到卡片里又变成别的颜色。
 */
const CATEGORY_STYLES = {
  编程: { tone: 'blue', icon: 'code' },
  前端: { tone: 'sky', icon: 'code' },
  后端: { tone: 'indigo', icon: 'server' },
  数学: { tone: 'sky', icon: 'activity' },
  物理: { tone: 'violet', icon: 'activity' },
  英语: { tone: 'amber', icon: 'languages' },
  'AI 应用': { tone: 'rose', icon: 'sparkles' },
  工程实践: { tone: 'slate', icon: 'settings' }
}

const DEFAULT_CATEGORY_STYLE = { tone: 'slate', icon: 'file' }

export function getCategoryStyle(category) {
  return CATEGORY_STYLES[category] || DEFAULT_CATEGORY_STYLE
}

export const CATEGORY_ORDER = ['编程', '前端', '后端', 'AI 应用', '数学', '物理', '英语', '工程实践']
