package com.example.kb.domain;

import java.time.LocalDateTime;

/**
 * 知识条目（领域对象）。
 * 只描述“一条知识长什么样”，不关心它存在哪、AI 怎么打分。
 */
public record Knowledge(
        Long id,
        String title,
        String content,
        String source,
        String category,
        String tags,
        Integer starRating,
        Integer aiScore,
        String personalNote,
        LocalDateTime createdAt,
        LocalDateTime updatedAt
) {

    /** 不改原对象，返回一个带上 AI 分数的新对象 */
    public Knowledge withAiScore(int score) {
        return new Knowledge(id, title, content, source, category, tags,
                starRating, score, personalNote, createdAt, updatedAt);
    }

    /** 入库时补上数据库生成的自增 id */
    public Knowledge withId(Long newId) {
        return new Knowledge(newId, title, content, source, category, tags,
                starRating, aiScore, personalNote, createdAt, updatedAt);
    }
}
