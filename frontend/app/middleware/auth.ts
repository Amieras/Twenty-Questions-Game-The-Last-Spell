export default defineNuxtRouteMiddleware(async () => {
  const { token, user, fetchMe } = useAuth()
  if (!token.value) return navigateTo('/')
  if (!user.value) {
    try { await fetchMe() } catch { return navigateTo('/') }
  }
})
