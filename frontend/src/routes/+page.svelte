<script lang="ts">
  import Brand from '#lib/components/common/Brand.svelte';
  import Demo from '#lib/components/layout/Demo.svelte';
  import ArrowRight from '@lucide/svelte/icons/arrow-right';
  import Play from '@lucide/svelte/icons/play';
  import Menu from '@lucide/svelte/icons/menu';
  import X from '@lucide/svelte/icons/x';
  import TextCursorInput from '@lucide/svelte/icons/text-cursor-input';
  import ListFilter from '@lucide/svelte/icons/list-filter';
  import ScanText from '@lucide/svelte/icons/scan-text';
  import CircleHelp from '@lucide/svelte/icons/circle-question-mark';
  import FileCheck2 from '@lucide/svelte/icons/file-check-corner';
  import Quote from '@lucide/svelte/icons/quote';
  import ListChecks from '@lucide/svelte/icons/list-checks';
  import BookOpenCheck from '@lucide/svelte/icons/book-open-check';
  import Sparkles from '@lucide/svelte/icons/sparkles';
  let open = $state(false);
  const steps = [
    { icon: TextCursorInput, title: 'Paste', detail: 'Bring in the original message or email.' },
    { icon: ListFilter, title: 'Extract', detail: 'Separate the scope, features and constraints.' },
    { icon: ScanText, title: 'Verify', detail: 'Trace each decision to the client’s words.' },
    {
      icon: CircleHelp,
      title: 'Detect gaps',
      detail: 'Prioritize questions about cost, timing and handoff.'
    },
    { icon: FileCheck2, title: 'Generate brief', detail: 'Review, edit and copy the agreed details.' }
  ];
  const features = [
    {
      icon: Quote,
      title: 'Evidence you can check',
      detail:
        'Select a quote to find its exact place in the request. Your edits stay separate from the original assessment.'
    },
    {
      icon: ListChecks,
      title: 'Questions worth asking first',
      detail: 'See missing decisions alongside a completeness score. Check off answers as you get them.'
    },
    {
      icon: BookOpenCheck,
      title: 'A brief that grows with the project',
      detail:
        'Edit the scope, timeline and acceptance criteria. Revisit earlier analyses when the conversation changes.'
    }
  ];
</script>

<svelte:head
  ><meta
    name="description"
    content="Turn client messages into editable project briefs with source quotes, prioritized questions and a clear view of what’s missing."
  /></svelte:head
>
<div class="home">
  <header>
    <nav class="between inner">
      <Brand />
      <div class={['navlinks', { open }]}>
        {#each ['Features', 'How it works', 'About'] as item}<a
            href={'#' + item.toLowerCase().replaceAll(' ', '-')}
            onclick={() => (open = false)}>{item}</a
          >{/each}
        <a class="mobile" href="/login">Sign in</a>
      </div>
      <div class="row">
        <a class="signin" href="/login">Sign in</a><a class="btn primary" href="/register"
          >Get started <ArrowRight size={16} /></a
        >
        <button
          class="icon mobile"
          aria-label="Toggle navigation"
          aria-expanded={open}
          onclick={() => (open = !open)}
          >{#if open}<X />{:else}<Menu />{/if}</button
        >
      </div>
    </nav>
  </header>
  <main>
    <section class="hero">
      <div class="intro">
        <div class="tag"><Sparkles size={16} strokeWidth={2} />Clarify Before You Create</div>
        <h1>Turn unclear requests into<br /> <span>clear project briefs.</span></h1>
        <p>
          Verify requirements against client messages, spot missing details, and know exactly what to ask
          next.
        </p>
        <div class="row actions">
          <a href="/register" class="btn primary">Get started <ArrowRight size={19} /></a><a
            href="#how-it-works"
            class="btn"><Play size={16} fill="currentColor" />How it works</a
          >
        </div>
      </div>
      <Demo />
    </section>
    <section class="inner block" id="how-it-works">
      <div class="eyebrow">How it works</div>
      <h2>From a message to a shared plan.</h2>
      <p>
        A casual “Can you build this?” can leave weeks of work open to interpretation. Get the details
        agreed before you start.
      </p>
      <div class="steps">
        {#each steps as step, i}<div>
            <div class="row"><step.icon size={23} />0{i + 1}</div>
            <h3>{step.title}</h3>
            <p>{step.detail}</p>
          </div>{/each}
      </div>
    </section>
    <section class="band" id="features">
      <div class="inner block benefits">
        <div>
          <div class="eyebrow">Features</div>
          <h2>Less guessing.<br />Clearer handoffs.</h2>
          <p>Give clients and teammates the same picture of what you’re building.</p>
        </div>
        <div>
          {#each features as feature}<article>
              <feature.icon size={23} />
              <div>
                <h3>{feature.title}</h3>
                <p>{feature.detail}</p>
              </div>
            </article>{/each}
        </div>
      </div>
    </section>
    <section id="about" class="inner block text-center">
      <div class="eyebrow">About BriefReady AI</div>
      <h2>Start with the right questions.</h2>
      <p class="mx-auto">
        Built for freelancers, agencies and engineering teams who want to agree on scope before
        committing to delivery.
      </p>
      <a href="/register" class="btn primary mt-7">Get started <ArrowRight size={18} /></a>
    </section>
  </main>
  <footer>
    <div class="inner between">
      <Brand /><small>Clarify Before You Create.</small><a class="link" href="/login"
        >Sign in <ArrowRight size={15} /></a
      >
    </div>
  </footer>
</div>

<style>
  .home,
  header {
    background: #fff;
  }
  header {
    border-bottom: 1px solid var(--line);
    position: relative;
    z-index: 3;
  }
  .inner {
    max-width: 1200px;
    margin: auto;
    padding-inline: 36px;
  }
  nav {
    height: 76px;
    font-size: 14px;
    font-weight: 550;
  }
  nav > .row {
    gap: 25px;
  }
  .navlinks {
    display: flex;
    gap: 36px;
    color: #41526a;
  }
  nav a:not(.btn):hover {
    color: var(--teal);
  }
  .mobile {
    display: none;
  }
  .hero {
    position: relative;
    background: linear-gradient(#fbfdfd 0%, #f4fbfa 53%, #e6f5f3 79%, white 100%);
    isolation: isolate;
    padding: clamp(54px, 5vw, 84px) 26px 32px;
  }
  .hero:before {
    content: '';
    position: absolute;
    inset: 0;
    z-index: -1;
    background-image:
      linear-gradient(#49887d12 1px, transparent 1px),
      linear-gradient(90deg, #49887d12 1px, transparent 1px);
    background-size: 48px 48px;
    mask-image: linear-gradient(transparent, #000 48%, transparent 98%);
  }
  .intro {
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
  }
  .tag {
    color: #097175;
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-size: 13px;
    letter-spacing: 0.01em;
    font-weight: 600;
    border: 1px solid #bee5df;
    border-radius: 30px;
    padding: 5px 13px;
    background: #ebf9f5;
  }
  h1 {
    font-size: clamp(48px, 5.5vw, 80px);
    line-height: 1.075;
    letter-spacing: -0.055em;
    margin: 21px auto 19px;
    font-weight: 720;
    text-wrap: balance;
  }
  h1 span {
    color: var(--teal);
  }
  .intro p {
    max-width: 600px;
    font-size: clamp(17px, 1.38vw, 20px);
    line-height: 1.6;
    letter-spacing: -0.012em;
    text-wrap: balance;
    color: #516277;
  }
  .actions {
    margin: 29px auto clamp(44px, 4.3vw, 66px);
    justify-content: center;
    gap: 14px;
  }
  .actions .btn {
    min-height: 51px;
    font-size: 16px;
    padding-inline: 24px;
    gap: 11px;
    border-radius: 10px;
  }
  .block {
    padding-block: 90px;
  }
  .block h2 {
    font-size: clamp(32px, 3.25vw, 48px);
    margin: 15px 0;
    line-height: 1.13;
    letter-spacing: -0.05em;
  }
  .block p {
    max-width: 590px;
    font-size: 17px;
  }
  .steps {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    margin-top: 45px;
    gap: 24px;
  }
  .steps > div {
    border-top: 2px solid #c9e6e4;
    padding-top: 25px;
  }
  .steps .row {
    color: var(--teal);
    font-weight: 650;
    font-size: 13px;
    margin-bottom: 20px;
  }
  .steps p,
  article p {
    font-size: 15px;
  }
  h3 {
    font-size: 18px;
  }
  .band {
    background: #f4f9f9;
  }
  .benefits {
    display: grid;
    grid-template-columns: 1fr 1.15fr;
    gap: 13%;
  }
  article {
    display: flex;
    gap: 18px;
  }
  article :global(svg) {
    flex-shrink: 0;
    color: var(--teal);
  }
  article + article {
    margin-top: 23px;
    border-top: 1px solid #d6e5e6;
    padding-top: 23px;
  }
  footer {
    border-top: 1px solid var(--line);
    padding: 28px 0;
  }
  @media (max-width: 820px) {
    .mobile {
      display: flex;
    }
    .signin,
    .navlinks {
      display: none;
    }
    .navlinks.open {
      display: flex;
      flex-direction: column;
      gap: 0;
      position: absolute;
      left: 0;
      right: 0;
      top: 100%;
      background: white;
      box-shadow: 0 14px 22px #172b4214;
      padding: 15px;
    }
    .navlinks a {
      padding: 12px;
    }
    nav > .row {
      gap: 6px;
    }
    .inner {
      padding-inline: 21px;
    }
    .steps {
      grid-template-columns: repeat(2, 1fr);
    }
    .benefits {
      grid-template-columns: 1fr;
      gap: 36px;
    }
    .block {
      padding-block: 62px;
    }
  }
  @media (max-width: 600px) {
    nav.inner {
      height: 66px;
      padding: 0 12px;
    }
    .hero {
      padding: 46px 14px 10px;
    }
    h1 {
      font-size: clamp(37px, 8vw, 48px);
    }
    h1 br {
      display: none;
    }
    .intro p {
      font-size: 16px;
      max-width: 370px;
    }
    .actions {
      gap: 10px;
      margin: 24px auto 36px;
    }
    .actions .btn {
      padding: 10px 14px;
      min-height: 46px;
      font-size: 14px;
      gap: 7px;
    }
    nav :global(.brand) {
      font-size: 17px;
    }
    nav :global(.brand img) {
      width: 27px;
      margin-right: 5px;
    }
    nav .primary {
      padding: 7px 10px;
      font-size: 13px;
      min-height: 37px;
    }
    .steps {
      gap: 20px 12px;
    }
    .steps p {
      font-size: 14px;
    }
    footer small {
      display: none;
    }
  }
  @media (max-width: 375px) {
    nav .primary :global(svg) {
      display: none;
    }
    nav.inner {
      padding: 0 8px;
      gap: 0;
    }
  }
</style>
