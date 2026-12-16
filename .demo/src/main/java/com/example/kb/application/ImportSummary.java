package com.example.kb.application;

/**
 * 一次导入的结果。
 *
 * @param total    解析出的总条数
 * @param scored   成功拿到评分的条数（评分为 0 的不算）
 * @param imported 分数达标、真正入库的条数
 */
public record ImportSummary(int total, int scored, int imported) {
}
