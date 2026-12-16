package com.example.kb.infrastructure.config;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

@Configuration
public class ScoringExecutorConfig {

    /**
     * 固定大小的线程池：限制同时请求模型的数量，避免一次性打爆 API 限流。
     * destroyMethod = "shutdown" 让应用关闭时把线程池干净地停掉。
     */
    @Bean(destroyMethod = "shutdown")
    public ExecutorService scoringExecutor(@Value("${import.scoring.workers:4}") int workers) {
        return Executors.newFixedThreadPool(workers);
    }
}
