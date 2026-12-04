<script setup lang="ts">
definePageMeta({ layout: false })
const route = useRoute(); const api = useApi()
const password = ref(''); const confirm = ref(''); const error = ref(''); const success = ref(false); const busy = ref(false)
async function submit() {
  error.value = ''
  if (password.value !== confirm.value) { error.value = 'Your passwords do not match.'; return }
  busy.value = true
  try {
    await api('/api/auth/reset-password', { method: 'POST', body: { token: String(route.query.token || ''), new_password: password.value } })
    success.value = true
  } catch (e: any) { error.value = e?.data?.detail || 'This reset link is invalid or expired.' }
  finally { busy.value = false }
}
</script>
<template>
  <main class="auth-page auth-page-single"><section class="auth-panel"><div class="auth-card">
    <BrandMark /><div class="eyebrow mt-32">SECURE YOUR ACCOUNT</div>
    <h2>Set a new password.</h2><p class="muted">Choose a strong password with at least 8 characters.</p>
    <form v-if="!success" @submit.prevent="submit" class="form-stack">
      <label>New password<input v-model="password" type="password" minlength="8" required /></label>
      <label>Confirm new password<input v-model="confirm" type="password" required /></label>
      <p v-if="error" class="error-text">{{ error }}</p>
      <button class="btn btn-primary btn-wide" :disabled="busy">{{ busy ? 'Updating…' : 'Update password' }}</button>
    </form>
    <div v-else class="success-panel"><span>✓</span><b>Password updated</b><p>You can now sign in with your new password.</p><NuxtLink to="/" class="btn btn-primary btn-wide">Go to sign in</NuxtLink></div>
  </div></section></main>
</template>
