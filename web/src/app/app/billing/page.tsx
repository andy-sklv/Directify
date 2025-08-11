'use client'
import { useEffect, useState } from 'react'

export default function Billing(){
  const api = process.env.NEXT_PUBLIC_API_URL || ''
  const [token,setToken] = useState<string | null>(null)
  const [period,setPeriod] = useState<'month'|'year'>('month')
  const [tier,setTier] = useState<'lite'|'pro'>('lite')

  useEffect(()=>{ const t = localStorage.getItem('directify_token'); if(t) setToken(t) }, [])

  const startPay = async () => {
    if(!token) return
    const r = await fetch(api.replace(/\/$/,'') + '/api/billing/create-subscription', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: 'Bearer '+token },
      body: JSON.stringify({ period, tier })
    })
    const url = await r.text()
    window.location.href = url.replace(/"/g,'')
  }

  return (
    <main className="container my-10 space-y-6">
      <h1 className="text-2xl font-bold">Подписка</h1>
      <div className="card p-6 space-y-4">
        <div className="flex gap-6">
          <label className="flex items-center gap-2"><input type="radio" checked={period==='month'} onChange={()=>setPeriod('month')} /> Месяц</label>
          <label className="flex items-center gap-2"><input type="radio" checked={period==='year'} onChange={()=>setPeriod('year')} /> Год</label>
        </div>
        <div className="flex gap-6">
          <label className="flex items-center gap-2"><input type="radio" checked={tier==='lite'} onChange={()=>setTier('lite')} /> Lite (до 10 МБ)</label>
          <label className="flex items-center gap-2"><input type="radio" checked={tier==='pro'} onChange={()=>setTier('pro')} /> Pro (до 100 МБ)</label>
        </div>
        <button className="btn btn-primary" onClick={startPay}>Оплатить через ЮKassa</button>
      </div>
    </main>
  )
}
