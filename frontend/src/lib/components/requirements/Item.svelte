<script lang="ts">
  import Pencil from '@lucide/svelte/icons/pencil';
  import Trash2 from '@lucide/svelte/icons/trash-2';
  import Quote from '@lucide/svelte/icons/quote';
  import { statuses, type Requirement } from '#lib/types/index.ts';
  import Badge from '../common/Badge.svelte';
  import Confirm from '../common/Confirm.svelte';
  let {
    item,
    busy,
    show,
    select,
    save,
    remove,
    draft = $bindable()
  }: {
    item: Requirement;
    busy: boolean;
    show: boolean;
    select: () => void;
    save: (item: Requirement) => void;
    remove: () => void;
    draft: Requirement | null;
  } = $props();
</script>

<article>
  <div class="between">
    <div class="row">
      <Badge status={item.effective_status} edited={item.user_modified} /><small>{item.category}</small>
    </div>
    <div class="flex">
      <button
        class="icon"
        aria-label="Edit requirement"
        disabled={busy || !!draft}
        onclick={() => (draft = { ...item })}><Pencil size={16} /></button
      >
      <Confirm
        compact
        danger
        disabled={busy || !!draft}
        title="Delete requirement?"
        label="Delete requirement"
        detail="This also removes its clarification question. Earlier analysis versions will remain available."
        action={remove}><Trash2 size={16} /></Confirm
      >
    </div>
  </div>
  {#if draft && draft.id === item.id}
    <div class="stack my-3">
      <label
        >Requirement<textarea bind:value={draft.requirement_text} disabled={busy} maxlength="500"
        ></textarea></label
      >
      <label
        >Manual status override<select
          bind:value={draft.user_status_override}
          disabled={busy}
          class="w-full"
          ><option value={null}>Use AI status ({item.ai_status})</option>{#each statuses as s}<option
              value={s}>{s}</option
            >{/each}</select
        ></label
      >
      <small>Unsaved changes · Your edits are separate from the original evidence.</small>
      <div class="row">
        <button
          disabled={busy || !draft.requirement_text.trim()}
          class="btn primary"
          onclick={() => draft && save(draft)}>Save requirement</button
        ><button class="btn" disabled={busy} onclick={() => (draft = null)}>Cancel</button>
      </div>
    </div>
  {:else}<h3 class="wrap">{item.requirement_text}</h3>{/if}
  {#if item.user_modified}<p class="small wrap">
      Original AI assessment · {item.ai_status} · {item.ai_text}
    </p>{/if}
  {#if item.source_quote}
    <button class="quote" onclick={select}
      ><Quote size={15} /><span class="wrap"
        >{show ? '“' + item.source_quote + '”' : 'Show source evidence'}</span
      ></button
    >
  {/if}
  <p class="small">{item.reason}</p>
</article>

<style>
  article {
    padding: 14px 0;
    border-top: 1px solid var(--line);
  }
  h3 {
    margin: 6px 0 10px;
    font-size: 15px;
    line-height: 1.55;
  }
  .quote {
    display: flex;
    align-items: start;
    gap: 9px;
    text-align: left;
    color: #0b696d;
    background: #f0f8f8;
    padding: 10px 13px;
    border-radius: 8px;
    font-size: 14px;
    margin-block: 9px;
    width: 100%;
  }
  .quote :global(svg) {
    flex-shrink: 0;
    margin-top: 3px;
  }
  .quote:hover {
    background: #e2f3f1;
  }
</style>
