<script lang="ts">
  import Save from '@lucide/svelte/icons/save';
  import { sectionKeys, sections, type Content } from '#lib/types/index.ts';
  import Copy from '../common/Copy.svelte';
  let {
    content = $bindable(),
    edited,
    dirty,
    busy,
    cancel,
    save
  }: {
    content: Content;
    edited: string[];
    dirty: boolean;
    busy: boolean;
    cancel: () => void;
    save: () => void;
  } = $props();
  const text = $derived(sectionKeys.map((k) => sections[k] + '\n' + content[k]).join('\n\n'));
</script>

<section class="card pad stack">
  <div class="between">
    <h2>Project brief editor</h2>
    <Copy {text} label="Copy brief" />
  </div>
  <p class="small">
    Unresolved fields start as “To be confirmed”. Your saved edits stay in place when the project is
    analyzed again.
  </p>
  {#each sectionKeys as key}<label
      >{sections[key]}
      {#if edited.includes(key)}<small>· User edited</small>{/if}
      <textarea
        rows={Math.min(12, Math.max(2, content[key].split('\n').length))}
        maxlength="32000"
        bind:value={content[key]}
        disabled={busy}
      ></textarea></label
    >{/each}
  <div class="between sticky bottom-0 bg-white py-3">
    <small role="status">{dirty ? 'Unsaved changes' : 'All changes saved'}</small>
    {#if dirty}<button class="btn" disabled={busy} onclick={cancel}>Cancel</button>{/if}
    <button class="btn primary" disabled={!dirty || busy} onclick={save}
      ><Save size={16} />Save brief</button
    >
  </div>
</section>
