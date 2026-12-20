package com.example.kb.review;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

/**
 * 复习日志：每提交一次自评就写一条，用于统计和复习时间线。
 * 归属通过 card_id 关联 review_card → knowledge 判断，表本身不存 user_id。
 */
@Data
@NoArgsConstructor
@AllArgsConstructor
public class ReviewLog {

    private Long id;

    private Long cardId;

    private String quality;   // REMEMBERED / FUZZY / FORGOT

    private LocalDateTime reviewedAt;
}
