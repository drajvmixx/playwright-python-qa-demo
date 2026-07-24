# Bug Report — QA Test App

**Application under test:** https://qa-takehome-app.onrender.com/index.html
**Build:** static client-side app (no backend); all state in `localStorage`
**Method:** black-box exploratory testing, confirmed against the publicly served
`index.html` / `app.js` source. Line references point to that source.
**Date:** 2026-07-23

Ten defects found. Six have an automated evidence test in
`tests/test_known_defects.py` (asserting the *correct* behaviour, marked
`xfail(strict=True)` and tagged with the bug ID). The remaining four are
documented only — a deliberate scope choice noted per bug.

## Severity summary

| ID | Title | Severity | Automated |
|----|-------|----------|-----------|
| [BUG-02](#bug-02--edit-saves-to-the-wrong-product-off-by-one) | Edit saves to the wrong product (off-by-one) — silent data corruption | **Critical** | ✅ |
| [BUG-01](#bug-01--login-succeeds-with-an-empty-credential-field) | Login succeeds with an empty credential field | High | ✅ |
| [BUG-03](#bug-03--delete-confirms-but-never-removes-the-product) | Delete confirms but never removes the product | High | ✅ |
| [BUG-08](#bug-08--stored-xss-via-unescaped-innerhtml) | Stored XSS via unescaped `innerHTML` | High | ✅ |
| [BUG-10](#bug-10--logout-silently-destroys-all-user-added-inventory) | Logout silently destroys all user-added inventory | High | ❌ (documented) |
| [BUG-04](#bug-04--no-product-form-validation-negative-empty-nan) | No product-form validation (negative price, empty fields → `$NaN`) | Medium | ✅ |
| [BUG-05](#bug-05--product-search-is-case-sensitive) | Product search is case-sensitive | Medium | ✅ |
| [BUG-09](#bug-09--authentication-is-a-client-side-localstorage-flag) | Authentication is a client-side `localStorage` flag | Medium | ❌ (documented) |
| [BUG-06](#bug-06--all-categories-does-not-clear-the-active-search) | "All Categories" does not clear the active search | Low | ❌ (documented) |
| [BUG-07](#bug-07--duplicate-data-testid-on-edit-buttons) | Duplicate `data-testid` on two Edit buttons | Low | ❌ (documented) |

---

### BUG-02 — Edit saves to the wrong product (off-by-one)

**Severity:** Critical · **Evidence test:** `test_edit_updates_only_the_target_product`

**Steps to reproduce**
1. Log in and open the dashboard.
2. Click **Edit** on "Wireless Mouse" (the first product).
3. Change any field and click **Save**.

**Expected:** "Wireless Mouse" is updated; every other product is untouched.
**Actual:** "Wireless Mouse" is left unchanged, and the *next* product
("Cotton T-Shirt") is silently overwritten with the edited values. The
inventory now holds two cards with the same `id`.

**Root cause:** `app.js:139` writes to `products[index + 1]` instead of
`products[index]`.

**Impact:** Silent corruption of a record the user never touched, plus duplicate
IDs that break any downstream keying. This is the worst kind of data bug — no
error, wrong data persisted. Highest priority.

---

### BUG-01 — Login succeeds with an empty credential field

**Severity:** High · **Evidence test:** `test_login_with_empty_credentials_is_rejected`

**Steps to reproduce**
1. Open the login page.
2. Leave email and/or password empty and click **Login**.

**Expected:** A validation error; the user stays on the login page.
**Actual:** The user is authenticated and redirected to the dashboard.

**Root cause:** `index.html:38-41` — the empty-field branch sets
`isLoggedIn` and redirects instead of blocking. (Non-empty *wrong* credentials
are correctly rejected at `index.html:45-46`, so the flaw is specifically the
empty case.)

**Impact:** Authentication can be bypassed with no credentials at all.

---

### BUG-03 — Delete confirms but never removes the product

**Severity:** High · **Evidence test:** `test_deleted_product_is_removed_from_inventory`

**Steps to reproduce**
1. On the dashboard, click **Delete** on any product.
2. Accept the confirmation dialog.

**Expected:** The product is removed from the list and from storage.
**Actual:** The dialog appears and is accepted, but the product remains.

**Root cause:** `app.js:157` calls `products.filter(...)` but discards the
result instead of reassigning `products`.

**Impact:** A core CRUD operation is completely non-functional; users cannot
remove inventory.

---

### BUG-08 — Stored XSS via unescaped `innerHTML`

**Severity:** High · **Evidence test:** `test_product_name_renders_as_text_not_markup`

**Steps to reproduce**
1. Add a product whose **Name** is `<img src=x onerror="alert(1)">`.
2. Observe the product grid re-render.

**Expected:** The name is displayed as literal text.
**Actual:** The markup is parsed and the `onerror` handler executes.

**Root cause:** `app.js:45-55` builds each card with `card.innerHTML` and
interpolates `product.name` / `product.description` without escaping.

**Impact:** Stored cross-site scripting. Because products persist in
`localStorage`, the payload re-fires on every dashboard load. The evidence test
proves execution by asserting an injected flag (`window.__xss_executed`) never
becomes true.

---

### BUG-10 — Logout silently destroys all user-added inventory

**Severity:** High · **Status:** documented (not automated — destructive, and
requires reasoning about the reseed to explain; called out here instead)

**Steps to reproduce**
1. Add a new product.
2. Click **Logout**, then log back in.

**Expected:** Logout ends the session only; inventory is preserved.
**Actual:** Logout deletes the entire product list. On next login the app
reseeds the 8 original demo products, so the loss is *masked* — the user sees a
full-looking list and no error, but their additions are gone for good.

**Root cause:** `app.js:26-27` calls `localStorage.removeItem('products')` on
logout; `app.js:10` reseeds when storage is empty.

**Impact:** Permanent, silent data loss disguised as normal state. Rated High
rather than Low precisely because the reseed hides it.

---

### BUG-04 — No product-form validation (negative, empty, NaN)

**Severity:** Medium · **Evidence test:** `test_negative_price_is_rejected`

**Steps to reproduce**
1. Open **Add Product**.
2a. Enter a negative price (e.g. `-10`) and save → a card shows `$-10.00`.
2b. Or leave price/stock blank and save → the card renders `$NaN` / `Stock: NaN`.

**Expected:** The form rejects negative prices and required-but-empty fields.
**Actual:** All of the above are accepted and rendered.

**Root cause:** `app.js` submit handler (around `:128`) performs no validation;
`parseFloat('')` / `parseInt('')` yield `NaN`, rendered at `:48,50`.

**Impact:** Invalid data enters the inventory. The evidence test targets the
negative-price case; the `$NaN` case is the strongest visual symptom.

---

### BUG-05 — Product search is case-sensitive

**Severity:** Medium · **Evidence test:** `test_search_is_case_insensitive`

**Steps to reproduce**
1. In the search box, type `WIRELESS`.

**Expected:** "Wireless Mouse" matches (search should be case-insensitive).
**Actual:** Zero results.

**Root cause:** `app.js:66-67` filters with `.includes(searchTerm)` and never
normalises case.

**Impact:** Users miss products unless casing matches exactly.
*Test note:* the probe must be `WIRELESS` (upper-case). A lower-case probe such
as `wireless` matches the *description* text and would hide the bug.

---

### BUG-09 — Authentication is a client-side `localStorage` flag

**Severity:** Medium · **Status:** documented (the automation *relies* on this
to bypass login for feature tests — see README — so it is demonstrated, not
separately asserted)

**Steps to reproduce**
1. Without logging in, run `localStorage.setItem('isLoggedIn','true')` in the
   console and navigate to `dashboard.html`.

**Expected:** Protected pages require a server-validated session.
**Actual:** The dashboard loads; the only gate is a client-writable flag
(`app.js:2`).

**Impact:** Trivial auth bypass. (Inherent to a backend-less demo, but worth
recording.)

---

### BUG-06 — "All Categories" does not clear the active search

**Severity:** Low · **Status:** documented

**Steps to reproduce**
1. Type a search term, pick a category, then switch back to **All Categories**.

**Expected:** Resetting to All Categories shows all products.
**Actual:** The stale search term keeps filtering the list.

**Root cause:** `app.js:82-95` re-applies the search term and never clears the
input on reset.

**Impact:** Confusing filter state; low severity (recoverable by clearing
search).

---

### BUG-07 — Duplicate `data-testid` on Edit buttons

**Severity:** Low (testability) · **Status:** documented

**Observation:** Products with `id` 3 and 4 both render
`data-testid="edit-button"` (`app.js:42`). A locator on that testid matches two
elements and raises a strict-mode error.

**Impact:** Breaks the stable-selector contract for automation. Handled in this
suite by resolving cards by name and scoping the Edit/Delete buttons within the
card (see `DashboardPage.card_by_name`).
