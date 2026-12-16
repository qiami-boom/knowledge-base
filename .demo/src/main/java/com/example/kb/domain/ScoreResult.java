package com.example.kb.domain;

/**
 * AI 打分的返回值。
 * score 合法范围是 1-5；0 代表这次评分失败（调用异常、返回格式不对等）。
 */
public record ScoreResult(int score, String reason) {

    public static ScoreResult failed(String reason) {
        return new ScoreResult(0, reason);
    }

    public boolean isValid() {
        return score >= 1 && score <= 5;
    }
}
