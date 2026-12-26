# AetherQuant AI — Design System

A practical visual and interaction contract for the AetherQuant AI web dashboard. The interface takes cues from the clarity, friendly scale, rounded surfaces and responsive interaction patterns associated with Samsung.com and One UI, while remaining an original AetherQuant product. Use AetherQuant's own name, orbital mark, product language and data only; do not use Samsung marks, device imagery, proprietary artwork or copied page layouts.

## 1. Product principles

- **Clarity before spectacle.** The market and its historical context are the focus. Decorative treatments support the data instead of competing with it.
- **Approachable, not simplistic.** Pair clear labels and short explanations with accurate, inspectable daily records. Never imply that historical data predicts future results.
- **Confident and calm.** Use generous spacing, a decisive headline scale, deliberate contrast and a small number of accent colors.
- **One product, two environments.** Dark and light themes share the same structure and behavior, with separately tuned semantic colors and accessible contrast.
- **Honest by default.** Make demo/live provider status, unavailable data, connectivity, delayed data and educational-only context visible wherever relevant. Do not invent prices, forecasts, financial advice or unsupported features.

## 2. Brand and visual language

AetherQuant AI remains the only product identity in the interface. Keep the existing AetherQuant name and orbital mark; the mark may be drawn with the project's existing icon library. The visual tone is **precise, open, quietly optimistic and data-literate**: a clean canvas, large friendly geometry, crisp edges inside soft containers, and a restrained cyan/teal highlight against ink or frost surfaces.

Use the accent for focus, selection, links and chart series, not as a blanket glow. Reserve green and rose for positive and negative performance respectively, and always pair color with a sign, label or other textual cue. Do not use Samsung wordmarks, One UI naming as user-facing product copy, copied iconography, device renders or externally sourced Samsung imagery.

## 3. Color and themes

Use semantic CSS custom properties rather than hard-coded component colors. Dark is the default; light mode must remain a complete first-class theme.

| Token | Dark intent | Light intent |
| --- | --- | --- |
| `--page` | deep blue-black canvas | cool near-white canvas |
| `--surface` | elevated ink card | white card |
| `--surface-raised` | lifted control or inset panel | pale blue-gray inset |
| `--text` | high-contrast soft white | deep navy |
| `--muted` | secondary cool gray | secondary slate |
| `--line` | subtle, visible cool border | subtle, visible blue-gray border |
| `--accent` | bright, accessible teal/cyan | deeper teal with equivalent contrast |
| `--positive` | readable mint green | readable forest green |
| `--negative` | readable soft coral | readable dark rose |
| `--focus` | high-contrast teal outline | high-contrast teal outline |

Use layered tonal surfaces and subtle gradients for emphasis, not for every panel. Avoid translucency behind dense text. Verify text, controls, table dividers and focus states in both themes; status is never communicated by hue alone.

## 4. Typography and content hierarchy

Use the platform sans-serif stack to avoid remote font dependencies and network cost. Use tabular numerals for prices, percentages, dates, axes and volume. Headings use tight but readable tracking; body text stays comfortable at 15–17px with a line height near 1.6.

- **Display / page title:** responsive 42–64px, medium-to-bold, concise.
- **Section heading:** 22–30px, semibold.
- **Card heading / selected ticker:** 17–22px, semibold.
- **Body:** 15–17px, regular.
- **Metadata / eyebrow:** 11–13px, medium; uppercase only for short labels.
- **Price and key metric:** 30–42px, semibold, tabular.
- **Dense table data:** at least 13px and never lower than legible body-supporting text.

Keep headlines conversational and specific. Preserve AetherQuant's educational, non-advisory voice. Labels must describe the supplied data (for example, “Adjusted close” and “Change over this period”) rather than imply signals or recommendations.

## 5. Layout, spacing and responsive rhythm

Build on a consistent 4px spacing unit, using the larger steps most often: 8, 12, 16, 24, 32, 48, 64 and 80px. Center desktop content in a readable 1200–1320px frame. Give the page title and hero room to breathe; use deliberate section breaks rather than stacking similarly weighted panels.

- **Desktop:** persistent-feeling top bar; spacious, wide hero; two-column market workspace with the primary chart dominant; supporting watchlist and context cards; full-width footer.
- **Tablet:** reduce outer gutters, preserve clear chart prominence, and collapse secondary grids before chart controls become cramped.
- **Mobile:** single column, compact top navigation, horizontally scrollable period controls when needed, comfortable touch targets, no page-level horizontal overflow, and tables that scroll within their own labeled container.
- Respect safe-area insets and reduced-motion preferences. Keep all content in normal document flow; do not make essential controls hover-only or hide content behind gestures.

## 6. Surfaces, cards and data visualization

Use a small set of reusable surface roles: page canvas, hero surface, primary card, secondary card, inset/control surface and modal surface. Primary cards have generous internal padding and rounded corners (roughly 24–32px on large screens, 18–24px on compact screens). Controls and chips use smaller radii. Borders and restrained shadows define depth; avoid stacking glass blur, bright outlines and large shadows at once.

The **hero** is a bold, original AetherQuant introduction: one short headline, a plain-language supporting sentence, clear search/discovery action and a decorative treatment drawn from the existing orbital brand motif. It must not use fabricated market numbers as decoration.

The **market workspace** gives the selected symbol, company name, latest available adjusted close, period change, range selector, chart and daily-data disclosure a predictable reading order. Charts use a clear baseline/grid, labelled date and value context, visible hover/touch readout and an accessible textual summary. Small sparklines are supplementary and must not replace the numeric value or change label.

Use bento/feature groupings to distinguish market browsing, the saved-symbol list, chart context and learning affordances—not to imply products that are not implemented. Tables align numbers consistently, use clear column labels and row spacing, retain keyboard access and expose their own scroll region when necessary. Empty, loading, offline, retry and provider-error states receive the same layout care as populated cards.

## 7. Navigation and interaction patterns

The top bar contains the AetherQuant brand, in-page navigation for available dashboard sections, global symbol search and theme control. Search is available by touch/click and `Ctrl+K` / `⌘K`; its dialog has a labelled input, actionable result rows, an obvious close control, keyboard selection and sensible empty state. Navigation labels must map to real content in this shipped application.

Use native buttons for actions, links for navigation, semantic headings, labelled dialogs and tables, visible focus rings, `aria-pressed` for toggles and concise live status announcements. Preserve browser back/forward and native details disclosure behavior where appropriate. A selected symbol, theme, watchlist state and chart range must be obvious without relying on color alone.

## 8. Motion, touch and accessibility

Interactions should feel direct and calm: small color/border transitions, a subtle 1–2px lift on hover, a short press response, and restrained entrance transitions for major surfaces. Keep typical transitions around 140–220ms with a standard ease-out curve. No springy movement that disrupts chart reading, no continuously moving background, and no animation essential to understanding data.

Provide a minimum 44×44px touch target for primary controls, comfortable spacing between adjacent actions, and clear hover, pressed, selected, disabled, loading and focus-visible states. Honor `prefers-reduced-motion: reduce`; retain the content and state feedback when animation is removed. Maintain semantic HTML, logical keyboard order, dialog focus behavior, adequate contrast, descriptive accessible names and chart/table alternatives.

## 9. Implementation, quality gates and scope

Implement the system with local CSS variables and the existing Next.js, React, TypeScript and Lucide dependencies. Do not add paid assets, paid APIs, external font/CDN dependencies, proprietary design packages or new product functionality as part of a visual refresh. Keep data parsing, provider selection, abort behavior, device-local watchlist persistence, chart calculations, search shortcuts, range semantics and educational disclosure intact.

Before shipping, verify the dashboard at a narrow phone width and a desktop width in both themes; exercise search by keyboard and touch, switch symbols and chart ranges, save/reload a watchlist, open/close the chart lesson, expand daily data and inspect loading/error/offline states. Run the available frontend typecheck, lint, production build and browser/accessibility tests; run backend tests and lint as well when the local environment supports their dependencies. Record actual results rather than claiming checks that were not run. Keep the branch isolated: commit only the requested design work to `design/samsung-one-ui-design-system` and never merge to or force-push `main`.
