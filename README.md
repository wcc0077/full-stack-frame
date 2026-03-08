# 全栈项目骨架

React + Python(FastAPI) + PostgreSQL + Redis

## 项目结构

```
├── frontend/          # React 前端
├── backend/           # FastAPI 后端
├── docker-compose.yml # 本地开发环境
```

## 快速开始

### 1. 启动数据库服务

```bash
docker-compose up -d
```

### 2. 启动后端 (使用 uv)

```bash
cd backend

# 创建虚拟环境并安装依赖
uv sync

# 激活虚拟环境
# Windows (PowerShell):
.venv\Scripts\activate
# Windows (Git Bash):
source .venv/Scripts/activate
# Linux/macOS:
source .venv/bin/activate

# 复制环境变量文件
cp .env.example .env

# 启动开发服务器
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. 启动前端

```bash
cd frontend
npm install
npm run dev
```

## 技术栈

- **前端**: React 18 + TypeScript + Vite + React Router + Axios + Zustand
- **后端**: Python 3.11+ + FastAPI + SQLAlchemy 2.0(async) + asyncpg + redis[asyncio]
- **数据库**: PostgreSQL 15
- **缓存**: Redis 7
- **包管理**: uv (Python) / npm (Node.js)

## 常用命令

### 后端

```bash
# 安装依赖
uv sync

# 添加依赖
uv add <package>

# 添加开发依赖
uv add --dev <package>

# 运行开发服务器
uv run uvicorn app.main:app --reload

# 运行测试
uv run pytest

# 数据库迁移
uv run alembic revision --autogenerate -m "init"
uv run alembic upgrade head
```

### 前端

```bash
npm run dev      # 开发服务器
npm run build    # 构建生产版本
npm run lint     # 代码检查
```