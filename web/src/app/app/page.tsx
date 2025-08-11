'use client'
import { useEffect, useState } from 'react'
import Link from 'next/link'

export default function AppHome(){
  const api = process.env.NEXT_PUBLIC_API_URL || ''
  const [token, setToken] = useState<string | null>(null)
  const [files, setFiles] = useState<any[]>([])

  useEffect(()=>{
    const t = localStorage.getItem('directify_token')
    if(t){ setToken(t); fetchFiles(t) }
  }, [])

  const fetchFiles = async (t:string) => {
    const r = await fetch(api.replace(/\/$/,'') + '/api/files/list', { headers: { Authorization: 'Bearer '+t } })
    if(r.ok){ setFiles(await r.json()) }
  }

  return (
    <main className="container my-10 space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Ваши файлы</h1>
        <Link href="/app/upload" className="btn btn-primary">Загрузить</Link>
      </div>
      <div className="grid gap-4">
        {files.map(f=> (
          <div key={f.id} className="card p-4 flex items-center justify-between">
            <div>
              <div className="font-semibold">{f.filename}</div>
              <div className="text-sm text-white/70">{(f.size_bytes/1024/1024).toFixed(2)} МБ · {f.mime_type}</div>
              <div className="text-sm mt-2">
                <a className="underline" href={f.short_url} target="_blank">Короткая</a> · <a className="underline" href={f.direct_url} target="_blank">Прямая</a>
              </div>
            </div>
            <Link className="btn btn-ghost" href={`/app/files/${f.id}`}>Статистика</Link>
          </div>
        ))}
        {files.length===0 && <div className="text-white/70">Пока пусто. Загрузите первый файл.</div>}
      </div>
    </main>
  )
}
