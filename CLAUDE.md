# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 开发原则

开发过程中必须遵循以下原则（优先级从高到低）：

| 编号 | 原则 | 说明 | 实践 |
|------|------|------|------|
| 001 | 接口先行 | 先定义 API/函数签名，不急着实现 | 先写 `schema.py` 和 `api.py` 路由签名，再实现 `service.py` |
| 002 | 并发执行 | 多个接口/模块同时开发 | 独立模块并行开发，不串行等待 |
| 003 | 立马测试 | 写完立刻跑测试，不等 | 写完一个函数立即 `uv run pytest`，不积累未验证代码 |
| 004 | 迭代直到通过 | 快速失败，快速修复 | 测试失败 → 修复 → 再测，小步迭代 |
| 005 | 基础设施优先 | 先搭框架代码，做好基础设施 | 新模块先建目录结构、model、schema，再写业务逻辑 |
| 006 | 代码与测试一对一 | 一个代码文件对应一个测试文件 | `app/modules/user/service.py` → `tests/modules/user/test_service.py` |
| 007 | 按领域模型组织 | 代码结构 = 业务结构 | 模块放在 `app/modules/{domain}/`，不按技术分层 |
| 008 | 架构思维，技术选型关键 | 选择 > 努力 | 遇到技术决策先评估方案，再动手 |

### 工作流示例

开发新模块时按此顺序：

1. **定义接口** → 创建 `modules/{domain}/schema.py`，定义 Pydantic 模型
2. **定义路由** → 创建 `modules/{domain}/api.py`，定义路由签名（可先返回空响应）
3. **创建模型** → 创建 `modules/{domain}/model.py`，定义 SQLAlchemy 模型
4. **写测试** → 创建 `tests/modules/{domain}/test_api.py`
5. **实现服务** → 创建 `modules/{domain}/service.py`，实现业务逻辑
6. **迭代验证** → 运行测试，修复，重复直到通过
7. **注册路由** → 在 `app/api/__init__.py` 中注册新路由

---

## 项目概述

全栈应用骨架：React + FastAPI + PostgreSQL + Redis

## 开发命令

### 后端 (backend/)

```bash
# 安装依赖
uv sync

# 启动开发服务器 (需要先启动 docker-compose)
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 运行测试 (使用内存 SQLite)
uv run pytest

# 运行单个测试文件
uv run pytest tests/test_api.py -v

# 数据库迁移
uv run alembic revision --autogenerate -m "description"
uv run alembic upgrade head

# 代码检查
uv run ruff check .
uv run mypy app/
```

### 前端 (frontend/)

```bash
# 安装依赖
npm install

# 启动开发服务器 (端口 5173，代理 /api 到后端)
npm run dev

# 构建
npm run build

# 代码检查
npm run lint
```

### 基础设施

```bash
# 启动 PostgreSQL + Redis
docker-compose up -d

# 停止
docker-compose down
```

## 架构

### 后端结构

```
backend/app/
├── main.py              # FastAPI 应用入口，lifespan 管理
├── core/
│   ├── config.py        # Pydantic Settings 配置
│   ├── database.py      # SQLAlchemy async 引擎和会话
│   └── redis.py         # Redis async 客户端
├── api/
│   └── __init__.py      # API 路由聚合
└── modules/             # 按业务领域组织的模块
    ├── auth/            # 认证模块
    │   ├── api.py       # 路由端点
    │   ├── schema.py    # Pydantic 模型
    │   └── service.py   # 业务逻辑
    └── user/            # 用户模块
        ├── api.py
        ├── model.py     # SQLAlchemy 模型
        ├── schema.py
        └── service.py
```

**模块分层模式**：API → Service → Model，依赖注入通过 FastAPI Depends

### 前端结构

```
frontend/src/
├── lib/api.ts           # Axios 实例，带 token 拦截器
├── pages/               # 页面组件
├── services/            # API 调用封装
└── stores/              # Zustand 状态管理
```

**路径别名**：`@/` 映射到 `./src/`

## 关键模式

### 后端响应格式

统一使用 `ApiResponse[T]` 包装响应：
```python
return success(data=..., message="...")
return created(data=..., message="...")
```

### 测试

- 测试数据库使用内存 SQLite (`sqlite+aiosqlite:///:memory:`)
- `conftest.py` 提供 `client` 和 `db_session` fixtures
- pytest 配置在 `pyproject.toml` 中，`asyncio_mode = "auto"`

### 环境变量

后端配置通过 `.env` 文件，由 `pydantic-settings` 加载。关键变量：
- `DATABASE_URL`: PostgreSQL 连接串
- `REDIS_URL`: Redis 连接串
- `SECRET_KEY`: JWT 签名密钥
- `CORS_ORIGINS`: JSON 数组格式的允许源