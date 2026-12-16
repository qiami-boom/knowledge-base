package com.example.kb.application.port;

import com.example.kb.domain.Knowledge;

import java.io.InputStream;
import java.util.List;

/**
 * 把上传的文件解析成知识列表的接口（端口）。
 * application 层不关心文件是 JSONL 还是 CSV。
 */
public interface KnowledgeParser {

    List<Knowledge> parse(InputStream inputStream);
}
