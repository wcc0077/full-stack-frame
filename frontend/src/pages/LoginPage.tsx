import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { api } from '@/lib/api'

interface SendCodeResponse {
  success: boolean
  message: string
  code?: string
}

interface LoginResponse {
  token: {
    access_token: string
    token_type: string
    expires_in: number
  }
  user_id: number
  phone: string
  username: string | null
}

export function LoginPage() {
  const [phone, setPhone] = useState('')
  const [code, setCode] = useState('')
  const [countdown, setCountdown] = useState(0)

  // 发送验证码
  const sendCodeMutation = useMutation({
    mutationFn: async (phone: string) => {
      const response = await api.post<{ data: SendCodeResponse }>('/auth/send-code', { phone })
      return response.data.data
    },
    onSuccess: (data) => {
      // 开始倒计时
      setCountdown(60)
      const timer = setInterval(() => {
        setCountdown((prev) => {
          if (prev <= 1) {
            clearInterval(timer)
            return 0
          }
          return prev - 1
        })
      }, 1000)

      // 开发环境显示验证码
      if (data.code) {
        alert(`验证码: ${data.code}`)
      }
    },
  })

  // 登录
  const loginMutation = useMutation({
    mutationFn: async ({ phone, code }: { phone: string; code: string }) => {
      const response = await api.post<{ data: LoginResponse }>('/auth/login/phone', { phone, code })
      return response.data.data
    },
    onSuccess: (data) => {
      // 存储 token
      localStorage.setItem('token', data.token.access_token)
      localStorage.setItem('user', JSON.stringify({
        id: data.user_id,
        phone: data.phone,
        username: data.username,
      }))
      alert('登录成功！')
      // 可以在这里跳转到首页或其他页面
      window.location.href = '/'
    },
  })

  const handleSendCode = () => {
    if (!phone.match(/^1[3-9]\d{9}$/)) {
      alert('请输入正确的手机号')
      return
    }
    sendCodeMutation.mutate(phone)
  }

  const handleLogin = (e: React.FormEvent) => {
    e.preventDefault()
    if (!phone.match(/^1[3-9]\d{9}$/)) {
      alert('请输入正确的手机号')
      return
    }
    if (!code || code.length < 4) {
      alert('请输入验证码')
      return
    }
    loginMutation.mutate({ phone, code })
  }

  return (
    <div style={{
      maxWidth: '400px',
      margin: '100px auto',
      padding: '2rem',
      background: 'white',
      borderRadius: '8px',
      boxShadow: '0 2px 10px rgba(0,0,0,0.1)'
    }}>
      <h1 style={{ textAlign: 'center', marginBottom: '2rem' }}>手机号登录</h1>

      <form onSubmit={handleLogin}>
        <div style={{ marginBottom: '1rem' }}>
          <label style={{ display: 'block', marginBottom: '0.5rem' }}>手机号</label>
          <input
            type="tel"
            className="input"
            placeholder="请输入手机号"
            value={phone}
            onChange={(e) => setPhone(e.target.value)}
            disabled={loginMutation.isPending}
          />
        </div>

        <div style={{ marginBottom: '1.5rem' }}>
          <label style={{ display: 'block', marginBottom: '0.5rem' }}>验证码</label>
          <div style={{ display: 'flex', gap: '0.5rem' }}>
            <input
              type="text"
              className="input"
              placeholder="请输入验证码"
              value={code}
              onChange={(e) => setCode(e.target.value)}
              maxLength={6}
              disabled={loginMutation.isPending}
              style={{ flex: 1 }}
            />
            <button
              type="button"
              className="btn btn-secondary"
              onClick={handleSendCode}
              disabled={countdown > 0 || sendCodeMutation.isPending || loginMutation.isPending}
              style={{ minWidth: '100px' }}
            >
              {countdown > 0 ? `${countdown}s` : sendCodeMutation.isPending ? '发送中...' : '获取验证码'}
            </button>
          </div>
        </div>

        {sendCodeMutation.isError && (
          <p style={{ color: 'red', fontSize: '0.875rem', marginBottom: '1rem' }}>
            验证码发送失败，请重试
          </p>
        )}

        {loginMutation.isError && (
          <p style={{ color: 'red', fontSize: '0.875rem', marginBottom: '1rem' }}>
            登录失败，请检查验证码是否正确
          </p>
        )}

        <button
          type="submit"
          className="btn btn-primary"
          style={{ width: '100%' }}
          disabled={loginMutation.isPending}
        >
          {loginMutation.isPending ? '登录中...' : '登录'}
        </button>
      </form>

      <p style={{
        textAlign: 'center',
        marginTop: '1rem',
        fontSize: '0.75rem',
        color: '#9ca3af'
      }}>
        首次登录将自动注册账号
      </p>
    </div>
  )
}