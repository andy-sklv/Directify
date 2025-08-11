import './globals.css'
import Link from 'next/link'

export const metadata = {
  title: 'Directify — мгновенные прямые ссылки для Тильды',
  description: 'Загружайте файлы и получайте прямые ссылки на скачивание для сайтов на Tilda. 7 дней бесплатно.',
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ru">
      <body>
        <header className="container py-6 flex items-center justify-between">
          <Link href="/" className="font-bold text-xl">Directify</Link>
          <nav className="flex gap-6 text-sm text-white/80">
            <Link href="/#features">Преимущества</Link>
            <Link href="/#pricing">Тарифы</Link>
            <Link href="/try">Тест-драйв</Link>
            <Link href="/app" className="btn btn-primary">Войти</Link>
          </nav>
        </header>
        {children}
        <footer className="container py-12 text-sm text-white/60">
          © {new Date().getFullYear()} Directify · Сделано для Tilda · <a href="https://yookassa.ru" target="_blank" className="underline">ЮKassa</a>
        </footer>
      </body>
    </html>
  )
}
