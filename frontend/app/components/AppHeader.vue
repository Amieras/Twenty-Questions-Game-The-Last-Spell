<script setup lang="ts">
const { user, logout } = useAuth()
</script>
<template>
  <header class="topbar">
    <BrandMark />
    <nav class="main-nav">
      <NuxtLink to="/dashboard">Play</NuxtLink>
      <NuxtLink to="/leaderboard">Leaderboard</NuxtLink>
      <NuxtLink to="/profile">Profile</NuxtLink><NuxtLink to="/ai-settings">AI Key</NuxtLink>
    </nav>
    <div class="top-user" v-if="user">
      <span class="avatar">{{ user.username.slice(0,1).toUpperCase() }}</span>
      <span class="top-username">{{ user.username }}</span>
      <button class="icon-button" aria-label="Log out" title="Log out" @click="logout">↗</button>
    </div>
  </header>
</template>
