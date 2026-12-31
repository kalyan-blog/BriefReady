import { test, expect } from '@playwright/test';

test('demo credentials, sample review, edits, history and sign-out', async ({ page, context }) => {
  test.setTimeout(150000);
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (e) => {
    if (e.type() === 'error') errors.push(e.text());
  });
  const click = (name: string) =>
    page.getByRole('button', { name, exact: true }).first().click({ timeout: 15000 });
  const visible = (name: string) =>
    expect(page.getByText(name, { exact: true }).first()).toBeVisible({ timeout: 20000 });
  const fit = async () =>
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(
      page.viewportSize()!.width
    );
  const mobile = () => page.setViewportSize({ width: 375, height: 812 });
  const desktop = () => page.setViewportSize({ width: 1360, height: 850 });
  const confirm = async (name: string) => {
    await click(name);
    await page.getByRole('dialog').getByRole('button', { name, exact: true }).click();
  };
  await context.grantPermissions(['clipboard-read', 'clipboard-write']);
  await mobile();
  await page.goto('/login');
  await visible('Copy Password');
  await fit();
  const credentials = await page.locator('aside dd').allTextContents();
  expect(credentials).toHaveLength(2);
  for (const [i, key] of ['Email', 'Password'].entries()) {
    await click('Copy ' + key);
    await visible('Copied');
    await expect.poll(() => page.evaluate(() => navigator.clipboard.readText())).toBe(credentials[i]);
  }
  await click('Login with Demo Account');
  await expect(page.getByLabel('Email address')).toHaveValue(credentials[0]);
  await expect(page.locator('#password')).toHaveValue(credentials[1]);
  await visible('Welcome, Guest');
  await visible('Juniper Bakery website');
  await fit();
  const dashboard = process.env.VERIFY_LIVE_FEED === '1' ? await context.newPage() : null;
  if (dashboard) {
    await visible('Live updates connected');
    await dashboard.goto('/dashboard');
    await expect(dashboard.getByText('Juniper Bakery website').first()).toBeVisible({ timeout: 20000 });
    await expect(dashboard.getByText('Live updates connected')).toBeVisible({ timeout: 20000 });
    await page.bringToFront();
  }
  await page.getByRole('link', { name: 'New analysis' }).first().click();
  const sample = page.getByLabel('Sample project');
  await expect(sample).toBeEnabled();
  await sample.selectOption({ index: 0 });
  await expect(page.locator('#request')).toHaveValue(/Juniper/);
  await sample.selectOption({ index: 1 });
  await expect(page.locator('#request')).toHaveAttribute('readonly', '');
  await fit();
  await click('Build sample preview');
  await visible('Analysis preview');
  await visible('Clarification questions');
  await visible('Multiple values need reconciliation.');
  await fit();
  await click('Back to request');
  await desktop();
  await click('Build sample preview');
  await visible('Analysis preview');
  await page.getByLabel('Project title').fill('Fieldwork tickets');
  await click('Save project');
  await visible('Project saved.');
  if (dashboard)
    await expect(dashboard.getByText('Fieldwork tickets').first()).toBeVisible({ timeout: 20000 });
  await click('Edit project title');
  await page.getByLabel('Project title').fill('Fieldwork review');
  await click('Save title');
  await visible('Changes saved.');
  if (dashboard)
    await expect(dashboard.getByText('Fieldwork review').first()).toBeVisible({ timeout: 20000 });
  await page.getByLabel('Show quotes').uncheck();
  await click('Show source evidence');
  await expect(page.locator('mark')).toHaveText(/registration page/);
  await page.getByLabel('Show quotes').check();
  await page.getByLabel('Search requirements').fill('QR code');
  await expect(page.getByRole('button', { name: 'Edit requirement' })).toHaveCount(1);
  await page.getByLabel('Search requirements').clear();
  await page.getByLabel('Filter category').selectOption('Budget');
  await expect(page.getByRole('button', { name: 'Edit requirement' })).toHaveCount(2);
  await page.getByLabel('Filter category').selectOption('');
  await click('Edit requirement');
  await click('Cancel');
  await click('Edit requirement');
  await page.getByLabel('Requirement', { exact: true }).fill('Conference ticket registration');
  await page.getByLabel('Manual status override').selectOption('CONFIRMED');
  await click('Save requirement');
  await visible('User edited');
  await mobile();
  await fit();
  await click('Questions');
  await page.locator('.choice input').first().check();
  await visible('Answered');
  await click('Copy open questions');
  await visible('Copied');
  await fit();
  await click('Checklist');
  await page.locator('.choice input').first().check();
  await visible('Changes saved.');
  await click('Copy checklist');
  await visible('Copied');
  await fit();
  await click('Project brief');
  await expect(page.getByLabel('Budget', { exact: true })).toHaveValue('To be confirmed');
  await page.getByLabel('Objective').fill('Fieldwork ticketing');
  await click('Save brief');
  await visible('Brief saved.');
  await click('Copy brief');
  await visible('Copied');
  await fit();
  await confirm('Reanalyze');
  await visible('New analysis saved. Your previous version is in History.');
  await click('History');
  await page.getByLabel('Analysis version').selectOption('1');
  await visible('Saved work before the next analysis');
  await fit();
  await page.reload();
  await visible('Conference ticket registration');
  await click('Project brief');
  await expect(page.getByLabel('Objective')).toHaveValue('Fieldwork ticketing');
  await click('Requirements');
  await confirm('Delete requirement');
  await visible('Requirement removed.');
  await expect(page.getByText('Conference ticket registration', { exact: true })).toHaveCount(0);
  await page.getByRole('link', { name: 'All projects' }).click();
  await page.getByLabel('Sort projects').selectOption('name');
  await page.getByLabel('Updated since').fill('2099-01-01');
  await visible('No projects match these filters.');
  await page.getByLabel('Updated since').clear();
  await page.getByLabel('Search projects').fill('Fieldwork');
  await fit();
  await confirm('Delete project');
  await visible('No projects match these filters.');
  if (dashboard)
    await expect(dashboard.getByText('Fieldwork review').first()).toHaveCount(0, { timeout: 20000 });
  await dashboard?.close();
  await click('Navigation');
  await page.getByRole('link', { name: 'Settings', exact: true }).click();
  await visible('Profile and password changes are disabled for demo visitors.');
  await expect(page.getByLabel('Current password')).toHaveCount(0);
  await fit();
  await click('Sign out');
  await expect(page).toHaveURL(/login/);
  expect(errors).toEqual([]);
  await page.goto('/projects');
  await expect(page).toHaveURL(/login/);
});
