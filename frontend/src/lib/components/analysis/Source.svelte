<script lang="ts">
  import { tick } from 'svelte';
  import MessagesSquare from '@lucide/svelte/icons/messages-square';
  import type { Evidence } from '#lib/types/index.ts';
  let { source, selected }: { source: string; selected?: Evidence | null } = $props();
  const chars = $derived(Array.from(source)),
    start = $derived(selected?.evidence_start ?? 0),
    end = $derived(start + Array.from(selected?.source_quote ?? '').length);
  let marker = $state<HTMLElement>();
  $effect(() => {
    if (selected) tick().then(() => marker?.scrollIntoView({ block: 'center', behavior: 'instant' }));
  });
</script>

<article class="card pad">
  <h2 class="row"><MessagesSquare size={19} />Original request</h2>
  <div class="wrap">
    {chars.slice(0, start).join('')}{#if selected}<mark bind:this={marker}
        >{chars.slice(start, end).join('')}</mark
      >{/if}{chars.slice(end).join('')}
  </div>
</article>

<style>
  article {
    position: sticky;
    top: 24px;
    align-self: start;
  }
  .wrap {
    margin-top: 16px;
    max-height: 62dvh;
    overflow: auto;
    color: #405168;
    line-height: 1.85;
  }
  mark {
    background: #ffe29a;
    padding-block: 2px;
    color: #463718;
  }
  @media (max-width: 1050px) {
    article {
      position: static;
    }
    .wrap {
      max-height: 250px;
    }
  }
</style>
