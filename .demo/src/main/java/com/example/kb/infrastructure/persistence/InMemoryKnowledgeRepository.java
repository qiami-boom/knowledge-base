package com.example.kb.infrastructure.persistence;

import com.example.kb.application.port.KnowledgeRepository;
import com.example.kb.domain.Knowledge;
import org.springframework.stereotype.Repository;

import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.atomic.AtomicLong;

/**
 * demo 用的内存存储，避免 .demo 误写现有项目的 knowledge.db。
 * 真实项目里换成 MyBatis 实现（调用 KnowledgeMapper.batchInsert / findAll）即可，
 * application 层的代码一行都不用改。
 */
@Repository
public class InMemoryKnowledgeRepository implements KnowledgeRepository {

    private final List<Knowledge> store = new CopyOnWriteArrayList<>();
    private final AtomicLong sequence = new AtomicLong(0);

    @Override
    public void saveAll(List<Knowledge> knowledges) {
        for (Knowledge knowledge : knowledges) {
            store.add(knowledge.withId(sequence.incrementAndGet()));
        }
    }

    @Override
    public List<Knowledge> findAll() {
        return List.copyOf(store);
    }
}
