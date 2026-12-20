-- 个人知识库主表
CREATE TABLE IF NOT EXISTS knowledge (
                                         id            INTEGER PRIMARY KEY AUTOINCREMENT,
                                         title         TEXT NOT NULL,
                                         content       TEXT,
                                         source        TEXT,
                                         category      TEXT,
                                         tags          TEXT,
                                         star_rating   INTEGER,
                                         ai_score      INTEGER,
                                         personal_note TEXT,
                                         created_at    TEXT NOT NULL,
                                         updated_at    TEXT NOT NULL,
                                         summary       TEXT,
                                         status        TEXT NOT NULL DEFAULT 'ACTIVE',
                                         user_id       INTEGER,
                                         batch_id      TEXT
);

-- 复习卡片表：间隔重复（spaced repetition）调度的核心表
-- knowledge (1) ──────< review_card (N)：一条知识可蒸馏多张卡
CREATE TABLE IF NOT EXISTS review_card (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    knowledge_id     INTEGER NOT NULL,          -- 逻辑外键 → knowledge.id（SQLite 外键需 PRAGMA 开启，先靠 service 层保证）
    question         TEXT    NOT NULL,          
    answer           TEXT    NOT NULL,          -- 复习答案：翻面才看
    stage            INTEGER NOT NULL DEFAULT 1, -- 当前阶梯阶数 1~7（1天→2→4→7→15→30→60）
    next_review_at   TEXT    NOT NULL,          -- 下次应复习时间（ISO-8601 文本，索引键）
    last_reviewed_at TEXT,                      -- 最近一次复习时间；NULL = 从未复习过
    created_at       TEXT    NOT NULL,           -- 卡片生成时间
    -- 外键(foreign key):knowledge_id 必须指向一条存在的知识
    -- ON DELETE CASCADE:主表哪条知识被删时，数据库自动删掉这张卡
    FOREIGN KEY (knowledge_id) REFERENCES knowledge(id) ON DELETE CASCADE
);

-- 为最热查询 Q1（查到期）建的索引；IF NOT EXISTS 保证重复启动幂等
CREATE INDEX IF NOT EXISTS idx_review_card_due
    ON review_card(next_review_at);

-- 复习日志：每提交一次自评写一条，用于最近 7 天统计和复习时间线
-- card_id 逻辑外键 → review_card.id；卡片删了日志跟着删
CREATE TABLE IF NOT EXISTS review_log (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    card_id     INTEGER NOT NULL,
    quality     TEXT    NOT NULL,   -- REMEMBERED / FUZZY / FORGOT
    reviewed_at TEXT    NOT NULL,   -- 复习时间（ISO-8601 文本）
    FOREIGN KEY (card_id) REFERENCES review_card(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_review_log_reviewed_at
    ON review_log(reviewed_at);

-- ============ 标签系统：AI 自动打标 + 库内匹配复用 ============

-- 标签主表
-- normalized 是唯一键：规范化后的名称（TagNormalizer 产出），精确匹配靠它
CREATE TABLE IF NOT EXISTS tag (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    NOT NULL,               -- 展示名，如 "Spring Boot"
    category_id INTEGER,                        -- 分类 → category.id（预置 10 类，AI 只能选不能建）
    description TEXT,                           -- 描述：AI 生成，用于消歧 + 喂给匹配 Prompt
    normalized  TEXT    NOT NULL,               -- 规范化名，唯一键
    usage_count INTEGER NOT NULL DEFAULT 0,     -- 被引用次数，标签治理用
    created_at  TEXT    NOT NULL                -- 创建时间
);
CREATE UNIQUE INDEX IF NOT EXISTS uk_tag_normalized ON tag(normalized);
CREATE INDEX        IF NOT EXISTS idx_tag_category   ON tag(category_id);

-- 别名表：同义词/简称的永久映射
-- AI 判定成功后把新写法记成别名，下次直接走 L1 精确匹配，不再调 AI
CREATE TABLE IF NOT EXISTS tag_alias (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    tag_id     INTEGER NOT NULL,                -- → tag.id
    alias      TEXT    NOT NULL,
    normalized TEXT    NOT NULL
);
CREATE UNIQUE INDEX IF NOT EXISTS uk_alias_normalized ON tag_alias(normalized);

-- 知识 ↔ 标签 多对多
-- match_score / match_layer 记录这次匹配的分数与命中层，供覆盖率分析与阈值调优
CREATE TABLE IF NOT EXISTS knowledge_tag (
    knowledge_id INTEGER NOT NULL,              -- → knowledge.id
    tag_id       INTEGER NOT NULL,              -- → tag.id
    match_score  REAL,                          -- 这次匹配得几分
    match_layer  TEXT,                          -- EXACT / ALIAS / AI / CREATED
    PRIMARY KEY (knowledge_id, tag_id)
);

--agent会话笔记，每次和用户聊完存一句“他在学什么、卡在哪、下次从哪继续"
CREATE TABLE IF NOT EXISTS agent_session_note (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL,
    note        TEXT    NOT NULL,
    created_at  TEXT    NOT NULL
);


-- ============ 用户表：登录 / 数据归属 ============
CREATE TABLE IF NOT EXISTS user (
                                    id            INTEGER PRIMARY KEY AUTOINCREMENT,
                                    username      TEXT NOT NULL,
                                    password_hash TEXT NOT NULL,
                                    display_name  TEXT,
                                    agent_rule    TEXT,
                                    created_at    TEXT NOT NULL
);

CREATE UNIQUE INDEX IF NOT EXISTS uk_user_username ON user(username);

-- 演示账号：demonstration / 12345678
-- 密码是 BCrypt 哈希。写进 schema 是为了让"拉下代码的人"和评委能直接登录，
-- 不用自己注册。真实项目不能这么做（哈希不该进仓库）。
-- 改名时注意：username 有唯一索引，旧名换成新名后旧行不会自动消失，要手工清。
INSERT OR IGNORE INTO user (username, password_hash, display_name, agent_rule, created_at)
VALUES ('demonstration',
        '$2a$10$k9XzfSJtTtaaI3oQTjTtoeUmgNEPQh.bKagJW2.a4eP6Ig0K/2vKG',
        '演示账号', 'EXPLAIN', '2026-11-01T00:00:00');