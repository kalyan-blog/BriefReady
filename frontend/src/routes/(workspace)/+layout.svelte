<script lang="ts">
  import { onMount } from 'svelte';
  import { page } from '$app/state';
  import { goto } from '$app/navigation';
  import LayoutDashboard from '@lucide/svelte/icons/layout-dashboard';
  import FolderClosed from '@lucide/svelte/icons/folder-closed';
  import Settings from '@lucide/svelte/icons/settings';
  import LogOut from '@lucide/svelte/icons/log-out';
  import Plus from '@lucide/svelte/icons/plus';
  import Menu from '@lucide/svelte/icons/menu';
  import X from '@lucide/svelte/icons/x';
  import ScanText from '@lucide/svelte/icons/scan-text';
  import Brand from '#lib/components/common/Brand.svelte';
  import { me, logout } from '#lib/api/auth.ts';
  import { ApiError, message } from '#lib/api/client.ts';
  import { account } from '#lib/stores/account.svelte.ts';
  let { children } = $props();
  let open = $state(false),
    error = $state(''),
    ready = $state(false);
  const links = [
    { href: '/dashboard', icon: LayoutDashboard, name: 'Dashboard' },
    { href: '/analyze', icon: ScanText, name: 'Analyze' },
    { href: '/projects', icon: FolderClosed, name: 'Projects' },
    { href: '/settings', icon: Settings, name: 'Settings' }
  ];
  function expired() {
    account.user = null;
    void goto('/login', { replaceState: true });
  }
  async function init() {
    error = '';
    try {
      account.user = await me();
      ready = true;
    } catch (e) {
      if (e instanceof ApiError && e.status === 401) expired();
      else error = message(e);
    }
  }
  async function signout() {
    try {
      await logout();
      expired();
    } catch (e) {
      error = message(e);
    }
  }
  onMount(() => {
    void init();
    window.addEventListener('session-ended', expired);
    return () => window.removeEventListener('session-ended', expired);
  });
</script>

{#if ready && account.user}
  <div class="shell">
    <aside>
      <div class="between">
        <Brand /><button
          aria-label="Navigation"
          aria-expanded={open}
          class="icon toggle"
          onclick={() => (open = !open)}
          >{#if open}<X />{:else}<Menu />{/if}</button
        >
      </div>
      <div class={['menu', { open }]}>
        <a class="btn primary" href="/analyze" onclick={() => (open = false)}
          ><Plus size={18} />New analysis</a
        >
        <nav>
          {#each links as link}
            <a
              class={{ active: page.url.pathname.startsWith(link.href) }}
              href={link.href}
              onclick={() => (open = false)}><link.icon size={19} />{link.name}</a
            >
          {/each}
        </nav>
        <div class="account">
          <a class="row" href="/settings" onclick={() => (open = false)}
            ><span>{account.user.name[0]?.toUpperCase()}</span>
            <div class="min-w-0 flex-1">
              <strong class="block truncate">{account.user.name}</strong><small class="block truncate"
                >{account.user.email}</small
              >
            </div></a
          ><button class="icon" onclick={signout} aria-label="Sign out"><LogOut size={18} /></button>
        </div>
      </div>
    </aside>
    <main>
      {#if account.user.is_demo}
        <div class="notice mb-5" role="status">
          <strong>Signed in to the demo.</strong> Sample projects only. No live AI. Your edits expire on sign-out
          or after two hours.
        </div>
      {/if}
      {#if error}<div role="alert" class="error mb-4">{error}</div>{/if}{@render children()}
    </main>
  </div>
{:else}
  <main class="stack" aria-busy={!error}>
    <Brand />{#if error}<p role="alert" class="error">{error}</p>
      <button class="btn" onclick={init}>Retry</button>{:else}<div class="skeleton" role="status">
        <span class="sr-only">Loading account</span>
      </div>{/if}
  </main>
{/if}

<style>
  .shell {
    display: grid;
    grid-template-columns: 235px 1fr;
    min-height: 100dvh;
  }
  aside {
    background: white;
    border-right: 1px solid var(--line);
    height: 100dvh;
    position: sticky;
    top: 0;
    display: flex;
    flex-direction: column;
    gap: 33px;
    padding: 28px 18px 18px;
    z-index: 10;
    min-width: 0;
  }
  aside .between {
    padding-inline: 7px;
  }
  .menu {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 24px;
    min-width: 0;
    overflow: auto;
  }
  nav {
    display: grid;
    gap: 5px;
  }
  nav a {
    padding: 12px 14px;
    border-radius: 9px;
    color: #546177;
    display: flex;
    align-items: center;
    gap: 12px;
    font-size: 14px;
    font-weight: 550;
  }
  nav a:hover {
    background: #f6f9fb;
  }
  nav a.active {
    background: #e6f6f4;
    color: #07696d;
    font-weight: 650;
  }
  .account {
    border-top: 1px solid var(--line);
    padding-top: 20px;
    margin-top: auto;
    display: flex;
    align-items: center;
    gap: 4px;
  }
  .account a {
    flex: 1;
    min-width: 0;
    font-size: 14px;
    gap: 8px;
  }
  .account span {
    border-radius: 100%;
    display: grid;
    place-items: center;
    width: 35px;
    height: 35px;
    background: #e4f5f3;
    color: #096c70;
    font-weight: 650;
  }
  .account small {
    font-size: 11px;
  }
  .toggle {
    display: none;
  }
  main {
    width: 100%;
    max-width: 1390px;
    margin: 0 auto;
    min-width: 0;
    padding: clamp(30px, 4vw, 60px) clamp(22px, 4vw, 66px);
  }
  @media (max-width: 960px) {
    .shell {
      display: block;
    }
    aside {
      height: auto;
      border-bottom: 1px solid var(--line);
      padding: 14px;
      gap: 0;
    }
    aside .between {
      padding-inline: 3px;
    }
    .toggle {
      display: flex;
    }
    .menu {
      display: none;
    }
    .menu.open {
      display: flex;
      padding: 18px;
      background: white;
      position: absolute;
      top: 100%;
      left: 0;
      right: 0;
      max-height: calc(100dvh - 70px);
      box-shadow: 0 18px 24px #142b4520;
    }
    main {
      padding: 26px 16px;
    }
  }
</style>
