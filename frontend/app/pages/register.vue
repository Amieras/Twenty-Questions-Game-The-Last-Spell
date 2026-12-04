<script setup lang="ts">
definePageMeta({ layout: false })
const { register } = useAuth()
const email = ref(''); const username = ref(''); const password = ref(''); const confirm = ref('')
const error = ref(''); const busy = ref(false)
async function submit() {
  error.value = ''
  if (password.value !== confirm.value) { error.value = 'Your passwords do not match.'; return }
  busy.value = true
  try { await register(email.value, username.value, password.value); await navigateTo('/dashboard') }
  catch (e: any) { error.value = e?.data?.detail || 'Could not create your account.' }
  finally { busy.value = false }
}
</script>
<template>
  <main class="auth-page auth-page-single">
    <section class="auth-panel">
      <div class="auth-card">
        <BrandMark />
        <div class="eyebrow mt-32">YOUR PLAYER JOURNEY STARTS HERE</div>
        <h2>Join the club.</h2>
        <p class="muted">Create your player profile and claim your unique ID.</p>
        <form @submit.prevent="submit" class="form-stack">
          <label>Username<input v-model="username" minlength="3" maxlength="24" pattern="[A-Za-z0-9_]+" placeholder="Choose a username" required /><small>3–24 characters. Letters, numbers and underscores.</small></label>
          <label>Email address<input v-model="email" type="email" placeholder="you@example.com" required /></label>
          <label>Password<input v-model="password" type="password" minlength="8" placeholder="At least 8 characters" required /></label>
          <label>Confirm password<input v-model="confirm" type="password" placeholder="Enter it again" required /></label>
          <p v-if="error" class="error-text">{{ error }}</p>
          <button class="btn btn-primary btn-wide" :disabled="busy">{{ busy ? 'Creating account…' : 'Create my player account' }} <span>→</span></button>
        </form>
        <p class="auth-switch">Already a member? <NuxtLink to="/">Sign in</NuxtLink></p>
      </div>
    </section>
  </main>
</template>
