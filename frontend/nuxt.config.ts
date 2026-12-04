export default defineNuxtConfig({
  compatibilityDate: '2025-07-15',
  devtools: { enabled: true },
  css: ['~/assets/css/main.css'],
  runtimeConfig: {
    public: {
      apiBase: process.env.NUXT_PUBLIC_API_BASE || 'http://127.0.0.1:8000'
    }
  },
  app: {
    head: {
      title: 'Mystery Club — Twenty Questions',
      meta: [
        { name: 'description', content: 'A social guessing game powered by an AI host.' },
        { name: 'theme-color', content: '#0b0a16' }
      ]
    }
  }
})
