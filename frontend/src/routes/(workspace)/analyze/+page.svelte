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
  import { analyze, limits } from '#lib/api/analysis.ts';
  import { save } from '#lib/api/projects.ts';
  import { message } from '#lib/api/client.ts';
  import { example } from '#lib/utils/index.ts';
  import type { Approval } from '#lib/types/index.ts';
  import Preview from '#lib/components/analysis/Preview.svelte';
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
    limits()
      .then((r) => (max = r.max_request_length))
      .catch((e) => (error = message(e)));
  });
  beforeNavigate(({ cancel, willUnload }) => {
    if ((source || result) && !saved && (willUnload || !confirm('Leave without saving this analysis?')))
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
      <p>Start with the exact message your client sent.</p>
    </div>
  </div>
  <div class="split">
    <section class="card pad stack">
      <div class="between">
        <label for="request"><FileText size={18} />Client request</label>
        <button
          class="link"
          disabled={busy}
          onclick={() => {
            source = example;
            error = '';
          }}>Load example</button
        >
      </div>
      <textarea
        id="request"
        rows="14"
        placeholder="Paste a client email, message or project request here…"
        bind:value={source}
        disabled={busy}
      ></textarea>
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
          >Your text is sent to Google Gemini for analysis. Remove sensitive or confidential information
          first.</small
        >
      </div>
      <button class="btn primary" onclick={submit} disabled={!valid || busy}
        >{#if busy}<LoaderCircle size={18} class="spin" />Analyzing…{:else}<Sparkles size={18} />Analyze
          request{/if}</button
      >
    </section>
    <div class="stack">
      {#if error}<div role="alert" class="error">{error}</div>{/if}
      <section class="card pad stack" aria-live="polite" aria-busy={busy}>
        {#if busy}<div class="row">
            <LoaderCircle class="spin text-teal" size={22} />
            <h2>Analysis in progress</h2>
          </div>
          <p role="status">Waiting for the server to extract and verify the requirements.</p>
          <div class="skeleton"></div>
        {:else}
          <ScanText size={28} class="text-teal" />
          <h2>What you’ll review</h2>
          <p>
            Check the extracted requirements against the original message. Each item is marked confirmed,
            unclear or missing.
          </p>
          <p>Review the open questions and draft brief before saving a project.</p>
          <div class="notice stack">
            <div class="row"><ClipboardList size={17} />Example request</div>
            {example}
          </div>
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
      <span class="small">Unsaved · Review before saving</span>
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
