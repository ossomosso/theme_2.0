# Christmas 2026

Active from 1 December through 23 December inclusive, Europe/Madrid. Native discount and storefront messaging expire at 2026-12-23T23:00:00Z (00:00 on 24 December in Madrid).

20% off all eligible lamp and vase lines when their combined quantity is at least two, including identical products and portable lamps. Bulb upgrades are neither discounted nor counted towards the threshold. Discounts cannot combine with order, product or shipping discounts. Product prices and compare-at prices stay unchanged; no conditional saving is advertised as an unconditional sale price.

The native automatic discount ID and eligible product IDs are in christmas-2026.json. The theme checkbox Christmas · Navidad controls the presentation; its end date must match the native discount end date. Visible copy uses Spanish/English translation files, and the existing hero, announcement, galleries and cart summary are reused.

To end early: deactivate the native discount in Shopify > Discounts and turn christmas_enabled off. No Git branch reversal is needed. The time gate automatically hides campaign messaging after the configured end date. Newly added products require updating both the native eligibility list and the eligibility snippet.

Verification: tests/integration/christmas-cart.py uses a separate cookie jar, places no order, and clears its test cart.

Verified live on 2026-12-01 through the store WebMCP cart tools:
- One Tulipa (€55) plus bulb upgrade (€10): €65, no campaign discount.
- Two Tulipas plus bulb upgrade: €98 (€88 + €10); upgrade stays full price.
- Brisa Portable (€79) plus Organic vase (€45): €99.20 (€63.20 + €36).
- Removing the vase restores the portable lamp to €79.
- Test browser cart restored to empty; no order placed.
- Spanish/English banners and hero verified; mobile home, collection and portable PDP have no horizontal overflow.

The standalone Ajax test runner was blocked by HTTP 429; the live cart checks above were performed through WebMCP instead. Non-combination is configured on the native discount; applying a competing code was not exercised end to end.
