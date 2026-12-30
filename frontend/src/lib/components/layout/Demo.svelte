<script lang="ts">
  import FolderOpen from '@lucide/svelte/icons/folder-open';
  import ChevronRight from '@lucide/svelte/icons/chevron-right';
  import TextAlignStart from '@lucide/svelte/icons/text-align-start';
  import ClipboardList from '@lucide/svelte/icons/clipboard-list';
  import FileText from '@lucide/svelte/icons/file-text';
  import ArrowRight from '@lucide/svelte/icons/arrow-right';
  import MessagesSquare from '@lucide/svelte/icons/messages-square';
  import ScanLine from '@lucide/svelte/icons/scan-line';
  import Badge from '../common/Badge.svelte';
  let active = $state(-1);
  let brief = $state(false);
  const items = [
    ['Bakery website', 'CONFIRMED'],
    ['Online menu', 'CONFIRMED'],
    ['Delivery timeline', 'UNCLEAR'],
    ['Project budget', 'MISSING']
  ] as const;
</script>

<div class="frame" aria-label="Interactive example project">
  <div class="demo">
    <div class="bar between">
      <div class="row">
        <FolderOpen size={18} /> <span>Projects</span><ChevronRight size={15} /><strong
          >Bloom Bakery</strong
        >
      </div>
      <div class="example">Example project</div>
    </div>
    <div class="panes">
      <div class="source">
        <h3><MessagesSquare size={19} />Client request</h3>
        <div class="message">
          Hi! We’re opening a new bakery and need a <mark class={{ active: active === 0 }}
            >website for Bloom Bakery</mark
          >
          with an <mark class={{ active: active === 1 }}>online menu</mark>.<br /><br />We’d love to have
          it ready <mark class={['amber', { active: active === 2 }]}>as soon as possible</mark>. Can you
          help?
        </div>
        <div class="note">
          <ScanLine size={16} />{active === 3
            ? 'No budget was mentioned.'
            : 'Original message preserved'}
        </div>
      </div>
      <div class="divider"><ArrowRight size={20} /></div>
      <div class="result">
        <div class="tabs">
          <button class={{ on: !brief }} onclick={() => (brief = false)}
            ><ClipboardList size={18} />Requirements</button
          ><button class={{ on: brief }} onclick={() => (brief = true)}
            ><FileText size={17} />Project brief</button
          >
        </div>
        {#if !brief}
          {#each items as item, i}
            <button
              class={['item', { chosen: active === i }]}
              onclick={() => (active = active === i ? -1 : i)}
              ><span>{item[0]}</span><Badge status={item[1]} /></button
            >
          {/each}
        {:else}
          <div class="stack py-5">
            <h3><TextAlignStart size={18} />Bloom Bakery website</h3>
            <p>Build a website for Bloom Bakery with an online menu.</p>
            <div class="small">Delivery date and budget</div>
            <strong>To be confirmed</strong>
          </div>
        {/if}
      </div>
    </div>
  </div>
</div>

<style>
  .frame {
    max-width: 1010px;
    margin: auto;
    padding: 8px;
    background: #ffffffa8;
    border: 1px solid #d6e8e7;
    border-radius: 23px;
    box-shadow:
      0 24px 65px -24px #13465235,
      0 6px 16px #16384109;
  }
  .demo {
    background: white;
    border: 1px solid #d9e3e9;
    overflow: hidden;
    border-radius: 16px;
  }
  .bar {
    background: #fbfcfe;
    border-bottom: 1px solid var(--line);
    padding: 16px 28px;
    font-size: 13px;
    color: #697890;
  }
  .bar .row {
    gap: 10px;
  }
  .bar strong {
    letter-spacing: 0;
    font-weight: 600;
  }
  .example {
    font-size: 12px;
    display: flex;
    align-items: center;
    gap: 7px;
    color: #61718a;
  }
  .example:before {
    content: '';
    width: 7px;
    height: 7px;
    background: #239d93;
    border-radius: 100%;
  }
  .panes {
    display: grid;
    grid-template-columns: 46% 54%;
    position: relative;
  }
  .source,
  .result {
    padding: 28px 36px 26px;
  }
  .source {
    border-right: 1px solid var(--line);
    background: linear-gradient(135deg, #fff, #fbfcfe);
    padding-right: 42px;
  }
  .divider {
    position: absolute;
    top: 50%;
    left: 46%;
    transform: translate(-50%, -50%);
    border: 1px solid #c5e3df;
    color: var(--teal);
    background: white;
    box-shadow: 0 3px 10px #15675f13;
    border-radius: 100%;
    padding: 9px;
  }
  h3,
  .note,
  .tabs,
  .tabs button {
    display: flex;
    align-items: center;
    gap: 9px;
  }
  h3 {
    font-size: 16px;
  }
  h3 :global(svg) {
    color: var(--teal);
  }
  .message {
    margin: 20px 0;
    padding: 18px 20px;
    line-height: 1.8;
    border: 1px solid #e2e8ef;
    border-radius: 5px 14px 14px 14px;
    background: #f6f8fb;
    color: #394b61;
  }
  mark {
    background: #c9f0e5;
    color: #114f47;
    border-radius: 3px;
    padding: 2px;
  }
  .amber {
    background: #ffecc0;
    color: #744807;
  }
  mark.active {
    box-shadow: 0 0 0 2px #088488;
  }
  .note {
    font-size: 12px;
    color: #62738a;
  }
  .tabs {
    gap: 26px;
    border-bottom: 1px solid var(--line);
    margin-bottom: 6px;
  }
  .tabs button {
    padding-bottom: 14px;
    font-size: 14px;
    font-weight: 600;
    border-bottom: 2px solid transparent;
    color: #68758c;
  }
  .tabs button.on {
    color: #067578;
    border-color: var(--teal);
  }
  .item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    width: 100%;
    font-size: 14px;
    font-weight: 510;
    padding: 14px 0;
    text-align: left;
  }
  .item:hover,
  .item.chosen {
    color: var(--teal);
    background: #f7fbfb;
  }
  .item + .item {
    border-top: 1px solid #edf0f4;
  }
  @media (max-width: 800px) {
    .panes {
      grid-template-columns: 1fr;
    }
    .source,
    .result {
      padding: 20px;
      border-right: none;
    }
    .source {
      border-bottom: 1px solid var(--line);
    }
    .divider {
      display: none;
    }
    .frame {
      max-width: 540px;
      padding: 5px;
    }
    .message {
      font-size: 14px;
      padding: 14px;
      margin: 14px 0;
    }
    .bar {
      padding: 14px 18px;
    }
    .example {
      display: none;
    }
    .tabs {
      gap: 16px;
    }
    .tabs button {
      font-size: 13px;
      gap: 6px;
    }
  }
  @media (max-width: 400px) {
    .tabs button :global(svg) {
      display: none;
    }
    .item {
      font-size: 13px;
    }
    .result {
      padding: 15px;
    }
  }
</style>
