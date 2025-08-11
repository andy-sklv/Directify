import Link from 'next/link'

const Feature = ({title, children}:{title:string, children:React.ReactNode}) => (
  <div className="card p-6">
    <h3 className="text-lg font-semibold mb-2">{title}</h3>
    <p className="text-white/80">{children}</p>
  </div>
)

export default function Page() {
  return (
    <main>
      <section className="container gradient rounded-3xl p-10 mt-8">
        <div className="grid md:grid-cols-2 gap-10">
          <div className="space-y-6">
            <h1 className="text-4xl md:text-6xl font-extrabold leading-tight">Прямые ссылки на скачивание<br/>для сайтов на Tilda</h1>
            <p className="text-xl text-white/80">Пробный период 7 дней, затем от 39 ₽/мес. Быстрая загрузка, короткие ссылки, статистика, свой домен.</p>
            <div className="flex gap-3">
              <Link className="btn btn-primary" href="/app">Зарегистрироваться</Link>
              <Link className="btn btn-ghost" href="/try">Попробовать без регистрации</Link>
            </div>
          </div>
          <div className="card p-6">
            <div className="text-sm text-white/70">Как это работает</div>
            <ol className="mt-3 space-y-2 list-decimal list-inside text-white/90">
              <li>Загружаете файл в Directify</li>
              <li>Получаете короткую прямую ссылку</li>
              <li>Вставляете её в кнопку/ссылку на Tilda</li>
              <li>Пользователь сразу получает файл (Content-Disposition: attachment)</li>
            </ol>
            <div className="mt-4 text-xs text-white/60">Совместимо с кастомными доменами и HTTPS</div>
          </div>
        </div>
      </section>

      <section id="features" className="container grid md:grid-cols-3 gap-6 my-16">
        <Feature title="Настоящие прямые ссылки">
          Dropbox/Google Drive часто не дают прямой линк, Tilda сама не хостит файлы. Мы отдаём файл напрямую и сразу запускаем скачивание.
        </Feature>
        <Feature title="Скорость и стабильность">
          Файлы лежат на нашем сервере, мгновенная выдача и контроль загруженности. Ограничений на клики нет.
        </Feature>
        <Feature title="Короткие URL + свой домен">
          Создавайте короткие ссылки на домене dl.вашдомен.ru. Добавляйте свой домен через TXT-подтверждение.
        </Feature>
        <Feature title="Статистика скачиваний">
          Счётчик загрузок, сегодня/за всё время, IP/UA/реферер для аналитики.
        </Feature>
        <Feature title="Тест-драйв без регистрации">
          Загрузите файл до 3 МБ на 3 дня, чтобы проверить, как это работает на вашем сайте.
        </Feature>
        <Feature title="ЮKassa и автопродление">
          Рекуррентные списания по сохранённому способу оплаты. Отписаться можно в 1 клик.
        </Feature>
      </section>

      <section id="pain" className="container my-16">
        <h2 className="text-3xl font-bold mb-4">Почему это нужно пользователям Tilda?</h2>
        <ul className="list-disc pl-6 space-y-2 text-white/80">
          <li>Встроенные формы Tilda хранят файлы только в облаках и ограничивают прямые ссылки (лимит 10 кликов на файл, макс. 30 МБ).</li>
          <li>Нельзя просто «положить файл на сайт» — Tilda не даёт загрузку файлов напрямую, приходится использовать сторонние хранилища.</li>
          <li>Для HTML5‑видео и других блоков требуется именно прямая ссылка на файл — Dropbox/Google Drive часто не подходят.</li>
        </ul>
      </section>

      <section id="pricing" className="container my-16">
        <h2 className="text-3xl font-bold mb-6">Тарифы</h2>
        <div className="grid md:grid-cols-2 gap-6">
          <div className="card p-6">
            <h3 className="text-xl font-semibold">Lite — до 10 МБ / файл</h3>
            <p className="text-white/80">39 ₽/мес или 290 ₽/год</p>
            <ul className="list-disc pl-6 my-4 text-white/80">
              <li>Прямые ссылки и короткие URL</li>
              <li>Статистика скачиваний</li>
              <li>Свой домен</li>
            </ul>
            <Link className="btn btn-primary" href="/app/billing">Выбрать</Link>
          </div>
          <div className="card p-6 border-accent border">
            <h3 className="text-xl font-semibold">Pro — до 100 МБ / файл</h3>
            <p className="text-white/80">78 ₽/мес или 580 ₽/год</p>
            <ul className="list-disc pl-6 my-4 text-white/80">
              <li>Все из Lite</li>
              <li>Больше размер файлов</li>
            </ul>
            <Link className="btn btn-primary" href="/app/billing">Выбрать</Link>
          </div>
        </div>
      </section>
    </main>
  )
}
