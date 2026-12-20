import request from '../utils/request'
// 查全部知识列表
export const getAllKnowledge = () => {
    return request.get('/knowledges')
}

// 按 ID 查详情
export const getKnowledgeById = (id) => {
    return request.get(`/knowledges/${id}`)
}

// 新增一条
export const addKnowledge = (data) => {
    return request.post('/knowledges', data)
}

// 修改
export const updateKnowledge = (id, data) => {
    return request.put(`/knowledges/${id}`, data)
}

// 让 AI 精简一张已有知识卡
export const condenseKnowledge = (id, keepOriginal = false) => {
    return request.post(`/knowledges/${id}/condense`, { keepOriginal }, {
        timeout: 120000
    })
}

// 为已有知识补齐或重新生成 AI 标签，并在分类为空时补全大分类
export const generateKnowledgeTags = (id) => {
    return request.post(`/knowledges/${id}/tags/generate`, null, {
        timeout: 120000
    })
}

// 删除
export const deleteKnowledge = (id) => {
    return request.delete(`/knowledges/${id}`)
}

// 导出全部知识为 Markdown ZIP
export const exportKnowledge = () => {
    return request.get('/knowledges/export', { responseType: 'blob' })
}
// 新增导入接口
export const importKnowledge = (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return request.post('/knowledge/import', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        timeout: 300000
    })
}
