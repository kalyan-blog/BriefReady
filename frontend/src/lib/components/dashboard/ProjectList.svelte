<script lang="ts">
  import { onMount } from 'svelte';
  import Plus from '@lucide/svelte/icons/plus';
  import FolderOpen from '@lucide/svelte/icons/folder-open';
  import Files from '@lucide/svelte/icons/files';
  import CircleCheck from '@lucide/svelte/icons/circle-check';
  import Gauge from '@lucide/svelte/icons/gauge';
  import ChevronRight from '@lucide/svelte/icons/chevron-right';
  import Trash2 from '@lucide/svelte/icons/trash-2';
  import Search from '@lucide/svelte/icons/search';
  import History from '@lucide/svelte/icons/history';
  import { account } from '#lib/stores/account.svelte.ts';
  import { message } from '#lib/api/client.ts';
  import { projects, remove } from '#lib/api/projects.ts';
  import { followProjects } from '#lib/api/feed.ts';
  import type { Summary } from '#lib/types/index.ts';
  import { date, time } from '#lib/utils/index.ts';
  import Confirm from '../common/Confirm.svelte';
  let { dashboard = false }: { dashboard?: boolean } = $props();
  let live = $state('');
  let data = $state<Summary[]>([]),
    error = $state(''),
    loading = $state(true),
    query = $state(''),
    since = $state(''),
    order = $state('latest');
  const filtered = $derived(
    data
      .filter(
        (p) =>
          p.title.toLowerCase().includes(query.trim().toLowerCase()) &&
          (!since || new Date(p.updated_at) >= new Date(since + 'T00:00:00'))
      )
      .sort((a, b) =>
        order === 'name'
          ? a.title.localeCompare(b.title)
          : (order === 'latest' ? 1 : -1) * (Date.parse(b.updated_at) - Date.parse(a.updated_at))
      )
  );
  const stats = $derived([
    { label: 'Total projects', value: data.length, icon: Files },
    { label: 'Completed analyses', value: data.reduce((n, p) => n + p.runs, 0), icon: CircleCheck },
    {
      label: 'Average readiness',
      value: data.length
        ? Number((data.reduce((n, p) => n + p.readiness_score, 0) / data.length).toFixed(1)) + '%'
        : '—',
      icon: Gauge
    }
  ]);
  let generation = 0;
  async function load(background: boolean | Event = false) {
    const current = ++generation;
    if (background !== true) loading = true;
    error = '';
    try {
      const latest = await projects();
      if (current === generation) data = latest;
    } catch (e) {
      if (current === generation) error = message(e);
    } finally {
      if (current === generation) loading = false;
    }
  }
  async function del(id: string) {
    try {
      await remove(id);
      data = data.filter((p) => p.id !== id);
    } catch (e) {
      error = message(e);
    }
  }
  onMount(() => {
    void load();
    return followProjects(
      () => void load(true),
      (value) => (live = value)
    );
  });
</script>

<div class="head">
  <div class="min-w-0">
    <h1 class="wrap">{dashboard ? 'Welcome, ' + account.user?.name.split(' ')[0] : 'Projects'}</h1>
    <p>{dashboard ? 'Here’s where your projects stand.' : 'Search and manage your saved analyses.'}</p>
    {#if live}<small role="status">{live}</small>{/if}
  </div>
  <a class="btn primary" href="/analyze"><Plus size={18} />New analysis</a>
</div>
<div class="stack">
  {#if error}<div class="error between" role="alert">
      {error}<button class="btn" onclick={load}>Retry</button>
    </div>{/if}
  {#if loading}<div role="status" class="skeleton"><span class="sr-only">Loading projects</span></div>
    <div class="skeleton"></div>
  {:else if !error || data.length}
    {#if dashboard}
      <div class="stats card">
        {#each stats as s}<div>
            <div class="row small"><s.icon size={18} />{s.label}</div>
            <strong>{s.value}</strong>
          </div>{/each}
      </div>
    {:else if data.length}
      <div class="row filters">
        <label class="search"
          ><Search size={18} /><input
            type="search"
            aria-label="Search projects"
            placeholder="Search projects"
            bind:value={query}
          /></label
        >
        <label>Updated since <input type="date" bind:value={since} /></label>
        <select aria-label="Sort projects" bind:value={order}
          ><option value="latest">Recent activity</option><option value="oldest">Oldest activity</option
          ><option value="name">Project name</option></select
        >
      </div>
    {/if}
    {#if !data.length}
      <section class="card empty">
        <FolderOpen size={38} />
        <h2>Your first brief starts here</h2>
        <p>
          {account.user?.is_demo
            ? 'Choose a sample request and save a project to start reviewing.'
            : 'Paste a client request, review the evidence and save your first project.'}
        </p>
        <a class="btn primary" href="/analyze">Analyze a request <ChevronRight size={16} /></a>
      </section>
    {:else}
      <div class={{ columns: dashboard }}>
        <section class="card">
          <div class="between pad">
            <h2>{dashboard ? 'Recent projects' : filtered.length + ' projects'}</h2>
            {#if dashboard}<a href="/projects" class="link">View all <ChevronRight size={15} /></a>{/if}
          </div>
          {#each filtered.slice(0, dashboard ? 5 : undefined) as p (p.id)}
            <div class="entry">
              <a href={'/projects/' + p.id}
                ><span class="file"><Files size={20} /></span>
                <div class="min-w-0 flex-1">
                  <strong class="block truncate">{p.title}</strong><small
                    >Updated {date(p.updated_at)}</small
                  >
                </div>
                <span class="score">{p.readiness_score}% <span>ready</span></span><ChevronRight
                  size={17}
                /></a
              >
              {#if !dashboard}<Confirm
                  compact
                  danger
                  label="Delete project"
                  title="Delete this project?"
                  detail={'All versions of “' +
                    p.title +
                    '” and the saved brief will be permanently deleted.'}
                  action={() => del(p.id)}><Trash2 size={17} /></Confirm
                >{/if}
            </div>
          {:else}<p class="empty">No projects match these filters.</p>{/each}
        </section>
        {#if dashboard}<section class="card pad stack">
            <h2>Activity</h2>
            {#each data.slice(0, 4) as p}<div class="flex gap-3">
                <History size={17} class="mt-1 shrink-0 text-teal" />
                <div class="min-w-0">
                  <a href={'/projects/' + p.id} class="block truncate font-medium">{p.title}</a><small
                    >{p.runs}
                    {p.runs === 1 ? 'analysis' : 'analyses'} · Updated<br />{time(p.updated_at)}</small
                  >
                </div>
              </div>{/each}
          </section>{/if}
      </div>
    {/if}{/if}
</div>

<style>
  .stats,
  .columns {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
  }
  .stats > div {
    padding: 24px;
  }
  .stats > div + div {
    border-left: 1px solid var(--line);
  }
  .stats strong {
    display: block;
    font-size: 32px;
    margin-top: 13px;
  }
  .stats :global(svg) {
    color: var(--teal);
  }
  .columns {
    grid-template-columns: minmax(0, 1.9fr) minmax(265px, 1fr);
    gap: 20px;
    align-items: start;
  }
  .entry,
  .entry a {
    display: flex;
    align-items: center;
    gap: 14px;
    min-width: 0;
  }
  .entry {
    padding: 0 18px;
    border-top: 1px solid var(--line);
  }
  .entry a {
    flex: 1;
    padding: 19px 0;
  }
  .entry:hover {
    background: #f9fcfd;
  }
  .file {
    padding: 10px;
    background: #eef5f6;
    color: #167679;
    border-radius: 9px;
  }
  .score {
    font-size: 13px;
    color: #076c71;
    font-weight: 600;
  }
  .filters label {
    display: flex;
    align-items: center;
    gap: 10px;
    white-space: nowrap;
  }
  .filters input {
    margin: 0;
  }
  .search {
    flex: 1;
    min-width: 185px;
    position: relative;
  }
  .search input {
    padding-left: 40px;
  }
  .search :global(svg) {
    position: absolute;
    left: 14px;
    color: var(--gray);
  }
  @media (max-width: 1120px) {
    .columns {
      grid-template-columns: 1fr;
    }
  }
  @media (max-width: 660px) {
    .stats {
      grid-template-columns: 1fr;
    }
    .stats > div {
      padding: 14px 20px;
      display: flex;
      align-items: center;
      justify-content: space-between;
    }
    .stats > div + div {
      border-left: 0;
      border-top: 1px solid var(--line);
    }
    .stats strong {
      font-size: 24px;
      margin: 0;
    }
    .score span,
    .file {
      display: none;
    }
    .entry,
    .entry a {
      gap: 6px;
    }
    .entry {
      padding: 0 10px;
    }
    .entry small {
      font-size: 11px;
    }
    .filters > * {
      width: 100%;
    }
  }
</style>
