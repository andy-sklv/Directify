/** @type {import('next').NextConfig} */
const nextConfig = {
  experimental: { appDir: true },
  output: 'standalone',
  env: {
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || 'https://'+(process.env.PUBLIC_APP_DOMAIN || 'localhost')
  }
}
export default nextConfig
