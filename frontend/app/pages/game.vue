<script setup lang="ts">
definePageMeta({ middleware: 'auth' })
const route = useRoute(); const api = useApi()
const game = ref<any>(null); const input = ref(''); const mode = ref<'ask'|'guess'>('ask')
const busy = ref(false); const error = ref(''); const loading = ref(true); const curseFlash = ref(false)
const remaining = computed(() => Math.max(0, (game.value?.max || 20) - (game.value?.used || 0)))
const progress = computed(() => Math.min(100, ((game.value?.used || 0) / 20) * 100))
async function loadGame() {
  loading.value = true
  try {
    if (route.query.id) game.value = await api(`/api/games/${route.query.id}`)
    else {
      const active: any = await api('/api/games/active')
      game.value = active || await api('/api/games', { method: 'POST' })
    }
  } catch (e: any) { error.value = e?.data?.detail || 'Unable to load this game.' }
  finally { loading.value = false }
}
onMounted(loadGame)
async function sendMove(action: 'ask'|'guess') {
  if (!input.value.trim() || busy.value || game.value?.status !== 'playing') return
  busy.value = true; error.value = ''
  try {
    const previousDistance = game.value.curse_distance || 0
    game.value = await api(`/api/games/${game.value.id}/${action}`, { method: 'POST', body: { text: input.value.trim() } })
    if ((game.value.curse_distance || 0) > previousDistance) { curseFlash.value = true; setTimeout(() => { curseFlash.value = false }, 1100) }
    input.value = ''
  } catch (e: any) { error.value = e?.data?.detail || 'Your move could not be sent.' }
  finally { busy.value = false }
}
async function hint() {
  if (busy.value) return
  busy.value = true; error.value = ''
  try { game.value = await api(`/api/games/${game.value.id}/hint`, { method: 'POST' }) }
  catch (e: any) { error.value = e?.data?.detail || 'Hint unavailable.' }
  finally { busy.value = false }
}
async function newGame() {
  busy.value = true
  try { game.value = await api('/api/games', { method: 'POST' }); input.value = ''; error.value = '' }
  catch (e: any) { error.value = e?.data?.detail || 'Could not start a new game.' }
  finally { busy.value = false }
}
</script>
<template>
  <div class="site-shell"><AppHeader />
    <main class="game-wrap" v-if="!loading && game">
      <div class="game-heading"><NuxtLink to="/dashboard" class="back-link">← Dashboard</NuxtLink><div class="eyebrow">MYSTERY IN PROGRESS</div><h1>What’s the <span>secret?</span></h1><p class="muted">Think laterally. Ask clever questions. Trust your instincts.</p></div>
      <div class="game-layout">
        <section class="game-main">
          <div class="game-status-card">
            <div class="status-top"><div><small>SECRET CATEGORY</small><b class="category-pill">{{ game.category }}</b></div><div class="moves-left"><strong>{{ remaining }}</strong><span>moves left</span></div></div>
            <div class="progress-track"><div class="progress-fill" :style="{width: progress + '%'}"></div></div>
            <div class="progress-label"><span>{{ game.used }} used</span><span>20 total moves</span></div>
            <div class="curse-meter" :class="{'curse-surge':curseFlash}"><div><small>VOLDEMORT'S APPROACH</small><b>{{ (game.curse_distance || 0).toLocaleString() }} m</b></div><div class="curse-track"><span :style="{width: Math.min(100, (game.curse_distance || 0) / 2000 * 100) + '%'}"></span></div><small>+100 m for every incorrect guess</small></div>
            <div class="move-dots"><span v-for="n in 20" :key="n" :class="{used:n <= game.used}"></span></div>
          </div>
          <div class="question-card" v-if="game.status === 'playing'">
            <div class="question-card-head"><div><div class="eyebrow">YOUR NEXT MOVE</div><h2>Ask the host.</h2></div><div class="host-avatar">✦</div></div>
            <div class="mode-switch"><button :class="{active:mode==='ask'}" @click="mode='ask'">Ask a question</button><button :class="{active:mode==='guess'}" @click="mode='guess'">Make a guess</button></div>
            <form @submit.prevent="sendMove(mode)" class="move-form">
              <input v-model="input" maxlength="200" minlength="2" :placeholder="mode==='ask' ? 'Does it live on land?' : 'I think it is…'" :disabled="busy" />
              <button class="btn btn-primary send-btn" :disabled="busy || input.trim().length < 2">{{ busy ? '…' : 'Send' }} <span>→</span></button>
            </form>
            <div class="input-foot"><span>2–200 characters</span><span>{{ input.length }}/200</span></div>
            <div class="hint-row"><div><b>Need a nudge?</b><small>{{ game.hint_ready ? 'Your one-time hint is ready.' : `Hint unlocks after 10 moves · ${Math.max(0,10-game.used)} to go` }}</small></div><button class="btn btn-hint" :disabled="!game.hint_ready || busy" @click="hint">✧ Use hint <span>−1 move</span></button></div>
            <p v-if="error" class="error-text">{{ error }}</p>
          </div>
          <div v-else class="result-card" :class="game.status">
            <div class="confetti">✦　✧　✦</div><div class="result-symbol">{{ game.status==='won' ? '🏆' : '🌙' }}</div>
            <div class="eyebrow">{{ game.status==='won' ? 'MYSTERY SOLVED' : 'THE MYSTERY IS REVEALED' }}</div>
            <h2>{{ game.status==='won' ? 'You got it!' : 'Good game.' }}</h2>
            <p>The secret was <strong>{{ game.answer }}</strong>. Voldemort advanced {{ (game.curse_distance || 0).toLocaleString() }} metres.</p>
            <div class="result-score" v-if="game.status==='won'"><small>YOUR SCORE</small><b>+{{ game.score.toLocaleString() }}</b></div>
            <button class="btn btn-primary" @click="newGame" :disabled="busy">Play another round →</button>
            <NuxtLink to="/leaderboard" class="text-link">View leaderboard</NuxtLink>
          </div>
        </section>
        <aside class="history-card">
          <div class="history-head"><div><div class="eyebrow">THE CONVERSATION</div><h3>Game log</h3></div><span class="live-tag"><i></i> LIVE</span></div>
          <div v-if="!game.history.length" class="empty-history"><div class="empty-orb">?</div><b>The mystery begins here.</b><p>Your questions and the host’s answers will appear in this log.</p></div>
          <div v-else class="history-list">
            <div v-for="(item, index) in game.history" :key="index" class="history-item" :class="item.who">
              <span class="history-avatar">{{ item.who==='you' ? 'Y' : '✦' }}</span><div><small>{{ item.who==='you' ? 'YOU' : 'AI HOST' }}</small><p>{{ item.text }}</p></div>
            </div>
          </div>
          <div class="history-footer"><span>{{ game.history.length }} messages</span><span>Game #{{ game.id.slice(0,8) }}</span></div>
        </aside>
      </div>
    </main>
    <main v-else class="loading-state"><div class="loader"></div><p>{{ error || 'Setting up your mystery…' }}</p><NuxtLink v-if="error" to="/dashboard">Return to dashboard</NuxtLink></main>
  </div>
</template>

<style scoped>
.curse-meter{margin-top:18px;padding:14px 15px;border:1px solid #5ba9df44;border-radius:13px;background:linear-gradient(100deg,#0b2138,#102c48)}.curse-meter>div:first-child{display:flex;align-items:center;justify-content:space-between}.curse-meter small{display:block;color:#9dc7e8;font:9px 'DM Mono';letter-spacing:1px}.curse-meter b{font:600 17px 'Space Grotesk';color:#bfe7ff}.curse-track{height:6px;border-radius:9px;background:#24415e;margin:10px 0 7px;overflow:hidden}.curse-track span{display:block;height:100%;background:linear-gradient(90deg,#4e9ed8,#b9e9ff);box-shadow:0 0 14px #7acaff;transition:width .8s cubic-bezier(.2,.8,.2,1)}.curse-surge{animation:curseHit 1.05s ease-out}.result-card.won{position:relative;isolation:isolate;overflow:hidden;animation:victoryPulse 1.8s ease-in-out infinite}.result-card.won:before,.result-card.won:after{content:"";position:absolute;inset:-40%;z-index:-1;pointer-events:none;background:linear-gradient(112deg,transparent 42%,#b8eaffaa 48%,#fff 50%,#68baffaa 52%,transparent 58%);transform:translateX(-120%) skewX(-18deg);animation:lightningStrike 2.2s ease-in-out infinite}.result-card.won:after{animation-delay:1.1s;opacity:.55}.result-card.lost{animation:darkPulse 2.5s ease-in-out infinite}@keyframes curseHit{0%{transform:translateX(0);box-shadow:0 0 0 #8ad8ff00}18%{transform:translateX(-5px);box-shadow:0 0 55px #76caffaa}36%{transform:translateX(5px)}55%{transform:translateX(-2px)}100%{transform:translateX(0);box-shadow:0 0 0 #8ad8ff00}}@keyframes lightningStrike{0%,38%{transform:translateX(-120%) skewX(-18deg);opacity:0}48%{opacity:1}70%,100%{transform:translateX(120%) skewX(-18deg);opacity:0}}@keyframes victoryPulse{0%,100%{box-shadow:0 0 25px #63c5ff22}50%{box-shadow:0 0 70px #63c5ff77}}@keyframes darkPulse{0%,100%{filter:brightness(.85)}50%{filter:brightness(1.12)}}
</style>
