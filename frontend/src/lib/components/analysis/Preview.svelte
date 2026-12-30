<script lang="ts">
  import type { Preview, Evidence } from '#lib/types/index.ts';
  import { sections, sectionKeys } from '#lib/types/index.ts';
  import Badge from '../common/Badge.svelte';
  import Overview from './Overview.svelte';
  import Source from './Source.svelte';
  let { preview }: { preview: Preview } = $props();
  let selected = $state<Evidence | null>(null);
</script>

<Overview score={preview.readiness_score} critical={preview.critical} />
<div class="split">
  <Source source={preview.original_request} {selected} />
  <section class="card pad stack">
    <h2>Requirements</h2>
    {#each preview.requirements as r}
      <div class="stack border-t border-slate-200 pt-4 gap-2!">
        <div class="between"><small>{r.category}</small><Badge status={r.status} /></div>
        <strong class="wrap">{r.requirement_text}</strong>
        {#if r.source_quote}<button class="link wrap text-left" onclick={() => (selected = r)}
            >“{r.source_quote}”</button
          >{/if}
        <p class="small">{r.reason}</p>
      </div>
    {/each}
  </section>
</div>
<section class="card pad stack">
  <h2>Clarification questions</h2>
  {#each preview.requirements
    .filter((r) => r.clarification_question)
    .sort((a, b) => a.priority - b.priority) as r}<p class="wrap">{r.clarification_question}</p>{:else}<p
    >
      No open questions.
    </p>{/each}
</section>
<section class="card pad stack">
  <h2>Project brief</h2>
  {#each sectionKeys as k}<div>
      <h3>{sections[k]}</h3>
      <p class="wrap">{preview.brief[k]}</p>
    </div>{/each}
</section>
