---
title: "派聪明 (PaiSmart)"
description: "企业级多租户RAG知识管理系统，支持文档智能解析与检索增强生成"
status: "开发中"
statusColor: "info"
tags: ["Spring Boot 3.4", "Java 17", "Vue 3", "Elasticsearch", "Redis", "Kafka"]
highlights: ["多租户SaaS架构", "完整RAG Pipeline", "企业级设计", "高性能检索"]
heroImage: "/projects/pai-smart.jpg"
demo: null
github: null
techStack:
  - category: "后端"
    techs: ["Spring Boot 3.4.2", "Java 17"]
  - category: "数据库"
    techs: ["MySQL 8.0", "Redis"]
  - category: "搜索引擎"
    techs: ["Elasticsearch 8.10.0"]
  - category: "消息队列"
    techs: ["Apache Kafka"]
  - category: "文档处理"
    techs: ["Apache Tika"]
  - category: "AI集成"
    techs: ["DeepSeek API", "Ollama"]
  - category: "前端"
    techs: ["React", "TypeScript"]
startDate: "2025-10"
endDate: null
---

## 项目简介

派聪明（PaiSmart）是一个面向企业的多租户RAG知识管理系统。它支持多种格式的文档上传、智能解析、向量化存储，并提供基于检索增强生成的智能问答服务。

## 核心功能

### 1. 多格式文档管理
- 支持 PDF、Word、Excel、TXT 等多种格式
- 自动文档解析和文本提取
- 文档版本管理

### 2. 智能文档处理
- 文本分块（Chunking）
- 向量化存储
- 混合检索（关键词 + 向量）

### 3. RAG问答引擎
- 基于上下文的智能问答
- 答案引用来源展示
- 多轮对话支持

### 4. 多租户架构
- 租户数据隔离
- 独立的知识库管理
- 灵活的权限控制

## 技术架构

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   前端 UI   │────▶│  API Gateway │────▶│ Spring Boot │
└─────────────┘     └─────────────┘     └─────────────┘
                                              │
                    ┌─────────────────────────┼─────────────────────────┐
                    │                         │                         │
                    ▼                         ▼                         ▼
            ┌─────────────┐           ┌─────────────┐           ┌─────────────┐
            │   MySQL     │           │ Elasticsearch│           │    Redis    │
            │  (元数据)    │           │  (向量检索)   │           │   (缓存)    │
            └─────────────┘           └─────────────┘           └─────────────┘
```

## 企业级特性

| 特性 | 说明 |
|-----|------|
| 多租户 | 支持SaaS模式，每个租户数据完全隔离 |
| 高可用 | 支持集群部署，故障自动转移 |
| 高性能 | Redis缓存 + ES检索，毫秒级响应 |
| 可扩展 | 微服务架构，按需扩展各模块 |

## 开发状态

项目目前正在积极开发中，核心模块已完成：

- [x] 用户认证系统
- [x] 文档上传和管理
- [x] 文档解析服务
- [x] 向量化存储
- [ ] RAG问答引擎（开发中）
- [ ] 多租户管理（开发中）

## 项目价值

- 企业级架构经验
- Java后端深度实践
- 大规模系统设计能力
- RAG技术企业级应用
