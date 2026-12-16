package com.example.kb.infrastructure.ai;

import com.example.kb.application.port.KnowledgeScorer;
import com.example.kb.domain.Knowledge;
import com.example.kb.domain.ScoreResult;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.ai.chat.client.ChatClient;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Profile;
import org.springframework.core.io.Resource;
import org.springframework.stereotype.Component;

import java.io.IOException;
import java.nio.charset.StandardCharsets;

/**
 * Spring AI 实现：把“问模型要一个 ScoreResult”变成一次 ChatClient 调用。
 * 原来 AiService 里手写的 HTTP、Authorization、JSON 清洗、try-catch 全部消失。
 */
@Component
@Profile("!offline")
public class SpringAiKnowledgeScorer implements KnowledgeScorer {

    private static final Logger log = LoggerFactory.getLogger(SpringAiKnowledgeScorer.class);

    private final ChatClient chatClient;
    private final String userPromptTemplate;

    public SpringAiKnowledgeScorer(ChatClient scoreChatClient,
                                   @Value("classpath:/prompts/score-user.st") Resource userPrompt)
            throws IOException {
        this.chatClient = scoreChatClient;
        this.userPromptTemplate = userPrompt.getContentAsString(StandardCharsets.UTF_8);
    }

    @Override
    public ScoreResult score(Knowledge knowledge) {
        try {
            ScoreResult result = chatClient.prompt()
                    .user(user -> user.text(userPromptTemplate)
                            .param("title", safe(knowledge.title()))
                            .param("content", safe(knowledge.content()))
                            .param("note", safe(knowledge.personalNote())))
                    .call()
                    // entity() 自动把模型返回的 JSON 转成 ScoreResult，相当于原来的 cleanJson + readTree
                    .entity(ScoreResult.class);

            if (result == null || !result.isValid()) {
                log.warn("AI 返回的分数不合法：{}", result);
                return ScoreResult.failed("分数不合法");
            }
            return result;
        } catch (Exception e) {
            log.warn("调用 AI 评分失败，标题={}", knowledge.title(), e);
            return ScoreResult.failed("调用失败");
        }
    }

    private String safe(String value) {
        return value == null || value.isBlank() ? "（无）" : value;
    }
}
