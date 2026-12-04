export function useApi() {
  const config = useRuntimeConfig()
  const token = useCookie<string | null>('mc_token')
  return <T = any>(path: string, options: any = {}) => {
    const headers = {
      ...(options.headers || {}),
      ...(token.value ? { Authorization: `Bearer ${token.value}` } : {})
    }
    return $fetch<T>(path, {
      baseURL: config.public.apiBase,
      ...options,
      headers
    })
  }
}
