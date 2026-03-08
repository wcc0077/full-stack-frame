import { BrowserRouter, Routes, Route, Link } from 'react-router-dom'
import { UsersPage } from './pages/UsersPage'
import { HomePage } from './pages/HomePage'

function App() {
  return (
    <BrowserRouter>
      <div className="container">
        <nav style={{ marginBottom: '2rem', display: 'flex', gap: '1rem' }}>
          <Link to="/" className="btn btn-secondary">首页</Link>
          <Link to="/users" className="btn btn-secondary">用户管理</Link>
        </nav>

        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/users" element={<UsersPage />} />
        </Routes>
      </div>
    </BrowserRouter>
  )
}

export default App