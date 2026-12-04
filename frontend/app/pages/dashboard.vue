<script setup lang="ts">
definePageMeta({ middleware: 'auth' })
const { user, refreshMe } = useAuth(); const api = useApi()
const active = ref<any>(null); const loading = ref(true); const error = ref('')
onMounted(async () => {
  try { await refreshMe(); active.value = await api('/api/games/active') }
  catch (e: any) { error.value = e?.data?.detail || 'Could not load your dashboard.' }
  finally { loading.value = false }
})
async function startGame() {
  loading.value = true
  try { const game: any = await api('/api/games', { method: 'POST' }); await navigateTo(`/game?id=${game.id}`) }
  catch (e: any) { error.value = e?.data?.detail || 'Could not start a game.'; loading.value = false }
}
function resumeGame() { if (active.value?.id) navigateTo(`/game?id=${active.value.id}`) }
</script>
<template>
  <div class="site-shell"><AppHeader />
    <main class="page-wrap">
      <section class="welcome-row">
        <div><div class="eyebrow"><span class="pulse-dot"></span> YOUR MYSTERY HQ</div><h1>Ready for a <span>little mystery?</span></h1><p class="muted">Every question gets you closer. Every win moves you up.</p></div>
        <div class="player-id-card"><span>YOUR PLAYER ID</span><b>{{ user?.player_id || '—' }}</b><small>Unique to you · Keep it close</small></div>
      </section>
      <section class="stats-grid">
        <div class="stat-card"><span class="stat-icon">♛</span><small>WINS</small><strong>{{ user?.wins ?? 0 }}</strong><em>Games conquered</em></div>
        <div class="stat-card"><span class="stat-icon">◈</span><small>GAMES PLAYED</small><strong>{{ user?.games_played ?? 0 }}</strong><em>Your total attempts</em></div>
        <div class="stat-card"><span class="stat-icon">✦</span><small>TOTAL SCORE</small><strong>{{ (user?.total_score ?? 0).toLocaleString() }}</strong><em>Points earned</em></div>
        <div class="stat-card"><span class="stat-icon">⚡</span><small>PERSONAL BEST</small><strong>{{ (user?.best_score ?? 0).toLocaleString() }}</strong><em>Your highest score</em></div>
      </section>
      <section class="dashboard-grid">
        <div class="hero-game-card">
          <div class="hero-game-content"><div class="eyebrow">THE MAIN EVENT</div><h2>One secret.<br><span>Twenty chances.</span></h2><p>Ask smart yes-or-no questions, use your hint wisely, and make the winning guess before your moves run out.</p>
            <button class="btn btn-primary" @click="active ? resumeGame() : startGame()" :disabled="loading">{{ loading ? 'Loading…' : active ? 'Resume your game' : 'Start a new game' }} <span>→</span></button>
            <div v-if="active" class="resume-note">You have an unfinished game · {{ active.used }}/20 moves used</div>
          </div><div class="hero-question-mark">?</div><div class="hero-orbit orbit-a"></div><div class="hero-orbit orbit-b"></div>
        </div>
        <aside class="side-stack">
          <div class="side-card"><div class="side-card-top"><span class="eyebrow">HOW TO PLAY</span><span class="mini-icon">✧</span></div><div class="how-row"><b>01</b><span>Discover the secret category.</span></div><div class="how-row"><b>02</b><span>Ask questions or make a guess.</span></div><div class="how-row"><b>03</b><span>Use one hint after move ten.</span></div><div class="how-row"><b>04</b><span>Find the answer before move 20.</span></div></div>
          <NuxtLink to="/leaderboard" class="leader-cta"><span class="trophy">♛</span><span><b>See who's on top</b><small>Check the leaderboard</small></span><span class="cta-arrow">→</span></NuxtLink>
        </aside>
      </section>
      <p v-if="error" class="error-text">{{ error }}</p>
    </main>
  </div>
</template>
