/** @type {import('next').NextConfig} */
const nextConfig = {
  env: {
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL,
    BETTER_AUTH_URL: process.env.BETTER_AUTH_URL,
  },
}

module.exports = nextConfig
