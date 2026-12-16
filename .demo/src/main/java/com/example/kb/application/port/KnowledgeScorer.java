package com.example.kb.application.port;

import com.example.kb.domain.Knowledge;
import com.example.kb.domain.ScoreResult;

/**
 * “给知识打分”的接口（端口）。
 * <p>
 * application 层只依赖这个接口，不知道背后是 DeepSeek 还是别的模型；
 * 换模型只需要换 infrastructure 里的实现，业务代码一行不用改。
 */
public interface KnowledgeScorer {

    ScoreResult score(Knowledge knowledge);
}
