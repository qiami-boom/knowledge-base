package com.example.kb.application;

import com.example.kb.application.port.KnowledgeRepository;
import com.example.kb.domain.Knowledge;
import org.springframework.stereotype.Service;

import java.util.List;

@Service
public class KnowledgeService {

    private final KnowledgeRepository repository;

    public KnowledgeService(KnowledgeRepository repository) {
        this.repository = repository;
    }

    public List<Knowledge> findAll() {
        return repository.findAll();
    }
}
