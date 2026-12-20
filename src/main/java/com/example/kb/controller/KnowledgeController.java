package com.example.kb.controller;

import com.example.kb.config.Result;
import com.example.kb.entity.Knowledge;
import com.example.kb.mapper.KnowledgeMapper;
import com.example.kb.review.ReviewService;
import com.example.kb.service.KnowledgeExportService;
import com.example.kb.service.KnowledgeService;
import com.example.kb.service.dto.CondenseKnowledgeRequest;
import com.example.kb.service.dto.KnowledgeRequest;
import jakarta.validation.Valid;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ContentDisposition;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDate;
import java.util.List;

/**
 * 知识库 HTTP 入口。
 * 当前用户 id 由 AuthInterceptor 写入 request 属性，这里统一取用后传给 Service；
 * 不信任任何前端传入的 userId。
 */
@Slf4j
@RestController
@RequestMapping("/api/knowledges")
@CrossOrigin(origins = "*")
public class KnowledgeController {

    @Autowired
    private KnowledgeService knowledgeService;

    @Autowired
    private ReviewService reviewService;

    @Autowired
    private KnowledgeExportService knowledgeExportService;

    @GetMapping
    public Result<List<Knowledge>> getAll(@RequestAttribute("userId") Long userId){
        return Result.success(knowledgeService.findAll(userId));
    }

    @GetMapping("/{id}")
    public Result<Knowledge> findById(@PathVariable Long id,
                                      @RequestAttribute("userId") Long userId){
        Knowledge knowledge = knowledgeService.findById(id, userId);
        return Result.success(knowledge);
    }

    /**
     * 导出当前用户全部正式知识为 Markdown ZIP。
     * 响应是文件流不是 JSON，因此不包 Result 信封，前端用 blob 接收。
     */
    @GetMapping("/export")
    public ResponseEntity<byte[]> export(@RequestAttribute("userId") Long userId) {
        byte[] zip = knowledgeExportService.exportZip(userId);
        String fileName = "knowledge-base-" + LocalDate.now() + ".zip";
        return ResponseEntity.ok()
                .header(HttpHeaders.CONTENT_DISPOSITION,
                        ContentDisposition.attachment().filename(fileName).build().toString())
                .contentType(MediaType.parseMediaType("application/zip"))
                .contentLength(zip.length)
                .body(zip);
    }

    @PostMapping//@Valid 表示“让 Spring 对这个 DTO 执行字段校验”。如果没有 @Valid，字段上的 @NotBlank 等规则不会生效
    public Result<Knowledge> add(@Valid @RequestBody KnowledgeRequest request,
                                 @RequestAttribute("userId") Long userId) {
        return Result.success(knowledgeService.add(request, userId));
    }

    @PutMapping("/{id}")
    public Result<Knowledge> update(@PathVariable Long id,
                                    @Valid @RequestBody KnowledgeRequest request,
                                    @RequestAttribute("userId") Long userId){
        return Result.success(knowledgeService.update(id,request, userId));
    }

    @PostMapping("/{id}/condense")
    public Result<Knowledge> condense(
            @PathVariable Long id,
            @RequestBody(required = false) CondenseKnowledgeRequest request,
            @RequestAttribute("userId") Long userId) {
        boolean keepOriginal = request != null && request.shouldKeepOriginal();
        return Result.success(knowledgeService.condense(
                id,
                keepOriginal,
                userId
        ));
    }

    @PostMapping("/{id}/tags/generate")
    public Result<Knowledge> generateTags(@PathVariable Long id,
                                          @RequestAttribute("userId") Long userId) {
        return Result.success(knowledgeService.generateTags(id, userId));
    }

    @DeleteMapping("/{id}")
    public Result<Void> delete(@PathVariable Long id,
                               @RequestAttribute("userId") Long userId){
        knowledgeService.delete(id, userId);
        return Result.success();
    }

    @PostMapping("/{id}/confirm")
    public Result<Void> confirm(@PathVariable Long id,
                                @RequestAttribute("userId") Long userId) {
        knowledgeService.confirmDraft(id, userId);

        // 入库后顺手建复习卡，补上"存了却不会复习"的断裂。
        // 建卡要调 AI，可能失败；失败不影响入库，用户还能在详情页手动补。
        try {
            reviewService.createCards(id, userId);
        } catch (Exception e) {
            log.warn("自动建卡失败，不影响入库：{}", e.getMessage());
        }

        return Result.success();
    }

    @PostMapping("/{id}/discard")
    public Result<Void> discard(@PathVariable Long id,
                                @RequestAttribute("userId") Long userId) {
        knowledgeService.discardDraft(id, userId);
        return Result.success();
    }
}
