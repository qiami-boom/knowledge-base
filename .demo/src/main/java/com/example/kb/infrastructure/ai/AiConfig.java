package com.example.kb.infrastructure.ai;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Profile;
import org.springframework.core.io.Resource;
import org.springframework.ai.chat.client.ChatClient;

import java.io.IOException;
import java.nio.charset.StandardCharsets;

/**
 * 只在这里组装 ChatClient。
 * 以后要加日志、重试、成本统计，都通过这里的 advisor 统一加，不用改业务代码。
 */
@Configuration
@Profile("!offline")
public class AiConfig {

    @Bean
    public ChatClient scoreChatClient(ChatClient.Builder builder,
                                      @Value("classpath:/prompts/score-system.st") Resource systemPrompt)
            throws IOException {
        return builder
                .defaultSystem(systemPrompt.getContentAsString(StandardCharsets.UTF_8))
                .build();
    }
}
