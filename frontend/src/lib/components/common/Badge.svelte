<script lang="ts">
  import CircleCheck from '@lucide/svelte/icons/circle-check';
  import CircleHelp from '@lucide/svelte/icons/circle-question-mark';
  import CircleMinus from '@lucide/svelte/icons/circle-minus';
  let { status, edited = false }: { status: 'CONFIRMED' | 'UNCLEAR' | 'MISSING'; edited?: boolean } =
    $props();
</script>

<span class={'badge ' + status}
  >{#if status === 'CONFIRMED'}<CircleCheck
      size={14}
    />Confirmed{:else if status === 'UNCLEAR'}<CircleHelp size={14} />Unclear{:else}<CircleMinus
      size={14}
    />Missing{/if}</span
>
{#if edited}<span class="edited">User edited</span>{/if}

<style>
  .badge,
  .edited {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    white-space: nowrap;
    font-size: 12px;
    font-weight: 600;
    border-radius: 20px;
    padding: 4px 9px;
    line-height: 1.45;
  }
  .CONFIRMED {
    background: #e3f7ee;
    color: #126546;
  }
  .UNCLEAR {
    background: #fff3d9;
    color: #895203;
  }
  .MISSING {
    background: #ffebea;
    color: #a43a3d;
  }
  .edited {
    background: #e8eef6;
    color: var(--navy);
  }
</style>
