<script lang="ts">
  import { goto } from '$app/navigation';
  import { z } from 'zod';
  import ArrowRight from '@lucide/svelte/icons/arrow-right';
  import LoaderCircle from '@lucide/svelte/icons/loader-circle';
  import Eye from '@lucide/svelte/icons/eye';
  import EyeOff from '@lucide/svelte/icons/eye-off';
  import Brand from './Brand.svelte';
  import { authenticate } from '#lib/api/auth.ts';
  import { message } from '#lib/api/client.ts';
  let { mode }: { mode: 'login' | 'register' | 'forgot-password' } = $props();
  const register = $derived(mode === 'register'),
    reset = $derived(mode === 'forgot-password');
  let name = $state(''),
    email = $state(''),
    password = $state(''),
    error = $state(''),
    busy = $state(false),
    visible = $state(false);
  async function submit(e: SubmitEvent) {
    e.preventDefault();
    if (busy) return;
    error = '';
    if (register && !name.trim()) {
      error = 'Enter your name.';
      return;
    }
    if (!z.email().safeParse(email.trim()).success) {
      error = 'Enter a valid email address.';
      return;
    }
    if (!reset && password.length < (register ? 10 : 1)) {
      error = register ? 'Use at least 10 characters for your password.' : 'Enter your password.';
      return;
    }
    busy = true;
    try {
      await authenticate(mode, {
        email: email.trim(),
        ...(!reset ? { password } : {}),
        ...(register ? { name: name.trim() } : {})
      });
      if (!reset) await goto('/dashboard');
    } catch (e) {
      error = message(e);
    } finally {
      busy = false;
    }
  }
</script>

<main>
  <Brand />
  <section class="card">
    <h1>{register ? 'Create your account' : reset ? 'Forgot password?' : 'Welcome back'}</h1>
    <p>
      {register
        ? 'Start turning requests into clear briefs.'
        : reset
          ? 'Check whether email recovery is available for your account.'
          : 'Sign in to your BriefReady workspace.'}
    </p>
    <form class="stack" onsubmit={submit} novalidate>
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
          required
        /></label
      >
      {#if !reset}<div>
          <div class="between">
            <label for="password">Password</label>{#if !register}<a class="link" href="/forgot-password"
                >Forgot password?</a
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
      {#if error}<div class="error" role="alert">{error}</div>{/if}
      <button disabled={busy} class="btn primary"
        >{#if busy}<LoaderCircle class="spin" size={18} />Please wait…{:else}{register
            ? 'Create account'
            : reset
              ? 'Request reset email'
              : 'Sign in'}<ArrowRight size={17} />{/if}</button
      >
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
  section {
    width: min(100%, 445px);
    padding: clamp(24px, 5vw, 40px);
    box-shadow: 0 12px 48px #132f490d;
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
