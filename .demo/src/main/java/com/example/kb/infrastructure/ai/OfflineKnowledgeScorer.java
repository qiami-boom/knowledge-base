package com.example.kb.infrastructure.ai;

import com.example.kb.application.port.KnowledgeScorer;
import com.example.kb.domain.Knowledge;
import com.example.kb.domain.ScoreResult;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Component;

/**
 * 离线演示用的假打分器：不调用任何模型，也不需要 API Key。
 * 启动时加 --spring.profiles.active=offline 就会启用它，方便先看整个流程能不能跑通。
 */
@Component
@Profile("offline")
public class OfflineKnowledgeScorer implements KnowledgeScorer {

    @Override
    public ScoreResult score(Knowledge knowledge) {
        int length = knowledge.content() == null ? 0 : knowledge.content().length();
        int score;
        if (length > 80) {
            score = 5;
        } else if (length > 40) {
            score = 4;
        } else if (length > 15) {
            score = 3;
        } else if (length > 5) {
            score = 2;
        } else {
            score = 1;
        }
        return new ScoreResult(score, "离线规则评分");
    }
}
