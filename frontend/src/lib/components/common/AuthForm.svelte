<script lang="ts">
  import { goto } from '$app/navigation';
  import { onMount } from 'svelte';
  import FolderOpen from '@lucide/svelte/icons/folder-open';
  import Copy from './Copy.svelte';
  import { z } from 'zod';
  import ArrowRight from '@lucide/svelte/icons/arrow-right';
  import LoaderCircle from '@lucide/svelte/icons/loader-circle';
  import Eye from '@lucide/svelte/icons/eye';
  import EyeOff from '@lucide/svelte/icons/eye-off';
  import Brand from './Brand.svelte';
  import {
    authenticate,
    confirmReset,
    demoLogin,
    requestReset,
    type DemoLogin
  } from '#lib/api/auth.ts';
  import { message } from '#lib/api/client.ts';
  let { mode }: { mode: 'login' | 'register' | 'forgot-password' } = $props();
  const register = $derived(mode === 'register'),
    reset = $derived(mode === 'forgot-password');
  let name = $state(''),
    email = $state(''),
    password = $state(''),
    otp = $state(''),
    resetStep = $state<'request' | 'confirm' | 'done'>('request'),
    error = $state(''),
    busy = $state(false),
    visible = $state(false);
  let demo = $state<DemoLogin | null>(null),
    loading = $state(false),
    demoError = $state(''),
    tryingDemo = $state(false),
    success = $state('');
  async function loadDemo() {
    loading = true;
    demoError = '';
    try {
      demo = await demoLogin();
    } catch {
      demoError = 'Could not load the demo account.';
    } finally {
      loading = false;
    }
  }
  onMount(() => {
    if (mode === 'login') void loadDemo();
  });
  async function submit(useDemo = false) {
    if (busy) return;
    tryingDemo = useDemo;
    error = success = '';
    if (useDemo && demo) {
      email = demo.email;
      password = demo.password;
      visible = false;
    }
    if (register && !name.trim()) {
      error = 'Enter your name.';
      return;
    }
    if (!z.email().safeParse(email.trim()).success) {
      error = 'Enter a valid email address.';
      return;
    }
    if (reset && resetStep === 'confirm') {
      if (otp.trim().length < 4) {
        error = 'Enter the verification code sent to your email.';
        return;
      }
      if (password.length < 10) {
        error = 'Use at least 10 characters for your new password.';
        return;
      }
      busy = true;
      try {
        await confirmReset(email.trim(), otp.trim(), password);
        password = otp = '';
        resetStep = 'done';
        success = 'Password updated. You can now sign in with your new password.';
      } catch (e) {
        error = message(e);
      } finally {
        busy = false;
      }
      return;
    }
    if (!reset && password.length < (register ? 10 : 1)) {
      error = register ? 'Use at least 10 characters for your password.' : 'Enter your password.';
      return;
    }
    busy = true;
    try {
      if (reset) {
        const res = await requestReset(email.trim());
        resetStep = 'confirm';
        success = res.message;
      } else {
        await authenticate(mode, {
          email: email.trim(),
          password,
          ...(register ? { name: name.trim() } : {})
        });
        success = 'Signed in. Opening your workspace…';
        await goto('/dashboard');
      }
    } catch (e) {
      error = message(e);
    } finally {
      busy = false;
    }
  }
</script>

<main>
  <Brand />
  <div class={['card auth', { paired: !!demo || !!demoError || loading }]}>
    <section>
      <h1>{register ? 'Create your account' : reset ? 'Forgot password?' : 'Welcome back'}</h1>
      <p>
        {register
          ? 'Start turning requests into clear briefs.'
          : reset
            ? 'Check whether email recovery is available for your account.'
            : 'Sign in to your BriefReady workspace.'}
      </p>
      <form
        class="stack"
        onsubmit={(e) => {
          e.preventDefault();
          void submit();
        }}
        novalidate
      >
        {#if register}<label
            >Full name<input
              bind:value={name}
              maxlength="100"
              autocomplete="name"
              placeholder="Alex Morgan"
              required
            /></label
          >{/if}
        <label
          >Email address<input
            type="email"
            bind:value={email}
            autocomplete="email"
            placeholder="you@company.com"
            disabled={reset && resetStep !== 'request'}
            required
          /></label
        >
        {#if reset && resetStep === 'confirm'}
          <label
            >Verification code<input
              type="text"
              inputmode="numeric"
              bind:value={otp}
              maxlength="12"
              autocomplete="one-time-code"
              placeholder="6-digit code"
              required
            /></label
          >
          <div>
            <label for="new-password">New password</label>
            <div class="password">
              <input
                id="new-password"
                type={visible ? 'text' : 'password'}
                bind:value={password}
                maxlength="128"
                required
                autocomplete="new-password"
              />
              <button
                type="button"
                class="icon"
                aria-label={visible ? 'Hide password' : 'Show password'}
                onclick={() => (visible = !visible)}
                >{#if visible}<EyeOff size={18} />{:else}<Eye size={18} />{/if}</button
              >
            </div>
            <small>Use at least 10 characters.</small>
          </div>
        {/if}
        {#if !reset}<div>
            <div class="between">
              <label for="password">Password</label>{#if !register}<a
                  class="link"
                  href="/forgot-password">Forgot password?</a
                >{/if}
            </div>
            <div class="password">
              <input
                id="password"
                type={visible ? 'text' : 'password'}
                bind:value={password}
                maxlength="128"
                required
                autocomplete={register ? 'new-password' : 'current-password'}
              />
              <button
                type="button"
                class="icon"
                aria-label={visible ? 'Hide password' : 'Show password'}
                onclick={() => (visible = !visible)}
                >{#if visible}<EyeOff size={18} />{:else}<Eye size={18} />{/if}</button
              >
            </div>
            {#if register}<small>Use at least 10 characters.</small>{/if}
          </div>{/if}
        {#if error && !tryingDemo}<div class="error" role="alert">{error}</div>{/if}
        {#if success && !tryingDemo}<div class="notice" role="status">{success}</div>{/if}
        {#if !(reset && resetStep === 'done')}
          <button disabled={busy} class="btn primary"
            >{#if busy && !tryingDemo}<LoaderCircle class="spin" size={18} />Please wait…{:else}{register
                ? 'Create account'
                : reset
                  ? resetStep === 'confirm'
                    ? 'Reset password'
                    : 'Request reset code'
                  : 'Sign in'}<ArrowRight size={17} />{/if}</button
          >
        {/if}
        {#if reset && resetStep === 'confirm'}
          <button
            type="button"
            class="link self-center"
            disabled={busy}
            onclick={() => {
              resetStep = 'request';
              otp = password = error = success = '';
            }}>Use a different email</button
          >
        {/if}
      </form>
      <div class="small text-center mt-6">
        {register
          ? 'Already have an account?'
          : reset
            ? 'Remembered your password?'
            : 'New to BriefReady?'}
        <a class="link" href={register || reset ? '/login' : '/register'}
          >{register || reset ? 'Sign in' : 'Create account'}</a
        >
      </div>
    </section>
    {#if demo || demoError || loading}
      <aside aria-labelledby="demo-heading" aria-busy={loading}>
        <div class="row">
          <span class="folder"><FolderOpen size={22} /></span>
          <h2 id="demo-heading">Demo Account</h2>
        </div>
        {#if loading}
          <p role="status">Loading demo credentials…</p>
        {:else if demoError}
          <p role="alert">{demoError}</p>
          <button class="btn" onclick={loadDemo}>Retry</button>
        {:else if demo}
          <p>
            Explore a sample brief, edit requirements and save changes in your own temporary workspace.
          </p>
          <div class="credentials">
            {#each ['email', 'password'] as const as key}
              <div class="credential">
                <dl>
                  <dt>{key === 'email' ? 'Email' : 'Password'}</dt>
                  <dd>{demo[key]}</dd>
                </dl>
                <Copy text={demo[key]} label={key === 'email' ? 'Copy Email' : 'Copy Password'} />
              </div>
            {/each}
          </div>
          {#if tryingDemo && error}<div class="error" role="alert">{error}</div>{/if}
          {#if tryingDemo && success}<div class="notice" role="status">{success}</div>{/if}
          <button class="btn dark" disabled={busy} onclick={() => submit(true)}>
            {#if busy && tryingDemo}<LoaderCircle class="spin" size={18} />Opening demo…{:else}Login with
              Demo Account <ArrowRight size={17} />{/if}
          </button>
          <small>Sample data only. Edits expire after two hours or when you sign out.</small>
        {/if}
      </aside>
    {/if}
  </div>
  <small>Clarify Before You Create.</small>
</main>

<style>
  main {
    display: flex;
    min-height: 100dvh;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    padding: 36px 18px;
    gap: 28px;
    background: linear-gradient(#edf8f7, #f8fafc);
  }
  .auth {
    width: min(100%, 445px);
    box-shadow: 0 12px 48px #132f490d;
    overflow: hidden;
  }
  .paired {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    width: min(100%, 930px);
  }
  section,
  aside {
    padding: clamp(22px, 4vw, 40px);
    min-width: 0;
  }
  aside {
    display: flex;
    flex-direction: column;
    justify-content: center;
    background: #eef9f7;
    border-left: 1px solid #d5e9e7;
  }
  .folder {
    display: grid;
    place-items: center;
    width: 40px;
    height: 40px;
    color: #07696d;
    border-radius: 11px;
    background: #d2efeb;
  }
  aside h2 {
    font-size: 24px;
  }
  aside p {
    margin: 14px 0 20px;
    color: #435e67;
  }
  .credentials {
    border-block: 1px solid #cbdfde;
    margin-bottom: 24px;
  }
  .credential {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 6px;
    padding: 12px 0;
  }
  .credential + .credential {
    border-top: 1px solid #d9eae8;
  }
  .credential :global(.btn) {
    min-width: 124px;
    font-size: 13px;
    padding: 8px 10px;
  }
  dt {
    font-size: 13px;
    color: #43626c;
  }
  dd {
    font-weight: 600;
    font-size: 14px;
    overflow-wrap: anywhere;
  }
  aside small {
    margin-top: 14px;
    text-align: center;
  }
  aside .error,
  aside .notice {
    margin-bottom: 12px;
  }
  @media (max-width: 810px) {
    main {
      padding: 24px 12px;
      gap: 20px;
    }
    .paired {
      grid-template-columns: minmax(0, 1fr);
      width: min(100%, 465px);
    }
    aside {
      border-left: 0;
      border-top: 1px solid #d5e9e7;
    }
  }
  @media (max-width: 380px) {
    section,
    aside {
      padding: 18px;
    }
    .credential :global(.btn) {
      min-width: 0;
    }
  }
  h1 {
    font-size: 29px;
  }
  p {
    margin: 8px 0 26px;
  }
  .password {
    position: relative;
    margin-top: 6px;
  }
  .password input {
    padding-right: 48px;
  }
  .password button {
    position: absolute;
    right: 4px;
    top: 4px;
    color: var(--gray);
  }
  .btn {
    min-height: 46px;
  }
</style>
