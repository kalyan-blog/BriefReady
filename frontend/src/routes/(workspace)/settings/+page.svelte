<script lang="ts">
  import { onMount } from 'svelte';
  import { goto } from '$app/navigation';
  import { account } from '#lib/stores/account.svelte.ts';
  import { profile, logout, password } from '#lib/api/auth.ts';
  import { usage } from '#lib/api/analysis.ts';
  import type { Usage } from '#lib/types/index.ts';
  import { message } from '#lib/api/client.ts';
  let name = $state(account.user!.name),
    show = $state(account.user!.show_evidence),
    current = $state(''),
    next = $state(''),
    busy = $state(false),
    error = $state(''),
    notice = $state(''),
    metrics = $state<Usage>();
  onMount(() => {
    usage()
      .then((v) => (metrics = v))
      .catch((e) => (error = message(e)));
  });
  async function submit(action: string) {
    busy = true;
    error = notice = '';
    try {
      if (action === 'profile') {
        account.user = await profile(name, show);
        notice = 'Preferences saved.';
      } else if (action === 'password') {
        await password(current, next);
        current = next = '';
        notice = 'Password changed. Other sessions were signed out.';
      } else {
        await logout();
        account.user = null;
        await goto('/login');
      }
    } catch (e) {
      error = message(e);
    } finally {
      busy = false;
    }
  }
</script>

<div class="head">
  <h1>Settings</h1>
  <button class="btn" disabled={busy} onclick={() => submit('logout')}>Sign out</button>
</div>
<div class="stack max-w-2xl">
  {#if error}<p class="error" role="alert">{error}</p>{/if}{#if notice}<p class="notice" role="status">
      {notice}
    </p>{/if}
  {#if account.user?.is_demo}
    <section class="card pad stack">
      <h2>Demo Account</h2>
      <p>{account.user.email}</p>
      <p>Profile and password changes are disabled for demo visitors.</p>
    </section>
  {:else}
    <form
      class="card pad stack"
      onsubmit={(e) => {
        e.preventDefault();
        submit('profile');
      }}
    >
      <h2>Profile and preferences</h2>
      <label>Full name<input required maxlength="100" bind:value={name} /></label><label
        >Email<input value={account.user?.email} disabled /></label
      >
      <label class="row"
        ><input type="checkbox" bind:checked={show} />Show evidence quotes by default</label
      >
      <button class="btn primary self-start" disabled={busy || !name.trim()}>Save preferences</button>
    </form>
    {#if metrics}<section class="card pad">
        <h2>Analysis usage</h2>
        <p>
          {metrics.attempts} of {metrics.limit} daily attempts · {metrics.failures} failed · Resets at midnight
          UTC
        </p>
      </section>{/if}
    <form
      class="card pad stack"
      onsubmit={(e) => {
        e.preventDefault();
        submit('password');
      }}
    >
      <h2>Change password</h2>
      <label
        >Current password<input
          type="password"
          autocomplete="current-password"
          required
          bind:value={current}
        /></label
      >
      <label
        >New password<input
          type="password"
          autocomplete="new-password"
          minlength="10"
          maxlength="128"
          required
          bind:value={next}
        /></label
      ><small>Use at least 10 characters. Other sessions will be signed out.</small>
      <button class="btn self-start" disabled={busy}>Change password</button>
    </form>
  {/if}
</div>
