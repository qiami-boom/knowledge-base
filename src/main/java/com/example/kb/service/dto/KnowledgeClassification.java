package com.example.kb.service.dto;

import java.util.List;

/**
 * AI 对一篇知识卡的大分类与标签整理结果。
 * category 是用户看到的知识分类，不是入库审核里的 KNOWLEDGE/LOGISTICS。
 */
public record KnowledgeClassification(String category, List<String> tags) {
}
