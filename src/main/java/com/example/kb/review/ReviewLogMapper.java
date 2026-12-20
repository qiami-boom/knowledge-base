package com.example.kb.review;

import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;

/**
 * 复习日志数据访问接口，SQL 本体在 resources/mapper/ReviewLogMapper.xml。
 */
@Mapper
public interface ReviewLogMapper {

    void insert(ReviewLog log);

    /** 从 since 起按日期统计当前用户的复习次数，返回 [{day: "2026-12-18", cnt: 3}] */
    List<Map<String, Object>> countByDay(@Param("userId") Long userId,
                                         @Param("since") LocalDateTime since);

    /** 最近复习记录（含卡面题目和所属知识标题），按时间倒序 */
    List<Map<String, Object>> findRecent(@Param("userId") Long userId,
                                         @Param("limit") int limit);
}
