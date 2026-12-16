package com.example.kb.infrastructure.jsonl;

import com.example.kb.application.port.KnowledgeParser;
import com.example.kb.domain.Knowledge;
import org.springframework.stereotype.Component;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.json.JsonMapper;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.List;

/**
 * 把上传的 JSONL 文件解析成 Knowledge 列表。
 * 解析规则和原项目 JsonlParser 保持一致，只是放到 infrastructure 层。
 */
@Component
public class JsonlKnowledgeParser implements KnowledgeParser {

    private static final JsonMapper MAPPER = JsonMapper.builder().build();
    private static final DateTimeFormatter TIME_FORMAT = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss");

    @Override
    public List<Knowledge> parse(InputStream inputStream) {
        List<Knowledge> list = new ArrayList<>();
        try (BufferedReader reader = new BufferedReader(
                new InputStreamReader(inputStream, StandardCharsets.UTF_8))) {
            String line;
            while ((line = reader.readLine()) != null) {
                if (line.isBlank()) {
                    continue;
                }
                list.add(parseOne(MAPPER.readTree(line)));
            }
        } catch (IOException e) {
            throw new IllegalArgumentException("读取上传文件失败: " + e.getMessage(), e);
        } catch (Exception e) {
            throw new IllegalArgumentException("JSONL 解析失败: " + e.getMessage(), e);
        }
        return list;
    }

    private Knowledge parseOne(JsonNode node) {
        String title = text(node, "intent", "未命名");

        StringBuilder content = new StringBuilder();
        JsonNode learned = node.get("learned");
        if (learned != null && learned.isArray()) {
            for (JsonNode item : learned) {
                content.append(".").append(item.asText()).append("\n");
            }
        }

        LocalDateTime time = parseTime(text(node, "message_summary_time", null));

        return new Knowledge(
                null,
                title,
                content.toString(),
                "TRAE_IMPORT",
                "编程",
                "",
                0,
                0,
                text(node, "outcome", ""),
                time,
                time
        );
    }

    private String text(JsonNode node, String field, String defaultValue) {
        JsonNode value = node.get(field);
        return value == null || value.isNull() ? defaultValue : value.asText();
    }

    private LocalDateTime parseTime(String value) {
        if (value != null) {
            try {
                return LocalDateTime.parse(value, TIME_FORMAT);
            } catch (Exception ignored) {
                // 时间格式不对就用当前时间兜底，和原逻辑一致
            }
        }
        return LocalDateTime.now();
    }
}
