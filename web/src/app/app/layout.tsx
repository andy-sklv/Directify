import '../globals.css'
import Link from 'next/link'

export default function AppLayout({ children }:{children: React.ReactNode}){
  return (
    <html lang="ru">
      <body>
        <header className="container py-6 flex items-center justify-between">
          <Link href="/" className="font-bold text-xl">Directify</Link>
          <nav className="flex gap-6 text-sm text-white/80">
            <Link href="/app">Файлы</Link>
            <Link href="/app/billing">Подписка</Link>
            <Link href="/app/auth">Войти</Link>
          </nav>
        </header>
        {children}
      </body>
    </html>
  )
}
