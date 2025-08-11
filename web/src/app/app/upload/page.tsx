'use client'
import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'

export default function UploadPage(){
  const api = process.env.NEXT_PUBLIC_API_URL || ''
  const [token, setToken] = useState<string | null>(null)
  const [file,setFile] = useState<File| null>(null)
  const [err,setErr] = useState<string| null>(null)
  const router = useRouter()

  useEffect(()=>{ const t = localStorage.getItem('directify_token'); if(t) setToken(t) }, [])

  const doUpload = async () => {
    if(!file || !token) return
    setErr(null)
    const fd = new FormData()
    fd.append('upload', file)
    const r = await fetch(api.replace(/\/$/,'') + '/api/files/upload', { method: 'POST', headers: { Authorization: 'Bearer '+token }, body: fd })
    if(!r.ok){ const j = await r.json(); setErr(j.detail||'Ошибка'); return }
    router.push('/app')
  }
  return (
    <main className="container my-10">
      <h1 className="text-2xl font-bold mb-4">Загрузка файла</h1>
      <input type="file" onChange={(e)=>setFile(e.target.files?.[0]||null)} />
      <div className="mt-4 flex gap-3">
        <button className="btn btn-primary" disabled={!file} onClick={doUpload}>Загрузить</button>
        {err && <div className="text-red-400">{err}</div>}
      </div>
    </main>
  )
}
