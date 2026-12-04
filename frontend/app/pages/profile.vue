<script setup lang="ts">
definePageMeta({ middleware: 'auth' })
const { user, refreshMe } = useAuth(); const api = useApi()
const username = ref(''); const current = ref(''); const next = ref(''); const confirm = ref('')
const profileMessage = ref(''); const passwordMessage = ref(''); const error = ref(''); const busy = ref(false); const recentGames = ref<any[]>([])
onMounted(async () => { await refreshMe(); username.value = user.value?.username || ''; try { recentGames.value = await api('/api/games/history?limit=10') } catch {} })
async function saveProfile() {
  error.value = ''; profileMessage.value = ''; busy.value = true
  try { const updated: any = await api('/api/auth/profile', { method: 'PATCH', body: { username: username.value } }); user.value = updated; profileMessage.value = 'Your username has been updated.' }
  catch (e: any) { error.value = e?.data?.detail || 'Could not update username.' }
  finally { busy.value = false }
}
async function changePassword() {
  error.value = ''; passwordMessage.value = ''
  if (next.value !== confirm.value) { error.value = 'Your new passwords do not match.'; return }
  busy.value = true
  try { await api('/api/auth/change-password', { method: 'POST', body: { current_password: current.value, new_password: next.value } }); current.value=''; next.value=''; confirm.value=''; passwordMessage.value='Password changed successfully.' }
  catch (e: any) { error.value = e?.data?.detail || 'Could not change password.' }
  finally { busy.value = false }
}
</script>
<template>
  <div class="site-shell"><AppHeader /><main class="page-wrap profile-page">
    <div class="eyebrow">PLAYER SETTINGS</div><h1>Your <span>profile.</span></h1><p class="muted">Make yourself at home. Your player ID stays yours.</p>
    <div class="profile-grid">
      <section class="profile-card identity-card"><div class="profile-avatar">{{ user?.username?.slice(0,1).toUpperCase() || '?' }}</div><h2>{{ user?.username }}</h2><p>{{ user?.email }}</p><div class="player-id-card wide"><span>YOUR UNIQUE PLAYER ID</span><b>{{ user?.player_id }}</b></div><div class="profile-stat-row"><span>Wins <b>{{ user?.wins ?? 0 }}</b></span><span>Games <b>{{ user?.games_played ?? 0 }}</b></span></div></section>
      <div class="profile-forms">
        <section class="settings-card"><div class="eyebrow">PUBLIC IDENTITY</div><h3>Change username</h3><form @submit.prevent="saveProfile" class="form-stack"><label>Username<input v-model="username" minlength="3" maxlength="24" required /></label><button class="btn btn-primary" :disabled="busy">Save username</button></form><p v-if="profileMessage" class="success-text">{{ profileMessage }}</p></section>
        <section class="settings-card"><div class="eyebrow">ACCOUNT SECURITY</div><h3>Change password</h3><form @submit.prevent="changePassword" class="form-stack"><label>Current password<input v-model="current" type="password" required /></label><label>New password<input v-model="next" type="password" minlength="8" required /></label><label>Confirm new password<input v-model="confirm" type="password" required /></label><button class="btn btn-outline" :disabled="busy">Update password</button></form><p v-if="passwordMessage" class="success-text">{{ passwordMessage }}</p></section>
        <p v-if="error" class="error-text">{{ error }}</p>
      </div>
    </div>
    <section class="settings-card" style="margin-top:24px"><div class="eyebrow">YOUR ADVENTURES</div><h3>Recent game history</h3><div v-if="recentGames.length" class="table-wrap"><table><thead><tr><th>DATE</th><th>CATEGORY</th><th>RESULT</th><th>MOVES</th><th>SCORE</th></tr></thead><tbody><tr v-for="item in recentGames" :key="item.id"><td>{{ item.started_at ? new Date(item.started_at).toLocaleDateString() : '—' }}</td><td>{{ item.category }}</td><td>{{ item.status }}</td><td>{{ item.used }}/20</td><td>{{ item.score || 0 }}</td></tr></tbody></table></div><p v-else class="muted">Your completed and active games will appear here.</p></section>
  </main></div>
</template>
