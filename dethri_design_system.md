---
name: "DeThri Design System"
description: "Mobile-first fintech savings design system pairing deep forest green (#0A3D2C) and warm gold (#FFC107) for trust, clarity, and steady wealth growth."
---

## Overview

DeThri ("Save smart. Grow steady.") is a mobile-first, Cowrywise-style savings platform built for everyday savers who want structured plans, daily interest transparency, and human-verified security. The interface feels like a modern Nigerian mobile banking app (Opay / PalmPay clarity with Cowrywise calm): confident, approachable, and scannable at a glance.

The visual language is **Modern Fintech Minimalism**—crisp white and soft-stone cards (`rounded-2xl`) resting on a warm off-white canvas, anchored by a signature **Dark Green** (`#0A3D2C`) hero balance card and **Gold** (`#FFC107`) accents for premium milestones, KYC status, and primary growth cues.

## Colors

The palette preserves DeThri's two brand anchors—`dark-green` (`#0A3D2C`) for trust and financial stability, and `gold` (`#FFC107`) for reward, interest, and premium highlights—alongside contrast-verified light and dark semantic surface roles.

- **Brand Anchors (`dark-green`, `gold`):** Used for the flagship balance card, primary CTAs, active navigation indicators, and verified/interest badges.
- **Surfaces:** Soft neutral off-white (`#F9FAF6`) canvas with pure white (`#FFFFFF`) elevated cards so financial figures and progress bars stand out without visual noise.
- **Semantic Status:** Forest `success` for credited deposits and daily interest, amber `warning` for pending KYC or manual transfer confirmation, and `error` for rejected verifications or blocked withdrawals.

```yaml
colors:
  dark-green: "#0A3D2C"
  on-dark-green: "#FFFFFF"
  gold: "#FFC107"
  on-gold: "#1A1C1A"
  gold-tint: "#FFEFD4"
  on-gold-tint: "#3F2E00"
  light:
    primary: "#0A3D2C"
    on-primary: "#FFFFFF"
    primary-container: "#002619"
    on-primary-container: "#BBEED5"
    secondary: "#785900"
    on-secondary: "#FFFFFF"
    secondary-container: "#FFDF9E"
    on-secondary-container: "#261A00"
    background: "#F9FAF6"
    on-background: "#1A1C1A"
    surface: "#F9FAF6"
    surface-container-lowest: "#FFFFFF"
    surface-container-low: "#F3F4F1"
    surface-container: "#EDEEEB"
    surface-container-high: "#E7E8E5"
    surface-container-highest: "#E2E3E0"
    on-surface: "#1A1C1A"
    on-surface-variant: "#414944"
    outline: "#717974"
    outline-variant: "#DCE5DE"
    success: "#006D30"
    on-success: "#FFFFFF"
    success-container: "#C5FFCA"
    on-success-container: "#00210A"
    warning: "#785900"
    on-warning: "#FFFFFF"
    warning-container: "#FFEFD4"
    on-warning-container: "#261A00"
    error: "#BA1A1A"
    on-error: "#FFFFFF"
    error-container: "#FFDAD6"
    on-error-container: "#410002"
  dark:
    primary: "#A0D1B9"
    on-primary: "#033827"
    primary-container: "#0A3D2C"
    on-primary-container: "#BBEED5"
    secondary: "#FFDF9E"
    on-secondary: "#3F2E00"
    secondary-container: "#5B4300"
    on-secondary-container: "#FFEFD4"
    background: "#111412"
    on-background: "#E2E3E0"
    surface: "#111412"
    surface-container-lowest: "#0C0F0D"
    surface-container-low: "#1A1C1A"
    surface-container: "#1E201E"
    surface-container-high: "#282B29"
    surface-container-highest: "#333533"
    on-surface: "#E2E3E0"
    on-surface-variant: "#C0C9C2"
    outline: "#8A938D"
    outline-variant: "#414944"
    success: "#79DB8D"
    on-success: "#003916"
    success-container: "#005323"
    on-success-container: "#95F8A7"
    warning: "#FABD00"
    on-warning: "#261A00"
    warning-container: "#5B4300"
    on-warning-container: "#FFEFD4"
    error: "#FFB4AB"
    on-error: "#690005"
    error-container: "#93000A"
    on-error-container: "#FFDAD6"
```

## Typography

DeThri pairs **Poppins** for friendly, confident headings and balance figures with **Inter** for crisp UI labels, transaction rows, and form inputs, plus **JetBrains Mono** for registration numbers (`DTH-2026-0001`) and bank account references. Every currency figure and percentage uses `tabular-nums` so balances and daily interest align cleanly.

```yaml
typography:
  display-lg:
    fontFamily: "Poppins"
    fontSize: 40px
    fontWeight: 700
    lineHeight: 48px
    letterSpacing: -0.5px
  display-lg-mobile:
    fontFamily: "Poppins"
    fontSize: 32px
    fontWeight: 700
    lineHeight: 40px
    letterSpacing: -0.4px
  headline-lg:
    fontFamily: "Poppins"
    fontSize: 28px
    fontWeight: 600
    lineHeight: 36px
    letterSpacing: -0.25px
  headline-md:
    fontFamily: "Poppins"
    fontSize: 22px
    fontWeight: 600
    lineHeight: 28px
    letterSpacing: -0.15px
  title-lg:
    fontFamily: "Poppins"
    fontSize: 18px
    fontWeight: 600
    lineHeight: 24px
    letterSpacing: 0px
  title-md:
    fontFamily: "Inter"
    fontSize: 16px
    fontWeight: 600
    lineHeight: 22px
    letterSpacing: 0px
  body-lg:
    fontFamily: "Inter"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 24px
    letterSpacing: 0px
  body-md:
    fontFamily: "Inter"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 20px
    letterSpacing: 0px
  body-sm:
    fontFamily: "Inter"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 16px
    letterSpacing: 0.1px
  label-lg:
    fontFamily: "Inter"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0.1px
  label-md:
    fontFamily: "Inter"
    fontSize: 12px
    fontWeight: 600
    lineHeight: 16px
    letterSpacing: 0.2px
  label-sm:
    fontFamily: "Inter"
    fontSize: 11px
    fontWeight: 600
    lineHeight: 14px
    letterSpacing: 0.3px
  mono-md:
    fontFamily: "JetBrains Mono"
    fontSize: 13px
    fontWeight: 500
    lineHeight: 18px
    letterSpacing: 0.2px
```

## Layout & Spacing

Mobile-first single-column layout (`390px` mobile frame, centered `max-w-[480px]` container on desktop) modeled after modern mobile banking apps. A strict 4px/8px spacing rhythm keeps cards breathable while fitting balance summary, quick actions, active plans, and recent transactions without crowding.

- **Page Padding:** `16px` horizontal gutters on mobile, `20px` section gaps.
- **Bottom Navigation Clearance:** Fixed bottom navigation bar (`72px` height) requires `88px` bottom padding on `<main>` so the last transaction row is never obscured.

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 12px
  gutter-lg: 16px
  gutter-xl: 24px
  section: 28px
  page-margin: 16px
```

## Elevation & Depth

Cards rely on clean tonal separation (`surface-container-lowest` `#FFFFFF` over `surface` `#F9FAF6`) paired with soft ambient banking-app shadows (`0 4px 16px rgba(10, 61, 44, 0.06)`) and subtle `1px` `outline-variant` borders on secondary list containers. The hero balance card uses solid `dark-green` (`#0A3D2C`) with a subtle deeper `primary-container` tonal accent—no glassmorphism or neon glows.

## Shapes

Generous banking-app curves (`rounded-2xl` / `16px` on primary cards, `rounded-xl` / `12px` on quick-action tiles and inputs, `rounded-full` on KYC status pills and avatars). Inner elements inside padded cards step down in radius (`16px` card → `12px` inner tile).

```yaml
rounded:
  sm: 8px
  DEFAULT: 12px
  md: 12px
  lg: 16px
  xl: 20px
  2xl: 24px
  full: 9999px
```

## Motion & Micro-interaction

Interactions feel immediate and trustworthy: button presses and quick-action taps respond in `120ms`, progress bars ease smoothly on load, and bottom sheets or modals enter with a `240ms` deceleration curve.

```yaml
motion:
  state-change:
    duration: 120ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 240ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  surface-exit:
    duration: 160ms
    delay: 0ms
    timingFunction: cubic-bezier(0.3, 0, 1, 1)
```

## Voice & Content Strategy

- **Tone of voice:** Warm, clear, and reassuring—never hype-y or vague. Speak directly about Naira amounts, daily interest rates, and exact verification steps ("Your transfer is awaiting admin confirmation" rather than "Something is processing").
- **Capitalisation:** Sentence case for greetings, helper text, and transaction descriptions; Title Case for plan names (`Regular Savings`, `Locked Savings`) and navigation labels (`Home`, `Plans`, `Save`, `History`, `Profile`).
- **Numbers & Currency:** Always format Naira with the `₦` symbol and comma separators (`₦150,000`, `+₦27.40`), paired with `tabular-nums`. Registration numbers always follow `DTH-YYYY-NNNN` (`DTH-2026-0001`).
- **Action Labels:** Specific verb-first labels (`Save Now`, `Withdraw Funds`, `Add Plan`, `Copy Reg No`).

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Badge** → `@components/badge.html` — `badge-numeric`, `badge-dot`
- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Typography** → `@components/typography.html` — `typography-display`, `typography-body`, `typography-label`


## Technology
Django
Python
Tailwind css
Html
Javascript
Github
Git
Docker
HTMX
Google cloud run for immediate deployment

## front-end
Responsive design
modern and user-friendly interface
easy navigation
clear and concise 


