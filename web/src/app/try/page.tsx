'use client'
import { useState } from 'react'

export default function TryPage(){
  const [file,setFile] = useState<File| null>(null)
  const [res,setRes] = useState<any>(null)
  const [loading,setLoading] = useState(false)
  const api = process.env.NEXT_PUBLIC_API_URL || ''

  const doUpload = async () => {
    if(!file) return
    setLoading(true)
    const fd = new FormData()
    fd.append('upload', file)
    const r = await fetch(api.replace(/\/$/,'') + '/api/test/upload', { method: 'POST', body: fd })
    const j = await r.json()
    setRes(j)
    setLoading(false)
  }

  return (
    <main className="container my-10">
      <h1 className="text-3xl font-bold mb-2">Тест-драйв: загрузите файл до 3 МБ</h1>
      <p className="text-white/80 mb-6">Файл будет доступен по прямой ссылке 3 дня. Можно сразу вставить на Tilda.</p>
      <div className="card p-6">
        <input type="file" onChange={(e)=>setFile(e.target.files?.[0]||null)} />
        <button className="btn btn-primary mt-3" disabled={!file || loading} onClick={doUpload}>
          {loading ? 'Загрузка...' : 'Загрузить'}
        </button>
        {res && res.direct_url && (
          <div className="mt-4 space-y-2">
            <div>Короткая ссылка: <a className="underline" href={res.short_url} target="_blank">{res.short_url}</a></div>
            <div>Прямая ссылка: <a className="underline" href={res.direct_url} target="_blank">{res.direct_url}</a></div>
            <div className="text-xs text-white/60">Сразу скачивает файл (Content-Disposition: attachment)</div>
          </div>
        )}
      </div>
    </main>
  )
}
