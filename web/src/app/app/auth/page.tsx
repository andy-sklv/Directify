'use client'
import { useState } from 'react'
import { useRouter } from 'next/navigation'

export default function Auth(){
  const api = process.env.NEXT_PUBLIC_API_URL || ''
  const [email,setEmail] = useState('')
  const [password,setPassword] = useState('')
  const [mode,setMode] = useState<'login'|'register'>('register')
  const [err,setErr] = useState<string| null>(null)
  const router = useRouter()

  const submit = async () => {
    setErr(null)
    const endpoint = mode==='register' ? '/api/auth/register' : '/api/auth/login'
    const body = mode==='register' ? { email, password } : { email, password }
    const r = await fetch(api.replace(/\/$/,'') + endpoint, { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(body)})
    const j = await r.json()
    if(!r.ok){ setErr(j.detail||'Ошибка'); return }
    if(mode==='register'){
      // auto-login
      const r2 = await fetch(api.replace(/\/$/,'') + '/api/auth/login', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({email,password})})
      const j2 = await r2.json()
      localStorage.setItem('directify_token', j2.token)
    } else {
      localStorage.setItem('directify_token', j.token)
    }
    router.push('/app')
  }

  return (
    <main className="container my-10 max-w-md">
      <h1 className="text-2xl font-bold mb-4">{mode==='register'?'Регистрация':'Вход'}</h1>
      <div className="card p-6 space-y-3">
        <input className="w-full px-3 py-2 bg-white/10 rounded" placeholder="Email" value={email} onChange={e=>setEmail(e.target.value)} />
        <input type="password" className="w-full px-3 py-2 bg-white/10 rounded" placeholder="Пароль" value={password} onChange={e=>setPassword(e.target.value)} />
        <button className="btn btn-primary" onClick={submit}>{mode==='register'?'Зарегистрироваться':'Войти'}</button>
        {err && <div className="text-red-400">{err}</div>}
        <button className="btn btn-ghost" onClick={()=>setMode(mode==='register'?'login':'register')}>Переключить на {mode==='register'?'Вход':'Регистрацию'}</button>
      </div>
    </main>
  )
}
