<script setup lang="ts">
definePageMeta({ layout: false })
const api = useApi()
const email = ref(''); const error = ref(''); const message = ref(''); const busy = ref(false)
async function submit() {
  error.value = ''; message.value = ''; busy.value = true
  try {
    const result: any = await api('/api/auth/forgot-password', { method: 'POST', body: { email: email.value } })
    message.value = result.message
    if (result.dev_reset_token) await navigateTo({ path: '/reset-password', query: { token: result.dev_reset_token } })
  } catch (e: any) { error.value = e?.data?.detail || 'Could not process the request.' }
  finally { busy.value = false }
}
</script>
<template>
  <main class="auth-page auth-page-single">
    <section class="auth-panel"><div class="auth-card">
      <BrandMark /><div class="eyebrow mt-32">ACCOUNT RECOVERY</div>
      <h2>Forgot your password?</h2><p class="muted">Enter the email linked to your account. We'll help you get back in.</p>
      <form @submit.prevent="submit" class="form-stack">
        <label>Email address<input v-model="email" type="email" placeholder="you@example.com" required /></label>
        <p v-if="error" class="error-text">{{ error }}</p><p v-if="message" class="success-text">{{ message }}</p>
        <button class="btn btn-primary btn-wide" :disabled="busy">{{ busy ? 'Checking…' : 'Continue' }} <span>→</span></button>
      </form>
      <p class="auth-switch"><NuxtLink to="/">← Back to sign in</NuxtLink></p>
      <p class="fine-print">Local development uses a test reset token. A production deployment needs an email delivery provider.</p>
    </div></section>
  </main>
</template>
