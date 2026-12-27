import { test, expect } from '@playwright/test'

const csv = text => ({ name: 'bank.csv', mimeType: 'text/csv', buffer: Buffer.from(text) })
const row = (page, text) => page.getByRole('row').filter({ hasText: text })

test('review, correct and save, then the merchant is recognised next time', async ({ page }) => {
  const errors = []
  page.on('pageerror', e => errors.push(e.message))
  await page.goto('/')
  await page.locator('input[type=file]').setInputFiles(csv(
    'description,amount,date\n' +
    'BLUE TOKAI #11,5.00,2026-07-01\n' +
    'BLUE TOKAI #12,6.00,2026-07-02\n' +
    '"QWXV, ZZK",7.00,2026-07-03\n' +
    'STARBUCKS #4521,8.00,2026-07-04\n' +
    'SALARY DEPOSIT,5000.00,2026-07-05\n'
  ))
  await expect(page.getByText('Transactions (5)')).toBeVisible()
  await expect(row(page, 'QWXV, ZZK')).toContainText('$7.00')

  await page.getByRole('button', { name: /Needs review/ }).click()
  await expect(row(page, 'STARBUCKS')).toHaveCount(0)
  await expect(row(page, 'QWXV, ZZK')).toBeVisible()
  await page.getByRole('button', { name: 'All' }).click()

  await page.getByLabel('Category for BLUE TOKAI #11').selectOption('Food')

  // Adding a row must not move the unsaved edit to another transaction
  await page.getByRole('button', { name: 'Manual Entry' }).click()
  await page.getByLabel('Transaction description').fill('NETFLIX.COM')
  await page.getByRole('button', { name: 'Categorize', exact: true }).click()
  await expect(page.getByText('Transactions (6)')).toBeVisible()
  await expect(row(page, 'BLUE TOKAI #11')).toContainText('Not saved yet')
  await expect(row(page, 'NETFLIX.COM')).not.toContainText('Not saved yet')

  await page.getByRole('button', { name: 'Save and learn (1)' }).click()
  await expect(page.getByRole('status')).toHaveText('Saved. 1 merchant learned, 1 more transaction updated.')
  await expect(page.getByLabel('Category for BLUE TOKAI #12')).toHaveValue('Food')

  await page.reload()
  await page.getByRole('button', { name: 'Manual Entry' }).click()
  await page.getByLabel('Transaction description').fill('blue tokai #900')
  await page.getByRole('button', { name: 'Categorize', exact: true }).click()
  await expect(page.getByText('Learned from you')).toBeVisible()

  await page.getByText('Learned merchants (1)').click()
  await page.getByRole('button', { name: 'Remove BLUE TOKAI' }).click()
  await expect(page.getByText(/Learned merchants/)).toHaveCount(0)
  expect(errors).toEqual([])
})

test('a conflict keeps the edits and explains the problem', async ({ page }) => {
  await page.goto('/')
  await page.locator('input[type=file]').setInputFiles(csv('description\nNEW SHOP #1\nNEW SHOP #2\n'))
  await page.getByLabel('Category for NEW SHOP #1').selectOption('Food')
  await page.getByLabel('Category for NEW SHOP #2').selectOption('Rent')
  await page.getByRole('button', { name: 'Save and learn (2)' }).click()
  await expect(page.getByRole('alert')).toContainText('NEW SHOP was given two different categories')
  await expect(page.getByRole('button', { name: 'Save and learn (2)' })).toBeVisible()
})
