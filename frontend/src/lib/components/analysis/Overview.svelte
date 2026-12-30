<script lang="ts">
  import Score from '../common/Score.svelte';
  let { score, critical }: { score: number; critical: string[] } = $props();
</script>

<div class="card pad between">
  <div class="flex items-center gap-4">
    <Score {score} />
    <div>
      <h2>Brief readiness</h2>
      <p class="small">A completeness indicator. Project success depends on more than this score.</p>
    </div>
  </div>
  {#if critical.length}<div class="gaps">
      <strong>Critical decisions missing</strong>
      <p>{critical.join(' · ')}</p>
    </div>{/if}
</div>

<style>
  .gaps {
    font-size: 13px;
    max-width: 430px;
    overflow-wrap: anywhere;
  }
  .gaps strong {
    color: #a33a41;
  }
  .gaps p {
    margin-top: 5px;
  }
</style>
