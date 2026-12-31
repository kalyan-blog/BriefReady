import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/svelte';
import Badge from '#lib/components/common/Badge.svelte';
import Copy from '#lib/components/common/Copy.svelte';
import AuthForm from '#lib/components/common/AuthForm.svelte';
import Analyze from './routes/(workspace)/analyze/+page.svelte';
import { authenticate, confirmReset, demoLogin, requestReset } from '#lib/api/auth.ts';
import { analyze } from '#lib/api/analysis.ts';
import { ApiError } from '#lib/api/client.ts';
vi.mock('$app/env/public', () => ({ PUBLIC_API_BASE_URL: 'http://localhost:8000/api/v1' }));
vi.mock('$app/navigation', () => ({ goto: vi.fn(), beforeNavigate: vi.fn() }));
vi.mock('#lib/api/auth.ts', () => ({
  authenticate: vi.fn(),
  demoLogin: vi.fn(async () => null),
  requestReset: vi.fn(),
  confirmReset: vi.fn()
}));
vi.mock('#lib/api/analysis.ts', () => ({
  analyze: vi.fn(),
  limits: async () => ({ max_request_length: 15000 })
}));
afterEach(() => {
  cleanup();
  vi.clearAllMocks();
});
describe('review controls', () => {
  it.each(['CONFIRMED', 'UNCLEAR', 'MISSING'] as const)('labels %s and manual edits', (status) => {
    render(Badge, { status, edited: true });
    expect(screen.getByText(new RegExp(status, 'i'))).toBeInTheDocument();
    expect(screen.getByText('User edited')).toBeInTheDocument();
  });
  it('copies a checklist and confirms success', async () => {
    const writeText = vi.fn().mockResolvedValue(undefined);
    Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText } });
    render(Copy, { text: '[ ] Menu', label: 'Copy checklist' });
    await fireEvent.click(screen.getByRole('button'));
    expect(writeText).toHaveBeenCalledWith('[ ] Menu');
    expect(await screen.findByText('Copied')).toBeInTheDocument();
  });
});
describe('authentication', () => {
  it('loads public demo details, fills the standard form and handles a declined login', async () => {
    const demo = { email: 'visitor@example.com', password: crypto.randomUUID() };
    vi.mocked(demoLogin).mockResolvedValueOnce(demo);
    vi.mocked(authenticate).mockRejectedValueOnce(new ApiError(503, 'Demo unavailable'));
    render(AuthForm, { mode: 'login' });
    await fireEvent.click(await screen.findByRole('button', { name: 'Login with Demo Account' }));
    expect(screen.getByLabelText('Email address')).toHaveValue(demo.email);
    expect(screen.getByLabelText('Password')).toHaveValue(demo.password);
    expect(authenticate).toHaveBeenCalledWith('login', demo);
    expect(await screen.findByRole('alert')).toHaveTextContent('Demo unavailable');
  });
  it('validates before registration', async () => {
    render(AuthForm, { mode: 'register' });
    await fireEvent.click(screen.getByText('Create account'));
    expect(screen.getByRole('alert')).toHaveTextContent('Enter your name');
    expect(authenticate).not.toHaveBeenCalled();
  });
  it('displays server errors on login', async () => {
    vi.mocked(authenticate).mockRejectedValueOnce(new ApiError(401, 'Invalid credentials'));
    render(AuthForm, { mode: 'login' });
    await fireEvent.input(screen.getByLabelText('Email address'), {
      target: { value: 'user@example.com' }
    });
    await fireEvent.input(screen.getByLabelText('Password'), { target: { value: 'example' } });
    await fireEvent.click(screen.getByText('Sign in'));
    expect(await screen.findByRole('alert')).toHaveTextContent('Invalid credentials');
  });
  it('supports two-step OTP password reset and surfaces 501 when unconfigured', async () => {
    vi.mocked(requestReset).mockRejectedValueOnce(
      new ApiError(501, 'Password reset email is not configured.')
    );
    render(AuthForm, { mode: 'forgot-password' });
    await fireEvent.input(screen.getByLabelText('Email address'), {
      target: { value: 'user@example.com' }
    });
    await fireEvent.click(screen.getByRole('button', { name: 'Request reset code' }));
    expect(await screen.findByRole('alert')).toHaveTextContent('not configured');
    vi.mocked(requestReset).mockResolvedValueOnce({
      message: 'Code sent via shared SMTP.',
      method: 'email_otp',
      delivery: 'shared_smtp'
    });
    vi.mocked(confirmReset).mockResolvedValueOnce(undefined);
    await fireEvent.click(screen.getByRole('button', { name: 'Request reset code' }));
    expect(await screen.findByRole('status')).toHaveTextContent('Code sent');
    await fireEvent.input(screen.getByLabelText('Verification code'), {
      target: { value: '123456' }
    });
    await fireEvent.input(screen.getByLabelText('New password'), {
      target: { value: 'NewStrongPass123!' }
    });
    await fireEvent.click(screen.getByRole('button', { name: 'Reset password' }));
    expect(confirmReset).toHaveBeenCalledWith('user@example.com', '123456', 'NewStrongPass123!');
    expect(await screen.findByRole('status')).toHaveTextContent('Password updated');
  });
});
describe('analysis', () => {
  it('guards both limits, shows real pending state and recovers from failure', async () => {
    render(Analyze);
    const submit = screen.getByText('Analyze request'),
      textarea = screen.getByRole('textbox');
    expect(submit).toBeDisabled();
    await fireEvent.input(textarea, { target: { value: 'a'.repeat(15001) } });
    expect(submit).toBeDisabled();
    await fireEvent.click(screen.getByText('Load example'));
    expect(submit).toBeEnabled();
    let fail!: (e: Error) => void;
    vi.mocked(analyze).mockReturnValueOnce(
      new Promise((_, reject) => {
        fail = reject;
      })
    );
    await fireEvent.click(submit);
    expect(screen.getByText('Analysis in progress')).toBeInTheDocument();
    expect(submit).toBeDisabled();
    fail(new ApiError(504, 'Timed out'));
    expect(await screen.findByRole('alert')).toHaveTextContent('Timed out');
    await waitFor(() => expect(submit).toBeEnabled());
  });
});
