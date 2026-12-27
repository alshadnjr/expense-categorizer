# Design notes

Scope: the transactions table, review list, and learned merchants panel.

## Who it is for

Someone checking a bank export. They want to fix the few wrong rows quickly and not fix the same merchant again next month.

## Rules

- Never hide doubt. Rows below the review threshold are marked "Needs review" and can be filtered.
- Accepting a correct guess takes one click. Changing it takes one dropdown.
- Nothing is learned until the user presses Save. Unsaved rows are visibly different.
- After saving, say what changed. If saving fails, keep the edits and say why.
- Anything learned can be seen and removed.
- Total and monthly charts use the same rule: income is not spending.

## Tokens (existing dark theme)

| Use | Value |
| --- | --- |
| Page / card | `gray-950` / `gray-900` with a `gray-800` border |
| Text | `gray-100`, secondary `gray-400` |
| Primary, learned | `emerald-600` fill, `emerald-400` text |
| Needs review, unsaved | `amber-300` text, `amber-700` border |
| Error | `red-400` |

Colour is never the only signal; every state also has a text label. No gradients, shadows or emojis.

## Accessibility

- Each category dropdown names its transaction. Filters use `aria-pressed`.
- Save results use `role="status"`, failures use `role="alert"`.
- The upload area works with the keyboard.

A wider visual redesign (IBM Plex, Phosphor icons) needs its own pull request and approval.
