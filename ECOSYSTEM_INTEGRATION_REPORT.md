# iyou_help — Ecosystem Visual Integration Report

**Generated:** 2026-07-20
**Hub:** omni_social
**Color:** `blue`

---

## Current State

The iyou_help repo previously used a custom CSS system (`cyber-grit.css`) with non-standard template includes. The canonical Tailwind templates have now been generated and placed in `templates/includes/`.

### Generated Files (Canonical)

| File | Purpose |
|:---|:---|
| `templates/includes/_ecosystem_bar.html` | Top slide-down bar with 12-app switcher |
| `templates/includes/_standard_header.html` | Main header with auth state and branding |
| `templates/includes/_tailwind_safe_init.html` | Tailwind runtime initialization (prevents variable errors) |

---

## Required Integration Steps

### 1. Update `base.html` — Replace Legacy Includes

**Current (legacy):**
```html
{% include "includes/_ecosystem_bar.html" %}
{% include "includes/_standard_header.html" %}
```

**Action:** The existing includes already point to the correct path. However, you must:
1. Remove the `cyber-grit.css` stylesheet dependency
2. Add Tailwind CSS CDN (for development) or static build
3. Add the `_tailwind_safe_init.html` include before other scripts

**Updated `base.html`:**
```html
{% load static %}
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex, nofollow">
  <title>{% block title %}iyou_help{% endblock %}</title>
  
  <!-- Tailwind CSS (development CDN — replace with static build in production) -->
  <script src="https://cdn.tailwindcss.com"></script>
  
  {% include "includes/_tailwind_safe_init.html" %}
  
  {% block extra_head %}{% endblock %}
</head>
<body class="bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100 min-h-screen">
  <!-- Layer 0: Ecosystem Bar -->
  {% include "includes/_ecosystem_bar.html" %}

  <!-- Layer 1: Standard Header -->
  {% include "includes/_standard_header.html" %}

  <!-- Layer 2: Page Content -->
  <main class="pt-20 pb-8">
    {% block content %}{% endblock %}
  </main>

  <footer class="border-t border-slate-200 dark:border-slate-800 py-6 text-center text-xs text-slate-500 font-mono">
    <p>&copy; 2026 iyou_help &mdash; help.iyou.me</p>
  </footer>

  {% block extra_js %}{% endblock %}
</body>
</html>
```

---

### 2. Migrate Page Templates from `cg-*` to Tailwind Classes

The existing page templates use `cyber-grit.css` utility classes (prefixed `cg-`). These must be converted to Tailwind equivalents.

#### Migration Map

| Legacy Class | Tailwind Equivalent |
|:---|:---|
| `.cg-container` | `max-w-7xl mx-auto px-4 sm:px-6 lg:px-8` |
| `.cg-heading` | `text-2xl font-bold font-mono text-slate-900 dark:text-slate-100` |
| `.cg-heading--sm` | `text-lg font-bold font-mono text-slate-900 dark:text-slate-100` |
| `.cg-text` | `text-slate-700 dark:text-slate-300` |
| `.cg-text--muted` | `text-slate-500 dark:text-slate-400` |
| `.cg-card` | `bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-lg p-6 shadow-sm` |
| `.cg-btn` | `inline-block bg-blue-600 hover:bg-blue-500 text-white font-bold px-4 py-2 rounded transition-colors duration-150 shadow-sm` |
| `.cg-main` | `pt-20 pb-8` |
| `.cg-footer` | `border-t border-slate-200 dark:border-slate-800 py-6 text-center text-xs text-slate-500 font-mono` |

---

### 3. Migrate `index.html`

**Current:**
```html
{% extends "base/base.html" %}
{% block content %}
<div class="cg-container">
  <h1 class="cg-heading">iyou_help</h1>
  <p class="cg-text cg-text--muted">
    localized mutual aid coordination
    ...
  </p>
  {% if user.is_authenticated %}
    <div class="cg-card">
      <h2 class="cg-heading cg-heading--sm">your session</h2>
      <p class="cg-text">authenticated as <code>{{ user.username }}</code></p>
      <p class="cg-text cg-text--muted">geographic scope: <code>{{ geographic_scope }}</code></p>
    </div>
  {% else %}
    <div class="cg-card">
      <p class="cg-text">sign in to participate in mutual aid coordination.</p>
      <a href="/oidc/login/" class="cg-btn">sign in via iyou_idp</a>
    </div>
  {% endif %}
</div>
{% endblock %}
```

**Migrated:**
```html
{% extends "base/base.html" %}
{% block title %}iyou_help — mutual aid coordination{% endblock %}

{% block content %}
<div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
  <h1 class="text-2xl font-bold font-mono text-slate-900 dark:text-slate-100 mb-2">iyou_help</h1>
  <p class="text-slate-500 dark:text-slate-400 mb-6">
    localized mutual aid coordination
    {% if geographic_scope != "global" %}
      &mdash; scope: <strong class="text-blue-600 dark:text-blue-400">{{ geographic_scope }}</strong>
    {% endif %}
  </p>

  {% if user.is_authenticated %}
    <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-lg p-6 shadow-sm">
      <h2 class="text-lg font-bold font-mono text-slate-900 dark:text-slate-100 mb-4">your session</h2>
      <p class="text-slate-700 dark:text-slate-300 mb-1">authenticated as <code class="bg-slate-100 dark:bg-slate-800 px-1.5 py-0.5 rounded text-sm">{{ user.username }}</code></p>
      <p class="text-slate-500 dark:text-slate-400 text-sm">geographic scope: <code class="bg-slate-100 dark:bg-slate-800 px-1.5 py-0.5 rounded text-sm">{{ geographic_scope }}</code></p>
    </div>
  {% else %}
    <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-lg p-6 shadow-sm">
      <p class="text-slate-700 dark:text-slate-300 mb-4">sign in to participate in mutual aid coordination.</p>
      <a href="/oidc/login/" class="inline-block bg-blue-600 hover:bg-blue-500 text-white font-bold px-4 py-2 rounded transition-colors duration-150 shadow-sm">sign in via iyou_idp</a>
    </div>
  {% endif %}
</div>
{% endblock %}
```

---

### 4. Migrate `aid_list.html` and `aid_detail.html`

Apply the same pattern — replace all `cg-*` classes with Tailwind equivalents from the migration map above.

---

### 5. Remove Legacy Files

After full migration:
- Delete `static/css/cyber-grit.css`
- Remove any `static/js/` files that are no longer needed

---

## Visual Reference

### Ecosystem Bar (Blue Accent)
- Fixed position at top of viewport
- 12-app switcher bar with `SOVEREIGN MESH:` label
- Auto-hides, reveals on hover
- Current app (`help`) highlighted in white bold

### Standard Header (Blue Accent)
- `iyou_help` branding with blue accent color
- Auth state indicator (green pulse = authenticated, amber = signed out)
- Sign In / Sign Out links
- Dark mode support via `dark:` Tailwind prefix

---

## Color Assignment

| Property | Value |
|:---|:---|
| App Slug | `help` |
| Tailwind Color | `blue` |
| Hex (CSS Variable) | `#2563eb` |
| Accent Classes | `text-blue-600 dark:text-blue-400`, `bg-blue-600 hover:bg-blue-500` |

---

## Protocol Order

```
idp / wun / poly / name / hive / ride / dctech / safe / talk / clar / play / help
```

iyou_help is position 12 in the ecosystem bar.

---

## Authentication

iyou_help uses the same OIDC PKCE flow as all other satellites:
- Sign In: `{% url 'oidc_authentication_init' %}`
- Sign Out: `{% url 'oidc_logout' %}`
- No client secrets stored (public client)
- See `docs/ecosystem_shared/AUTH_FLOW_SPECIFICATION.md` for full flow details

---

## Next Steps

1. [ ] Update `base.html` with Tailwind CDN and `_tailwind_safe_init.html` include
2. [ ] Migrate `index.html` from `cg-*` classes to Tailwind
3. [ ] Migrate `aid_list.html` from `cg-*` classes to Tailwind
4. [ ] Migrate `aid_detail.html` from `cg-*` classes to Tailwind
5. [ ] Remove `cyber-grit.css` and legacy static files
6. [ ] Test dark mode toggle (add Tailwind `dark` class to `<html>` element)
7. [ ] Run `python scripts/sync_ecosystem_specs.py` from hub to sync latest specs
