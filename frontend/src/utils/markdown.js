import MarkdownIt from 'markdown-it'
import katex from 'katex'
import 'katex/dist/katex.min.css'

/**
 * 支持的知识正文公式写法：
 * - 行内公式：\( ... \) 或 $ ... $
 * - 独立公式：\[ ... \] 或 $$ ... $$
 * 导入的物理解题内容常用 \( ... \) 包住 LaTeX，所以必须放在 Markdown 转义规则之前识别。
 */
const MATH_DELIMITERS = [
  { open: '\\(', close: '\\)', display: false },
  { open: '\\[', close: '\\]', display: true },
  { open: '$$', close: '$$', display: true },
  { open: '$', close: '$', display: false }
]

function findClosingDollar(src, from, limit) {
  let index = from
  while (index < limit) {
    index = src.indexOf('$', index)
    if (index === -1 || index >= limit) return -1
    if (src[index - 1] !== '\\') return index
    index += 1
  }
  return -1
}

function mathInline(state, silent) {
  const src = state.src
  const pos = state.pos
  const limit = state.posMax ?? src.length

  for (const delimiter of MATH_DELIMITERS) {
    if (!src.startsWith(delimiter.open, pos)) continue

    // $$ 已经由独立公式规则处理，不要被单 $ 规则再次匹配。
    if (delimiter.open === '$' && src.startsWith('$$', pos)) continue

    const start = pos + delimiter.open.length
    let end
    if (delimiter.close === '$') {
      // 避免把 “$5 and $10” 这类价格文本误判成公式。
      if (pos > 0 && /\d/.test(src[pos - 1])) return false
      end = findClosingDollar(src, start, limit)
    } else {
      end = src.indexOf(delimiter.close, start)
    }

    if (end === -1 || end >= limit) continue
    const content = src.slice(start, end)
    if (!content.trim()) continue

    if (delimiter.close === '$') {
      if (/^\s|\s$/.test(content)) continue
      const nextChar = src[end + 1]
      if (nextChar && /\d/.test(nextChar)) continue
    }

    if (!silent) {
      const token = state.push('math_inline', 'math', 0)
      token.content = content
      token.markup = delimiter.open
      token.meta = { display: delimiter.display }
    }
    state.pos = end + delimiter.close.length
    return true
  }

  return false
}

const md = new MarkdownIt({
  html: false,
  linkify: true,
  breaks: true
})

md.inline.ruler.before('escape', 'math_inline', mathInline)

md.renderer.rules.math_inline = (tokens, index) => {
  const token = tokens[index]
  const display = Boolean(token.meta?.display)
  const html = katex.renderToString(token.content.trim(), {
    displayMode: display,
    throwOnError: false,
    strict: 'ignore',
    trust: false
  })
  // 独立公式用块级容器包住，窄屏时允许横向滚动，避免长公式把文章撑破。
  return display ? `<span class="math-display">${html}</span>` : html
}

export function renderMarkdown(text) {
  return md.render(text || '')
}
