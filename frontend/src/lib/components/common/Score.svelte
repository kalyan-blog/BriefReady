<script lang="ts">
  let { score }: { score: number } = $props();
</script>

<div class="ring" style:--progress={score * 3.6 + 'deg'} aria-label={'Readiness ' + score + '%'}>
  <strong>{score}%</strong>
</div>

<style>
  .ring {
    width: var(--diameter, 64px);
    aspect-ratio: 1;
    flex-shrink: 0;
    padding: 5px;
    background: conic-gradient(var(--teal) var(--progress), #e6efee 0);
    border-radius: 100%;
  }
  .ring strong {
    display: grid;
    place-items: center;
    height: 100%;
    background: white;
    border-radius: 100%;
    font-size: var(--ring-size, 15px);
    letter-spacing: -0.04em;
  }
</style>
