<script setup lang="ts">
definePageMeta({ layout: false })
const { login, token } = useAuth()
const email = ref('')
const password = ref('')
const error = ref('')
const busy = ref(false)
onMounted(() => { if (token.value) navigateTo('/dashboard') })
async function submit() {
  error.value = ''; busy.value = true
  try { await login(email.value, password.value); await navigateTo('/dashboard') }
  catch (e: any) { error.value = e?.data?.detail || 'Unable to sign in. Please try again.' }
  finally { busy.value = false }
}
</script>
<template>
  <main class="auth-page">
    <section class="auth-visual">
      <div class="visual-glow glow-one"></div><div class="visual-glow glow-two"></div>
      <BrandMark />
      <div class="visual-copy">
        <div class="eyebrow"><span class="pulse-dot"></span> THE GUESSING GAME, REIMAGINED</div>
        <h1>Think sharp.<br><span>Guess smarter.</span></h1>
        <p>Twenty questions. One mystery. A place on the leaderboard waiting for you.</p>
        <div class="floating-cards">
          <div class="float-card card-a"><span>✦</span><b>20</b><small>CHANCES</small></div>
          <div class="float-card card-b"><span>?</span><b>01</b><small>SECRET</small></div>
          <div class="float-card card-c"><span>♛</span><b>TOP</b><small>PLAYER</small></div>
        </div>
      </div>
      <div class="visual-footer">A LITTLE CURIOSITY GOES A LONG WAY.</div>
    </section>
    <section class="auth-panel">
      <div class="auth-card">
        <div class="mobile-brand"><BrandMark /></div>
        <div class="eyebrow">WELCOME BACK</div>
        <h2>Enter the club.</h2>
        <p class="muted">Your next mystery is just around the corner.</p>
        <form @submit.prevent="submit" class="form-stack">
          <label>Email address<input v-model="email" type="email" placeholder="you@example.com" autocomplete="email" required /></label>
          <label>Password<input v-model="password" type="password" placeholder="Enter your password" autocomplete="current-password" required /></label>
          <div class="form-between"><NuxtLink to="/forgot-password">Forgot password?</NuxtLink></div>
          <p v-if="error" class="error-text">{{ error }}</p>
          <button class="btn btn-primary btn-wide" :disabled="busy">{{ busy ? 'Signing in…' : 'Sign in to play' }} <span>→</span></button>
        </form>
        <div class="auth-divider"><span>NEW AROUND HERE?</span></div>
        <NuxtLink to="/register" class="btn btn-outline btn-wide">Create your account</NuxtLink>
        <p class="fine-print">By continuing, you agree to play fair and keep the mystery alive.</p>
      </div>
    </section>
  </main>
</template>
