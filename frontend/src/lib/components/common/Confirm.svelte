<script lang="ts">
  import { Dialog } from 'bits-ui';
  let {
    label,
    title,
    detail,
    action,
    danger = false,
    disabled = false,
    compact = false,
    children
  }: {
    label: string;
    title: string;
    detail: string;
    action: () => void;
    danger?: boolean;
    disabled?: boolean;
    compact?: boolean;
    children: import('svelte').Snippet;
  } = $props();
  let open = $state(false);
</script>

<Dialog.Root bind:open
  ><Dialog.Trigger class={compact ? 'icon' : 'btn'} aria-label={label} {disabled}
    >{@render children()}</Dialog.Trigger
  >
  <Dialog.Portal
    ><Dialog.Overlay class="fixed inset-0 z-40 bg-slate-950/40" /><Dialog.Content
      class="card pad fixed z-50 w-[min(420px,92vw)] left-1/2 top-1/2 -translate-x-1/2 -translate-y-1/2"
    >
      <Dialog.Title class="text-xl font-semibold">{title}</Dialog.Title>
      <Dialog.Description class="my-4">{detail}</Dialog.Description>
      <div class="row justify-end">
        <Dialog.Close class="btn">Cancel</Dialog.Close><button
          class={danger ? 'btn danger' : 'btn primary'}
          onclick={() => {
            open = false;
            action();
          }}>{label}</button
        >
      </div>
    </Dialog.Content></Dialog.Portal
  ></Dialog.Root
>
