import { test, expect } from '@playwright/test'

test('typo query still finds the product type, and a brand facet narrows results', async ({ page }) => {
  await page.goto('/')
  await page.getByLabel('search').fill('waterproof sneekers')
  await expect(page.getByTestId('result').first()).toContainText('sneakers')
  const all = await page.getByTestId('result').count()
  const brand = page.getByLabel('brands').getByRole('button').first()
  const name = (await brand.innerText()).split(' (')[0]
  await brand.click()
  await expect(page.getByTestId('result').first()).toContainText(name)
  expect(await page.getByTestId('result').count()).toBeLessThanOrEqual(all)
})

test('no-match query shows an empty state', async ({ page }) => {
  await page.goto('/')
  await page.getByLabel('search').fill('zzzzzzzz')
  await expect(page.getByText('No results for')).toBeVisible()
})
