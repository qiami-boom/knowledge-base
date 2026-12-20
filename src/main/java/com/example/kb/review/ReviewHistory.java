package com.example.kb.review;

import java.util.List;

/**
 * 复习历史视图：最近 7 天每天次数 + 最近复习记录。
 */
public record ReviewHistory(List<DailyCount> daily, List<HistoryItem> recent) {

    public record DailyCount(String date, int count) {
    }

    public record HistoryItem(Long id,
                              Long cardId,
                              Long knowledgeId,
                              String question,
                              String knowledgeTitle,
                              String quality,
                              String reviewedAt) {
    }
}
