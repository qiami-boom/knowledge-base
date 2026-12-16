package com.example.kb.application.port;

import com.example.kb.domain.Knowledge;

import java.util.List;

/**
 * 知识存取的接口（端口）。
 * demo 里用内存实现；真实项目里换成 MyBatis 实现即可。
 */
public interface KnowledgeRepository {

    void saveAll(List<Knowledge> knowledges);

    List<Knowledge> findAll();
}
