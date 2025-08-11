'use client'
import { useEffect, useState } from 'react'
import { useParams } from 'next/navigation'

export default function FileStats(){
  const { id } = useParams()
  const api = process.env.NEXT_PUBLIC_API_URL || ''
  const [token, setToken] = useState<string | null>(null)
  const [stats, setStats] = useState<any>(null)

  useEffect(()=>{
    const t = localStorage.getItem('directify_token')
    if(t){ setToken(t); fetchStats(t) }
  }, [id])

  const fetchStats = async (t:string) => {
    const r = await fetch(api.replace(/\/$/,'') + '/api/files/'+id+'/stats', { headers: { Authorization: 'Bearer '+t } })
    if(r.ok){ setStats(await r.json()) }
  }

  return (
    <main className="container my-10">
      <h1 className="text-2xl font-bold mb-4">Статистика файла #{id}</h1>
      {stats ? (
        <div className="card p-6">
          <div>Сегодня: {stats.today}</div>
          <div>Всего: {stats.total}</div>
        </div>
      ) : <div>Загрузка...</div>}
    </main>
  )
}
