export function HomePage() {
  return (
    <div>
      <h1 style={{ marginBottom: '1rem' }}>欢迎来到全栈应用</h1>
      <div className="card">
        <h2>技术栈</h2>
        <ul style={{ marginTop: '0.5rem', paddingLeft: '1.5rem' }}>
          <li>前端: React 18 + TypeScript + Vite</li>
          <li>状态管理: Zustand</li>
          <li>数据请求: TanStack Query + Axios</li>
          <li>后端: Python + FastAPI</li>
          <li>数据库: PostgreSQL (异步连接)</li>
          <li>缓存: Redis (异步连接)</li>
        </ul>
      </div>
      <div className="card">
        <h2>快速开始</h2>
        <ol style={{ marginTop: '0.5rem', paddingLeft: '1.5rem' }}>
          <li>启动数据库: <code>docker-compose up -d</code></li>
          <li>启动后端: <code>cd backend && uvicorn app.main:app --reload</code></li>
          <li>启动前端: <code>cd frontend && npm run dev</code></li>
        </ol>
      </div>
      <div className="card">
        <h2>API 文档</h2>
        <p style={{ marginTop: '0.5rem' }}>
          后端启动后访问:
          <a href="http://localhost:8000/docs" target="_blank" rel="noopener noreferrer" style={{ marginLeft: '0.5rem', color: 'var(--primary-color)' }}>
            http://localhost:8000/docs
          </a>
        </p>
      </div>
    </div>
  )
}