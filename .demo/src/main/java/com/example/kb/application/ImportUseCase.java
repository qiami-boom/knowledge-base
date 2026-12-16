package com.example.kb.application;

import com.example.kb.application.port.KnowledgeParser;
import com.example.kb.application.port.KnowledgeRepository;
import com.example.kb.application.port.KnowledgeScorer;
import com.example.kb.domain.Knowledge;
import com.example.kb.domain.ScoreResult;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import java.io.InputStream;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutorService;

/**
 * 导入用例：只负责“编排流程”，不写任何技术细节。
 * 流程固定为四步：解析 -> 并发打分 -> 按分数筛选 -> 保存。
 */
@Service
public class ImportUseCase {

    private static final Logger log = LoggerFactory.getLogger(ImportUseCase.class);

    private final KnowledgeParser parser;
    private final KnowledgeScorer scorer;
    private final KnowledgeRepository repository;
    private final ExecutorService scoringExecutor;
    private final int minScore;

    public ImportUseCase(KnowledgeParser parser,
                         KnowledgeScorer scorer,
                         KnowledgeRepository repository,
                         @Qualifier("scoringExecutor") ExecutorService scoringExecutor,
                         @Value("${import.min-score:3}") int minScore) {
        this.parser = parser;
        this.scorer = scorer;
        this.repository = repository;
        this.scoringExecutor = scoringExecutor;
        this.minScore = minScore;
    }

    public ImportSummary importJsonl(InputStream inputStream) {
        // 第 1 步：解析文件
        List<Knowledge> all = parser.parse(inputStream);

        // 第 2 步：并发打分。每条知识提交一个任务，最多同时跑 scoringExecutor 配置的线程数
        List<CompletableFuture<Scored>> tasks = all.stream()
                .map(knowledge -> CompletableFuture.supplyAsync(
                        () -> scoreOne(knowledge), scoringExecutor))
                .toList();

        List<Scored> scoredList = tasks.stream()
                .map(CompletableFuture::join)
                .toList();

        // 第 3 步：只留下分数达标的
        List<Knowledge> qualified = scoredList.stream()
                .filter(item -> item.result().score() >= minScore)
                .map(item -> item.knowledge().withAiScore(item.result().score()))
                .toList();

        // 第 4 步：保存
        repository.saveAll(qualified);

        long scoredCount = scoredList.stream()
                .filter(item -> item.result().score() > 0)
                .count();

        return new ImportSummary(all.size(), (int) scoredCount, qualified.size());
    }

    private Scored scoreOne(Knowledge knowledge) {
        try {
            return new Scored(knowledge, scorer.score(knowledge));
        } catch (Exception e) {
            // 单条失败不影响其他条目，按 0 分处理（分数不达标就不会入库）
            log.warn("评分失败，标题={}", knowledge.title(), e);
            return new Scored(knowledge, ScoreResult.failed("评分异常"));
        }
    }

    private record Scored(Knowledge knowledge, ScoreResult result) {
    }
}
