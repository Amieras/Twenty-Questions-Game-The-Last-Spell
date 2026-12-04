type Player = {
  id: number
  email: string
  username: string
  player_id: string
  wins: number
  games_played: number
  total_score: number
  best_score: number
}

export function useAuth() {
  const token = useCookie<string | null>('mc_token', { sameSite: 'lax', secure: !import.meta.dev })
  const user = useState<Player | null>('mc_user', () => null)
  const api = useApi()

  async function login(email: string, password: string) {
    const result: any = await api('/api/auth/login', { method: 'POST', body: { email, password } })
    token.value = result.access_token
    user.value = result.user
    return result.user
  }

  async function register(email: string, username: string, password: string) {
    const result: any = await api('/api/auth/register', { method: 'POST', body: { email, username, password } })
    token.value = result.access_token
    user.value = result.user
    return result.user
  }

  async function fetchMe() {
    if (!token.value) return null
    user.value = await api<Player>('/api/auth/me')
    return user.value
  }

  async function refreshMe() {
    try { return await fetchMe() } catch { logout(); return null }
  }

  function logout() {
    token.value = null
    user.value = null
    return navigateTo('/')
  }

  return { token, user, login, register, fetchMe, refreshMe, logout }
}
