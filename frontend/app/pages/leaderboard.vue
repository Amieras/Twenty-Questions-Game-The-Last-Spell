<script setup lang="ts">
definePageMeta({ middleware: 'auth' })
const api = useApi(); const rows = ref<any[]>([]); const loading = ref(true); const error = ref('')
onMounted(async () => {
  try { rows.value = await api('/api/leaderboard?limit=50') }
  catch (e: any) { error.value = e?.data?.detail || 'Could not load leaderboard.' }
  finally { loading.value = false }
})
</script>
<template>
  <div class="site-shell"><AppHeader /><main class="page-wrap leaderboard-page">
    <div class="page-title-row"><div><div class="eyebrow">THE HALL OF FAME</div><h1>Top <span>thinkers.</span></h1><p class="muted">The sharpest minds in Mystery Club. Your name could be next.</p></div><div class="leader-emblem">♛</div></div>
    <div class="leaderboard-panel">
      <div class="leaderboard-head"><div><span class="eyebrow">GLOBAL RANKING</span><h2>Leaderboard</h2></div><span class="updated-pill">ALL-TIME · TOP 50</span></div>
      <div v-if="loading" class="loading-inline">Loading the rankings…</div>
      <div v-else-if="!rows.length" class="empty-leaderboard"><span>✧</span><b>No champions yet.</b><p>Play your first game and make history.</p><NuxtLink to="/game" class="btn btn-primary">Play now →</NuxtLink></div>
      <div v-else class="table-wrap"><table><thead><tr><th>RANK</th><th>PLAYER</th><th>WINS</th><th>GAMES</th><th>BEST SCORE</th><th>TOTAL SCORE</th></tr></thead><tbody>
        <tr v-for="row in rows" :key="row.player_id"><td><span class="rank-badge" :class="{'top-rank':row.rank<=3}">{{ row.rank<=3 ? ['♛','✦','✧'][row.rank-1] : '#'+row.rank }}</span></td><td><div class="player-cell"><span class="avatar">{{ row.username.slice(0,1).toUpperCase() }}</span><span><b>{{ row.username }}</b><small>{{ row.player_id }}</small></span></div></td><td>{{ row.wins }}</td><td>{{ row.games_played }}</td><td>{{ row.best_score.toLocaleString() }}</td><td class="score-cell">{{ row.total_score.toLocaleString() }}</td></tr>
      </tbody></table></div>
    </div>
  </main></div>
</template>
