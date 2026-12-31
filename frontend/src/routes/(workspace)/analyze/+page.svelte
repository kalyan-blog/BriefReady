<script lang="ts">
  import { goto, beforeNavigate } from '$app/navigation';
  import { onMount } from 'svelte';
  import ArrowLeft from '@lucide/svelte/icons/arrow-left';
  import ClipboardList from '@lucide/svelte/icons/clipboard-list';
  import FileText from '@lucide/svelte/icons/file-text';
  import LoaderCircle from '@lucide/svelte/icons/loader-circle';
  import ScanText from '@lucide/svelte/icons/scan-text';
  import ShieldCheck from '@lucide/svelte/icons/shield-check';
  import Sparkles from '@lucide/svelte/icons/sparkles';
  import Save from '@lucide/svelte/icons/save';
  import Trash2 from '@lucide/svelte/icons/trash-2';
  import { analyze, limits, samples, type Sample } from '#lib/api/analysis.ts';
  import { account } from '#lib/stores/account.svelte.ts';
  import { save } from '#lib/api/projects.ts';
  import { message } from '#lib/api/client.ts';
  import { example } from '#lib/utils/index.ts';
  import type { Approval } from '#lib/types/index.ts';
  import Preview from '#lib/components/analysis/Preview.svelte';
  const demo = $derived(account.user?.is_demo);
  let choices = $state<Sample[]>([]);
  let source = $state(''),
    max = $state(15000),
    busy = $state(false),
    error = $state(''),
    result = $state<Approval | null>(null),
    title = $state(''),
    saved = $state(false);
  const length = $derived(Array.from(source).length),
    valid = $derived(Array.from(source.trim()).length >= 20 && length <= max);
  onMount(() => {
    if (demo) {
      samples()
        .then((rows) => {
          choices = rows;
          source = rows.at(-1)?.source ?? '';
        })
        .catch((e) => (error = message(e)));
      return;
    }
    limits()
      .then((r) => (max = r.max_request_length))
      .catch((e) => (error = message(e)));
  });
  beforeNavigate(({ cancel, willUnload }) => {
    if (
      account.user &&
      ((!demo && source) || result) &&
      !saved &&
      (willUnload || !confirm('Leave without saving this analysis?'))
    )
      cancel();
  });
  async function submit() {
    if (busy || !valid) return;
    busy = true;
    error = '';
    try {
      result = await analyze(source);
      title = result.preview.title;
      window.scrollTo(0, 0);
    } catch (e) {
      error = message(e);
    } finally {
      busy = false;
    }
  }
  async function approve() {
    if (!result || busy) return;
    busy = true;
    error = '';
    try {
      const p = await save(result, title);
      saved = true;
      await goto('/projects/' + p.id + '?saved=1');
    } catch (e) {
      error = message(e);
    } finally {
      busy = false;
    }
  }
</script>

{#if !result}
  <div class="head">
    <div>
      <h1>New analysis</h1>
      <p>
        {demo
          ? 'Select a curated request to review its evidence and build a brief.'
          : 'Start with the exact message your client sent.'}
      </p>
    </div>
  </div>
  <div class="split">
    <section class="card pad stack">
      {#if demo}
        <label
          >Sample project
          <select bind:value={source} disabled={busy || !choices.length}>
            {#each choices as choice}<option value={choice.source}>{choice.title}</option>{/each}
          </select>
        </label>
      {/if}
      <div class="between">
        <label for="request"><FileText size={18} />Client request</label>
        {#if !demo}
          <button
            class="link"
            disabled={busy}
            onclick={() => {
              source = example;
              error = '';
            }}>Load example</button
          >
        {/if}
      </div>
      <textarea
        id="request"
        rows={demo ? 8 : 14}
        readonly={demo}
        placeholder="Paste a client email, message or project request here…"
        bind:value={source}
        disabled={busy}
      ></textarea>
      {#if demo}
        <small
          >These examples use hand-picked evidence and BriefReady’s scoring rules. No request is sent to
          Gemini.</small
        >
      {:else}
        <div class="between">
          <button
            class="link"
            onclick={() => {
              source = error = '';
            }}
            disabled={busy || !length}><Trash2 size={15} />Clear</button
          >
          <small class={{ invalid: length > max }}
            >{length.toLocaleString()} / {max.toLocaleString()} characters</small
          >
        </div>
        {#if !valid}<small role="status"
            >{length > max
              ? 'Shorten the request to fit the character limit.'
              : 'Enter at least 20 characters.'}</small
          >{/if}
        <div class="flex gap-2">
          <ShieldCheck class="shrink-0 text-teal" size={18} /><small
            >Your text is sent directly to Google Gemini for analysis. Remove sensitive or confidential
            information first.</small
          >
        </div>
      {/if}
      <button class="btn primary" onclick={submit} disabled={!valid || busy}
        >{#if busy}<LoaderCircle size={18} class="spin" />Analyzing…{:else if demo}<ClipboardList
            size={18}
          />Build sample preview{:else}<Sparkles size={18} />Analyze request{/if}</button
      >
    </section>
    <div class="stack">
      {#if error}<div role="alert" class="error">{error}</div>{/if}
      <section class="card pad stack" aria-live="polite" aria-busy={busy}>
        {#if busy}<div class="row">
            <LoaderCircle class="spin text-teal" size={22} />
            <h2>Analysis in progress</h2>
          </div>
          <p role="status">
            {demo
              ? 'Checking the sample evidence and scoring readiness.'
              : 'Waiting for the server to extract and verify the requirements.'}
          </p>
          <div class="skeleton"></div>
        {:else}
          <ScanText size={28} class="text-teal" />
          <h2>What you’ll review</h2>
          <p>
            Check the extracted requirements against the original message. Each item is marked confirmed,
            unclear or missing.
          </p>
          <p>Review the open questions and draft brief before saving a project.</p>
          {#if !demo}<div class="notice stack">
              <div class="row"><ClipboardList size={17} />Example request</div>
              {example}
            </div>{/if}
          <small>Previews expire in one hour. Only approved projects appear in your workspace.</small>
        {/if}
      </section>
    </div>
  </div>
{:else}
  <div class="stack">
    <button
      class="link self-start"
      onclick={() => {
        result = null;
        error = '';
      }}
      disabled={busy}><ArrowLeft size={16} />Back to request</button
    >
    <div class="between">
      <h1>Analysis preview</h1>
      <span class="small"
        >Unsaved · {result.preview.model_name.startsWith('Curated sample')
          ? 'Curated sample (no AI)'
          : result.reused
            ? `Reused live result (${result.preview.model_name})`
            : `Live AI (${result.preview.model_name})`}</span
      >
    </div>
    <div class="card pad between">
      <label class="grow">Project title<input maxlength="150" bind:value={title} /></label><button
        class="btn primary self-end"
        disabled={busy || !title.trim()}
        onclick={approve}><Save size={17} />{busy ? 'Saving…' : 'Save project'}</button
      >
    </div>
    {#if error}<div class="error" role="alert">{error}</div>{/if}
    <Preview preview={result.preview} />
  </div>
{/if}

<style>
  label[for] {
    display: flex;
    gap: 9px;
    align-items: center;
    font-size: 17px;
  }
  .invalid {
    color: #ae303b;
  }
</style>
