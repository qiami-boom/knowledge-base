package com.example.kb.review;

import com.example.kb.config.BusinessException;
import com.example.kb.config.Result;
import io.swagger.v3.oas.annotations.Operation;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

/**
 * 复习卡片的 HTTP 入口
 * 串联：前端 → 这里 → ReviewService → Mapper
 * 所有返回值都包 Result 信封（前端 axios 拦截器统一取 data.data）
 * 当前用户 id 统一从拦截器写入的 request 属性取，不信任前端传参
 */
@RestController
@RequestMapping("/api/review")
public class ReviewController {

    @Autowired
    private ReviewService reviewService;

    @Operation(summary = "获取待复习卡片")
    @GetMapping("/due")
    public Result<List<ReviewCard>> due(@RequestAttribute("userId") Long userId) {
        return Result.success(reviewService.dueCards(userId));
    }

    @Operation(summary = "提交复习自评")
    @PostMapping("/{id}")
    public Result<ReviewCard> review(@PathVariable Long id,
                                     @RequestParam RecallQuality quality,
                                     @RequestAttribute("userId") Long userId) {
        return Result.success(reviewService.review(id, quality, userId));
    }

    //新端点：为指定知识生成卡片(幂等，重复点不会花钱)
    @Operation(summary = "为指定知识生成复习卡（幂等）")
    @PostMapping("/cards/{knowledgeId}")
    public Result<List<ReviewCard>> createCards(@PathVariable Long knowledgeId,
                                                @RequestAttribute("userId") Long userId) {
        return Result.success(reviewService.createCards(knowledgeId, userId));
    }

    @Operation(summary = "掌握现状：按阶段统计卡片数量")
    @GetMapping("/stats")
    public Result<Map<String, Integer>> stats(@RequestAttribute("userId") Long userId) {
        return Result.success(reviewService.stageStats(userId));
    }

    @Operation(summary = "每条知识的最高复习阶数")
    @GetMapping("/progress")
    public Result<Map<Long, Integer>> progress(@RequestAttribute("userId") Long userId) {
        return Result.success(reviewService.progressMap(userId));
    }

    @Operation(summary = "最近 7 天复习统计与最近复习记录")
    @GetMapping("/history")
    public Result<ReviewHistory> history(@RequestAttribute("userId") Long userId) {
        return Result.success(reviewService.history(userId));
    }

    @Operation(summary = "为某张卡实时生成一道选择题")
    @GetMapping("/cards/{cardId}/quiz")
    public Result<ChoiceQuestion> quiz(@PathVariable Long cardId,
                                       @RequestAttribute("userId") Long userId) {
        ChoiceQuestion question = reviewService.generateQuiz(cardId, userId);
        if (question == null) {
            throw new BusinessException(404, "复习卡不存在");
        }
        return Result.success(question);
    }

}
