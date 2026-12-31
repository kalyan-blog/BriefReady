<script lang="ts">
  import Copy from '@lucide/svelte/icons/copy';
  import Check from '@lucide/svelte/icons/check';
  let { text, label }: { text: string; label: string } = $props();
  let feedback = $state('');
  async function copy() {
    try {
      await navigator.clipboard.writeText(text);
      feedback = 'Copied';
    } catch {
      feedback = 'Copy failed. Allow clipboard access.';
    }
    setTimeout(() => (feedback = ''), 2600);
  }
</script>

<button type="button" class="btn" disabled={!text} onclick={copy}
  >{#if feedback === 'Copied'}<Check size={16} />{:else}<Copy size={16} />{/if}<span aria-live="polite"
    >{feedback || label}</span
  ></button
>
