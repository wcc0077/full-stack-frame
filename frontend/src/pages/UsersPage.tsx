import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { userApi, User, CreateUserInput } from '@/services/userService'

export function UsersPage() {
  const queryClient = useQueryClient()
  const [isCreating, setIsCreating] = useState(false)

  // 获取用户列表
  const { data: usersData, isLoading, error } = useQuery({
    queryKey: ['users'],
    queryFn: () => userApi.getUsers(),
  })

  // 创建用户
  const createMutation = useMutation({
    mutationFn: (data: CreateUserInput) => userApi.createUser(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['users'] })
      setIsCreating(false)
    },
  })

  // 删除用户
  const deleteMutation = useMutation({
    mutationFn: (id: number) => userApi.deleteUser(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['users'] })
    },
  })

  if (isLoading) return <div>加载中...</div>
  if (error) return <div>加载失败</div>

  const users = usersData?.items ?? []
  const total = usersData?.total ?? 0

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
        <h1>用户管理 <span style={{ fontSize: '0.875rem', color: '#6b7280' }}>(共 {total} 人)</span></h1>
        <button
          className="btn btn-primary"
          onClick={() => setIsCreating(true)}
        >
          添加用户
        </button>
      </div>

      {isCreating && (
        <CreateUserForm
          onSubmit={(data) => createMutation.mutate(data)}
          onCancel={() => setIsCreating(false)}
          isLoading={createMutation.isPending}
        />
      )}

      <div>
        {users.length === 0 ? (
          <div className="card">暂无用户数据</div>
        ) : (
          users.map((user) => (
            <UserCard
              key={user.id}
              user={user}
              onDelete={() => deleteMutation.mutate(user.id)}
            />
          ))
        )}
      </div>
    </div>
  )
}

function UserCard({ user, onDelete }: { user: User; onDelete: () => void }) {
  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <h3 style={{ marginBottom: '0.25rem' }}>{user.username}</h3>
          <p style={{ color: '#6b7280', fontSize: '0.875rem' }}>{user.email}</p>
          {user.phone && (
            <p style={{ color: '#6b7280', fontSize: '0.875rem' }}>手机: {user.phone}</p>
          )}
          <span
            style={{
              display: 'inline-block',
              marginTop: '0.5rem',
              padding: '0.25rem 0.5rem',
              fontSize: '0.75rem',
              borderRadius: '4px',
              backgroundColor: user.is_active ? '#d1fae5' : '#fee2e2',
              color: user.is_active ? '#065f46' : '#991b1b',
            }}
          >
            {user.is_active ? '活跃' : '禁用'}
          </span>
        </div>
        <button className="btn btn-secondary" onClick={onDelete}>
          删除
        </button>
      </div>
    </div>
  )
}

function CreateUserForm({
  onSubmit,
  onCancel,
  isLoading,
}: {
  onSubmit: (data: CreateUserInput) => void
  onCancel: () => void
  isLoading: boolean
}) {
  const [formData, setFormData] = useState<CreateUserInput>({
    username: '',
    email: '',
    password: '',
    phone: '',
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    onSubmit(formData)
  }

  return (
    <div className="card">
      <h3 style={{ marginBottom: '1rem' }}>创建用户</h3>
      <form onSubmit={handleSubmit}>
        <div style={{ marginBottom: '1rem' }}>
          <label style={{ display: 'block', marginBottom: '0.25rem' }}>用户名</label>
          <input
            className="input"
            value={formData.username}
            onChange={(e) => setFormData({ ...formData, username: e.target.value })}
            required
          />
        </div>
        <div style={{ marginBottom: '1rem' }}>
          <label style={{ display: 'block', marginBottom: '0.25rem' }}>邮箱</label>
          <input
            className="input"
            type="email"
            value={formData.email}
            onChange={(e) => setFormData({ ...formData, email: e.target.value })}
            required
          />
        </div>
        <div style={{ marginBottom: '1rem' }}>
          <label style={{ display: 'block', marginBottom: '0.25rem' }}>手机号</label>
          <input
            className="input"
            type="tel"
            value={formData.phone ?? ''}
            onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
            placeholder="选填"
          />
        </div>
        <div style={{ marginBottom: '1rem' }}>
          <label style={{ display: 'block', marginBottom: '0.25rem' }}>密码</label>
          <input
            className="input"
            type="password"
            value={formData.password}
            onChange={(e) => setFormData({ ...formData, password: e.target.value })}
            required
          />
        </div>
        <div style={{ display: 'flex', gap: '0.5rem' }}>
          <button type="submit" className="btn btn-primary" disabled={isLoading}>
            {isLoading ? '创建中...' : '创建'}
          </button>
          <button type="button" className="btn btn-secondary" onClick={onCancel}>
            取消
          </button>
        </div>
      </form>
    </div>
  )
}