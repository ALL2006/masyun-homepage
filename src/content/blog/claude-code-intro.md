---
title: "Claude Code完全指南（一）：安装与配置"
description: "从零开始配置Claude Code，让你拥有一个强大的AI编程助手"
pubDate: 2026-01-05
series: "Claude Code深度解析"
tags: ["Claude Code", "AI编程", "开发工具"]
heroImage: "/blog/claude-code.jpg"
---

## 什么是Claude Code？

Claude Code是Anthropic官方推出的AI编程助手命令行工具，它可以直接在终端中使用，帮助你：

- 读写和编辑代码
- 执行终端命令
- 搜索和分析代码库
- 完成复杂的编程任务

## 安装前的准备

### 1. 安装Node.js

确保你的系统安装了Node.js 18+：

```bash
node --version
```

### 2. 安装Git

Claude Code需要Git来追踪代码变更：

```bash
git --version
```

## 安装Claude Code

```bash
npm install -g @anthropic-ai/claude-code
```

## 基础配置

### 设置API Key

```bash
claude config set apiKey YOUR_API_KEY
```

### 验证安装

```bash
claude --version
```

## 国内用户优化配置

如果你在国内，可能需要配置代理：

```bash
claude config set proxy http://127.0.0.1:7890
```

## 下一步

安装完成后，你就可以开始在项目中使用Claude Code了。在下一篇文章中，我们将介绍Skills系统，让Claude Code更懂你的需求。

---

> 本文属于《Claude Code深度解析》系列，该系列共6篇文章。
