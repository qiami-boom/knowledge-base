package com.example.kb.service;

import com.example.kb.entity.Knowledge;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.List;
import java.util.zip.ZipEntry;
import java.util.zip.ZipOutputStream;

/**
 * 知识导出：把当前用户的正式知识打包成 Markdown ZIP。
 * 只负责组装导出内容，用户归属过滤交给 KnowledgeService.findAll(userId)。
 */
@Service
public class KnowledgeExportService {

    private static final DateTimeFormatter TIME_FORMAT = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm");

    @Autowired
    private KnowledgeService knowledgeService;

    /**
     * 导出当前用户全部 ACTIVE 知识，压缩包内每条知识一个 .md 文件。
     * 内容先全部写进内存再返回，导出过程出错时不会留下半截响应。
     */
    public byte[] exportZip(Long userId) {
        List<Knowledge> list = knowledgeService.findAll(userId);
        try (ByteArrayOutputStream out = new ByteArrayOutputStream();
             ZipOutputStream zip = new ZipOutputStream(out, StandardCharsets.UTF_8)) {
            int index = 1;
            for (Knowledge knowledge : list) {
                String entryName = String.format("%03d-%s.md", index++, safeFileName(knowledge.getTitle()));
                zip.putNextEntry(new ZipEntry(entryName));
                zip.write(toMarkdown(knowledge).getBytes(StandardCharsets.UTF_8));
                zip.closeEntry();
            }
            zip.finish();
            return out.toByteArray();
        } catch (IOException e) {
            throw new IllegalStateException("导出知识失败", e);
        }
    }

    /** 生成单条知识的 Markdown：YAML front matter 存元数据，正文保留原有结构 */
    private String toMarkdown(Knowledge knowledge) {
        StringBuilder sb = new StringBuilder();
        sb.append("---\n");
        appendYaml(sb, "title", knowledge.getTitle());
        appendYaml(sb, "category", knowledge.getCategory());
        appendYaml(sb, "tags", knowledge.getTags());
        appendYaml(sb, "source", knowledge.getSource());
        appendYaml(sb, "starRating", knowledge.getStarRating());
        appendYaml(sb, "aiScore", knowledge.getAiScore());
        appendYaml(sb, "createdAt", formatTime(knowledge.getCreatedAt()));
        appendYaml(sb, "updatedAt", formatTime(knowledge.getUpdatedAt()));
        sb.append("---\n\n");

        String title = knowledge.getTitle() == null ? "" : knowledge.getTitle();
        sb.append("# ").append(title).append("\n\n");

        if (knowledge.getSummary() != null && !knowledge.getSummary().isBlank()) {
            sb.append("> ").append(knowledge.getSummary().replaceAll("\\s+", " ").trim()).append("\n\n");
        }
        if (knowledge.getContent() != null) {
            sb.append(knowledge.getContent()).append("\n");
        }
        if (knowledge.getPersonalNote() != null && !knowledge.getPersonalNote().isBlank()) {
            sb.append("\n## 个人备注\n\n").append(knowledge.getPersonalNote()).append("\n");
        }
        return sb.toString();
    }

    /** 数字直接写，字符串一律加双引号并转义，避免冒号、换行破坏 YAML 结构 */
    private void appendYaml(StringBuilder sb, String key, Object value) {
        if (value == null) return;
        if (value instanceof Number) {
            sb.append(key).append(": ").append(value).append('\n');
            return;
        }
        String text = String.valueOf(value).replaceAll("\\s+", " ").trim();
        if (text.isEmpty()) return;
        sb.append(key).append(": \"")
                .append(text.replace("\\", "\\\\").replace("\"", "\\\""))
                .append("\"\n");
    }

    private String formatTime(LocalDateTime time) {
        return time == null ? null : TIME_FORMAT.format(time);
    }

    /** 去掉文件名里的非法字符，并限制长度；空标题给个兜底名 */
    private String safeFileName(String title) {
        String name = title == null ? "" : title.trim();
        name = name.replaceAll("[\\\\/:*?\"<>|\\r\\n\\t]", "_");
        if (name.isBlank()) return "untitled";
        return name.length() > 50 ? name.substring(0, 50) : name;
    }
}
