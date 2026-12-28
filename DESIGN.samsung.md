# AetherQuant AI — Samsung.com / One UI 7 Design System

A practical visual and interaction contract for the AetherQuant AI full website, modeled on the clarity, confidence and craft of Samsung.com and One UI 7, while remaining an original AetherQuant product. Use AetherQuant's own name, orbital mark, product language and data only; do not use Samsung wordmarks, "One UI" as user-facing product copy, Samsung Sharp Sans font files, device imagery, proprietary artwork or copied page layouts.

## 1. Product principles

- **Clarity before spectacle.** The market and its history are the focus. Decorative treatments support the data instead of competing with it.
- **Approachable, not simplistic.** Clear labels and short explanations alongside accurate, inspectable daily records. Never imply that historical data predicts future results.
- **Confident and calm.** Generous spacing, a decisive headline scale, deliberate contrast and a small number of accent colors.
- **One product, two environments.** Dark (OLED) and light (cloud) themes share structure and behavior, with separately tuned semantic colors and accessible contrast.
- **Honest by default.** Demo/live provider status, unavailable data, connectivity, delayed data and educational-only context stay visible wherever relevant. No invented prices, forecasts, financial advice or unsupported features.

## 2. Brand and visual language

AetherQuant AI is the only product identity in the interface. Keep the existing AetherQuant name and orbital mark; the mark may be drawn with the project's existing icon library. The visual tone is **precise, open, quietly optimistic and data-literate**: a clean canvas, large friendly geometry, crisp edges inside soft containers, and a restrained blue highlight against OLED black or cloud-white surfaces.

Use the accent for focus, selection, links and chart series, not as a blanket glow. Reserve green and rose for positive and negative performance respectively, and always pair color with a sign, label or other textual cue. Do not use Samsung wordmarks, One UI naming as user-facing copy, copied iconography, device renders or externally sourced Samsung imagery.

## 3. Color and themes

Use semantic CSS custom properties rather than hard-coded component colors. OLED dark is the default; light cloud mode is a complete first-class theme.

| Token | Dark (OLED) | Light (cloud) | WCAG AA use |
| --- | --- | --- | --- |
| `--page` | `#000000` | `#FFFFFF` | Canvas |
| `--surface` | `#1C1C1E` | `#F4F4F4` | Cards and panels |
| `--surface-raised` | `#2A2A2E` | `#E9E9ED` | Lifted controls |
| `--text` | `#F5F5F7` | `#121212` | Body and headings (≥ 4.5:1 on page) |
| `--muted` | `#8E8E93` | `#5E5E62` | Secondary labels |
| `--line` | `#3A3A3C` | `#D2D2D5` | Borders and dividers |
| `--accent` | `#0381FE` | `#1428A0` | Focus, links, selection, charts |
| `--accent-surface` | `#0381FE1A` | `#1428A01A` | Subtle accent washes |
| `--positive` | `#32D74B` | `#167849` | Positive performance |
| `--negative` | `#FF453A` | `#BB3D51` | Negative performance |
| `--focus` | `#0381FE` | `#1428A0` | Focus rings (≥ 3px) |

Contrast notes: `#0381FE` on `#000000` ≈ 5.8:1; `#1428A0` on `#FFFFFF` ≈ 12.3:1. Status is never communicated by hue alone — always pair color with a sign, label or textual cue. Avoid translucency behind dense text.

## 4. Typography and content hierarchy

Use the platform sans-serif stack to avoid remote font dependencies and network cost (no Sharp Sans web font; geometric system sans is the local stand-in). Use tabular numerals for prices, percentages, dates, axes and volume.

- **Display / page title:** responsive 42–64px, bold, tight tracking, concise.
- **Section heading:** 22–30px, semibold.
- **Card heading / selected ticker:** 17–22px, semibold.
- **Body:** 15–17px, regular, line height near 1.6.
- **Metadata / eyebrow:** 11–13px, medium; uppercase only for short labels.
- **Price and key metric:** 30–42px, semibold, tabular numerals.
- **Dense table data:** at least 13px.

Keep headlines conversational and specific. Preserve AetherQuant's educational, non-advisory voice. Labels describe the supplied data (for example, "Adjusted close" and "Change over this period") rather than imply signals or recommendations.

## 5. Layout, spacing and responsive rhythm

Build on a consistent 4px spacing unit, using the larger steps most often: 8, 12, 16, 24, 32, 48, 64, 80px. Center desktop content in a readable 1200–1320px frame. Give the page title and hero room to breathe; use deliberate section breaks rather than stacking similarly weighted panels.

- **Desktop:** persistent top bar; spacious wide hero; two-column market workspace with the primary chart dominant; supporting watchlist and context cards; full-width footer.
- **Tablet:** reduced outer gutters, clear chart prominence, secondary grids collapse before chart controls become cramped.
- **Mobile:** single column, compact top navigation, horizontally scrollable period controls when needed, comfortable touch targets, no page-level horizontal overflow, tables scroll within their own labeled container.
- Respect safe-area insets and reduced-motion preferences. Keep content in normal document flow; no hover-only essential controls.

## 6. Surfaces, cards, bento grids, tables and charts

Reusable surface roles: page canvas, hero surface, primary card, secondary card, inset/control surface, modal surface. Primary cards have rounded corners of roughly 24px on large screens and 28px on compact promotional surfaces (squircle feel); controls and chips use smaller radii. Borders and restrained shadows define depth.

The **hero** is a bold, original AetherQuant introduction: one short headline, a plain-language supporting sentence, clear search/discovery action, decorative treatment drawn from the existing orbital brand motif. No fabricated market numbers as decoration.

The **market workspace** gives the selected symbol, company name, latest adjusted close, period change, range selector, chart and daily-data disclosure a predictable reading order. Charts use a clear baseline/grid, labelled date and value context, visible hover/touch readout and an accessible textual summary.

Use **bento feature grids** to distinguish market browsing, the saved-symbol list, chart context and learning affordances — never to imply products that are not implemented. Tables align numbers consistently, use clear column labels and row spacing, retain keyboard access and expose their own scroll region when needed. Empty, loading, offline, retry and provider-error states receive the same layout care as populated cards.

## 7. Navigation and interaction patterns

The top bar contains the AetherQuant brand, in-page navigation for available dashboard sections, global symbol search and theme control. Search is available by touch/click and `Ctrl+K` / `⌘K`; its dialog has a labelled input, actionable result rows, an obvious close control, keyboard selection and a sensible empty state. Navigation labels map to real content in this shipped application.

Use native buttons for actions, links for navigation, semantic headings, labelled dialogs and tables, visible focus rings, `aria-pressed` for toggles and concise live status announcements. Preserve browser back/forward behavior. A selected symbol, theme, watchlist state and chart range must be obvious without relying on color alone.

## 8. Motion, touch and accessibility

Interactions feel direct and calm: small color/border transitions, a subtle 1–2px lift on hover, a short press response, restrained entrance transitions for major surfaces. Typical transitions around 140–220ms with standard ease-out. No springy movement that disrupts chart reading, no continuously moving background, no animation essential to understanding data.

Minimum 44×44px touch targets for primary controls, comfortable spacing between adjacent actions, and clear hover, pressed, selected, disabled, loading and focus-visible states. Honor `prefers-reduced-motion: reduce`; retain content and state feedback when animation is removed. Maintain semantic HTML, logical keyboard order, dialog focus behavior, adequate contrast (WCAG AA ≥ 4.5:1 for normal text), descriptive accessible names and chart/table alternatives.

## 9. Implementation, quality gates and scope

Implement with local CSS variables and the existing Next.js, React, TypeScript, Tailwind and Lucide dependencies. Do not add paid assets, paid APIs, external font/CDN dependencies, proprietary design packages or new product functionality as part of a visual refresh. Keep data parsing, provider selection, abort behavior, device-local watchlist persistence, chart calculations, search shortcuts, range semantics and educational disclosure intact.

Before shipping, verify the website at narrow phone width and desktop width in both themes; exercise search by keyboard and touch, switch symbols and chart ranges, save/reload a watchlist, open/close the chart lesson, expand daily data and inspect loading/error/offline states. Run the frontend typecheck, lint, production build and browser/accessibility tests; run backend checks too when the local environment supports their dependencies. Record actual results rather than claiming checks that were not run. Keep the branch isolated: commit only the requested design work to `design/samsung-oneui-full-website` and never merge to or force-push `main`.
