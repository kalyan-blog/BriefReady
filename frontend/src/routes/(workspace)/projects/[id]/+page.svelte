<script lang="ts">
  import { onMount } from 'svelte';
  import { beforeNavigate } from '$app/navigation';
  import { page } from '$app/state';
  import ArrowLeft from '@lucide/svelte/icons/arrow-left';
  import History from '@lucide/svelte/icons/history';
  import Pencil from '@lucide/svelte/icons/pencil';
  import RefreshCw from '@lucide/svelte/icons/refresh-cw';
  import Save from '@lucide/svelte/icons/save';
  import Search from '@lucide/svelte/icons/search';
  import { account } from '#lib/stores/account.svelte.ts';
  import { message } from '#lib/api/client.ts';
  import * as api from '#lib/api/projects.ts';
  import { statuses, type Project, type Requirement, type Run, type Content } from '#lib/types/index.ts';
  import { time } from '#lib/utils/index.ts';
  import Item from '#lib/components/requirements/Item.svelte';
  import Source from '#lib/components/analysis/Source.svelte';
  import Overview from '#lib/components/analysis/Overview.svelte';
  import Preview from '#lib/components/analysis/Preview.svelte';
  import Editor from '#lib/components/brief/Editor.svelte';
  import Copy from '#lib/components/common/Copy.svelte';
  import Confirm from '#lib/components/common/Confirm.svelte';
  let p = $state<Project>(),
    content = $state<Content>(),
    draft = $state<Requirement | null>(null),
    selected = $state<Requirement | null>(null),
    version = $state<Run>();
  let busy = $state(false),
    error = $state(''),
    notice = $state(''),
    tab = $state('Requirements'),
    query = $state(''),
    category = $state(''),
    status = $state(''),
    title = $state(''),
    editing = $state(false),
    show = $state(account.user?.show_evidence ?? true);
  let versionNumber = $state(0);
  const dirty = $derived(
    !!draft || editing || JSON.stringify(content) !== JSON.stringify(p?.brief.brief_content)
  );
  const list = $derived(
    (p?.requirements ?? []).filter(
      (r) =>
        (!status || r.effective_status === status) &&
        (!category || category === r.category) &&
        (r.requirement_text + ' ' + (r.source_quote ?? '')).toLowerCase().includes(query.toLowerCase())
    )
  );
  const deliverables = $derived(
    (p?.requirements ?? []).filter((r) => r.kind === 'deliverable' && r.effective_status === 'CONFIRMED')
  );
  const tabs = ['Requirements', 'Questions', 'Checklist', 'Project brief', 'History'];
  beforeNavigate(({ cancel, willUnload }) => {
    if (account.user && dirty && (willUnload || !confirm('Discard unsaved changes?'))) cancel();
  });
  async function action(fn: () => Promise<Project>, success = 'Changes saved.') {
    if (busy) return;
    busy = true;
    notice = error = '';
    try {
      const updated = await fn();
      p = updated;
      title = updated.title;
      editing = false;
      draft = selected = null;
      content = { ...updated.brief.brief_content };
      notice = success;
    } catch (e) {
      error = message(e);
    } finally {
      busy = false;
    }
  }
  onMount(() => {
    void action(
      () => api.project(page.params.id!),
      page.url.searchParams.has('saved') ? 'Project saved.' : ''
    );
  });
  async function history(n: number) {
    busy = true;
    error = '';
    version = undefined;
    versionNumber = n;
    try {
      version = await api.run(p!.id, n);
    } catch (e) {
      error = message(e);
    } finally {
      busy = false;
    }
  }
  function switchTab(t: string) {
    tab = t;
    notice = error = '';
    if (t === 'History') void history(p!.history[0].run_number);
  }
</script>

<a class="link mb-5" href="/projects"><ArrowLeft size={16} />All projects</a>
{#if error}<p role="alert" class="error sticky top-2 z-10 mb-3">{error}</p>{/if}
{#if p && content}
  <div class="stack">
    <div class="between">
      {#if editing}
        <form
          class="row"
          onsubmit={(e) => {
            e.preventDefault();
            action(() => api.rename(p!, title));
          }}
        >
          <input aria-label="Project title" maxlength="150" bind:value={title} /><button
            class="btn primary"
            disabled={!title.trim() || busy}><Save size={16} />Save title</button
          ><button
            type="button"
            class="btn"
            disabled={busy}
            onclick={() => {
              editing = false;
              title = p!.title;
            }}>Cancel</button
          >
        </form>
      {:else}
        <div class="min-w-0">
          <div class="row">
            <h1 class="wrap">{p.title}</h1>
            <button
              class="icon"
              disabled={busy || dirty}
              aria-label="Edit project title"
              onclick={() => (editing = true)}><Pencil size={17} /></button
            >
          </div>
          <small>Version {p.history[0].run_number} · Updated {time(p.updated_at)}</small>
        </div>
      {/if}
      <Confirm
        label="Reanalyze"
        title="Analyze this request again?"
        disabled={dirty || busy}
        action={() =>
          action(() => api.reanalyze(p!), 'New analysis saved. Your previous version is in History.')}
        detail={account.user?.is_demo
          ? 'Rebuild this curated sample without calling AI. Saved edits, checked items and earlier versions are kept.'
          : 'The original text will be sent to Google Gemini again. This uses one analysis. Your saved edits, checked items and earlier versions are kept.'}
        ><RefreshCw size={16} />Reanalyze</Confirm
      >
    </div>
    {#if busy}<div class="notice" role="status">Waiting for the server…</div>{:else if notice}<div
        class="notice"
        role="status"
      >
        {notice}
      </div>{/if}
    <div class="stack gap-2!">
      <p class="wrap"><strong>Objective</strong> · {p.brief.brief_content.objective}</p>
      <div class="row">
        {#each statuses as state}
          <small
            >{p.requirements.filter((r) => r.effective_status === state).length}
            {state.toLowerCase()}</small
          >
        {/each}
      </div>
    </div>
    <Overview score={p.brief.readiness_score} critical={p.critical} />
    <div class="row tabs">
      {#each tabs as t}<button
          class={{ current: t === tab }}
          aria-pressed={t === tab}
          disabled={busy || dirty}
          onclick={() => switchTab(t)}>{t}</button
        >{/each}
      {#if dirty}<small>Save or cancel your changes to switch views.</small>{/if}
    </div>
    {#if tab === 'Requirements'}
      <div class="split review">
        <Source source={p.original_request} {selected} />
        <section class="card pad">
          <div class="row tools">
            <label class="search"
              ><Search size={16} /><input
                type="search"
                placeholder="Search requirements"
                aria-label="Search requirements"
                bind:value={query}
                disabled={!!draft}
              /></label
            >
            <select aria-label="Filter status" bind:value={status} disabled={!!draft}
              ><option value="">All statuses</option>{#each statuses as s}<option value={s}
                  >{s.toLowerCase()}</option
                >{/each}</select
            >
            <select aria-label="Filter category" bind:value={category} disabled={!!draft}
              ><option value="">All categories</option
              >{#each Array.from(new Set(p.requirements.map((r) => r.category))) as cat}<option
                  >{cat}</option
                >{/each}</select
            >
            <label class="row"><input type="checkbox" bind:checked={show} />Show quotes</label>
          </div>
          {#each statuses.map( (s) => ({ s, group: list.filter((r) => r.effective_status === s) }) ) as { s, group }}
            {#if group.length}
              <h2 class="my-4">{s[0] + s.slice(1).toLowerCase()} <small>({group.length})</small></h2>
              {#each group as r (r.id)}
                <Item
                  item={r}
                  busy={busy || editing}
                  {show}
                  bind:draft
                  select={() => (selected = { ...r })}
                  save={(v) => action(() => api.update(p!, v))}
                  remove={() => action(() => api.discard(p!, r), 'Requirement removed.')}
                />
              {/each}{/if}
          {/each}
          {#if !list.length}<p class="empty">No requirements match this view.</p>{/if}
        </section>
      </div>
    {:else if tab === 'Questions'}
      <section class="card pad stack">
        <div class="between">
          <h2>Clarification questions</h2>
          <Copy
            text={p.questions
              .filter((q) => !q.is_answered)
              .map((q) => q.question)
              .join('\n')}
            label="Copy open questions"
          />
        </div>
        <p>
          Ordered by priority. Mark a question when answered, then update the requirement to reflect the
          decision.
        </p>
        {#each p.questions as q}<label class="choice"
            ><input
              type="checkbox"
              checked={q.is_answered}
              disabled={dirty || busy}
              onchange={() => action(() => api.answer(p!, q.id, !q.is_answered))}
            /><span class={['wrap', { 'line-through': q.is_answered }]}>{q.question}</span><small
              >{q.is_answered ? 'Answered' : 'P' + q.priority}</small
            ></label
          >
        {:else}<p>No unresolved questions.</p>{/each}
      </section>
    {:else if tab === 'Checklist'}
      <section class="card pad stack">
        <div class="between">
          <h2>Deliverables checklist</h2>
          <Copy
            text={deliverables.map((r) => (r.checked ? '[x] ' : '[ ] ') + r.requirement_text).join('\n')}
            label="Copy checklist"
          />
        </div>
        {#each deliverables as r}<label class="choice"
            ><input
              type="checkbox"
              checked={r.checked}
              disabled={dirty || busy}
              onchange={() => action(() => api.update(p!, { ...r, checked: !r.checked }))}
            /><span class="wrap">{r.requirement_text}</span><small
              >{r.user_modified ? 'User edited' : 'Confirmed'}</small
            ></label
          >
        {:else}<p>No confirmed deliverables yet. Review the requirements first.</p>{/each}
      </section>
    {:else if tab === 'Project brief'}
      <Editor
        bind:content
        edited={p.brief.edited_fields}
        cancel={() => (content = { ...p!.brief.brief_content })}
        {dirty}
        busy={busy || editing}
        save={() => action(() => api.saveBrief(p!, content!), 'Brief saved.')}
      />
    {:else}
      <div class="row">
        <History size={18} />
        <h2>Analysis history</h2>
        <select
          aria-label="Analysis version"
          value={versionNumber}
          disabled={busy}
          onchange={(e) => history(Number(e.currentTarget.value))}
          >{#each p.history as h}<option value={h.run_number}
              >Version {h.run_number} · {time(h.created_at)} · {h.model_name}</option
            >{/each}</select
        >
      </div>
      {#if version}
        <p>Read-only model assessment before manual edits.</p>
        {#if version.workspace_snapshot}
          <details class="card pad">
            <summary>Saved work before the next analysis</summary>
            {#each version.workspace_snapshot.requirements as r}<p class="my-3 wrap">
                {r.effective_status} · {r.requirement_text}
                {r.user_modified ? '(user edited)' : ''}
              </p>{/each}
            {#each Object.entries(version.workspace_snapshot.brief.brief_content) as [key, value]}<p
                class="wrap"
              >
                <strong>{key.replaceAll('_', ' ')}</strong> · {value}
              </p>{/each}
          </details>
        {/if}
        <Preview preview={version.analysis_result} />
      {/if}{/if}
  </div>
{:else if !error}<div role="status" class="skeleton">
    <span class="sr-only">Loading project</span>
  </div>{/if}

<style>
  .tabs {
    border-bottom: 1px solid var(--line);
    gap: 6px 19px;
  }
  .tabs button {
    padding: 9px 1px;
    color: var(--gray);
    font-size: 14px;
    font-weight: 570;
    border-bottom: 2px solid transparent;
  }
  .tabs button.current {
    color: #076e73;
    border-bottom-color: var(--teal);
  }
  .review {
    grid-template-columns: minmax(0, 0.85fr) minmax(0, 1.15fr);
  }
  .tools select {
    font-size: 13px;
    padding: 8px;
  }
  .search {
    position: relative;
    width: 100%;
  }
  .search :global(svg) {
    position: absolute;
    top: 15px;
    left: 14px;
    color: var(--gray);
  }
  .search input {
    margin: 0;
    padding-left: 39px;
  }
  .choice {
    border-top: 1px solid var(--line);
    padding-top: 16px;
    display: flex;
    align-items: baseline;
    gap: 12px;
    font-size: 15px;
  }
  .choice span {
    flex: 1;
  }
  .choice small {
    white-space: nowrap;
  }
  select {
    max-width: 100%;
  }
  summary {
    cursor: pointer;
    font-weight: 600;
  }
  @media (max-width: 1050px) {
    .review {
      grid-template-columns: minmax(0, 1fr);
    }
  }
</style>
