---
version: 1
name: NVIDIA-inspired AGM dashboard
description: >
  Engineering-grade editorial interface using a black navigation and hero frame,
  white content canvas, NVIDIA Green as the sole interface accent, hairline rules,
  compact bold sans-serif typography and 2px geometry. AGM product copy and workflows
  remain unchanged; this is a visual system, not an NVIDIA product endorsement.
colors:
  primary: "#76b900"
  on-primary: "#000000"
  primary-dark: "#5a8d00"
  ink: "#000000"
  canvas: "#ffffff"
  surface-dark: "#000000"
  surface-soft: "#f7f7f7"
  surface-elevated: "#1a1a1a"
  hairline: "#cccccc"
  hairline-strong: "#5e5e5e"
  body: "#1a1a1a"
  mute: "#757575"
  stone: "#898989"
  ash: "#a7a7a7"
  on-dark: "#ffffff"
  on-dark-mute: "rgba(255,255,255,0.7)"
  link-blue: "#0046a4"
  error: "#e52020"
  warning: "#df6500"
  success: "#3f8500"
typography:
  family: "NVIDIA-EMEA, Inter, Arial, Helvetica, sans-serif"
  display-xl: "48px / 1.25 / 700"
  display-lg: "36px / 1.25 / 700"
  heading-xl: "24px / 1.25 / 700"
  heading-lg: "22px / 1.75 / 400"
  heading-md: "20px / 1.25 / 700"
  heading-sm: "18px / 1.4 / 700"
  card-title: "17px / 1.47 / 700"
  body-md: "16px / 1.5 / 400"
  body-sm: "15px / 1.67 / 400"
  button-md: "16px / 1.25 / 700"
  caption-md: "14px / 1.43 / 700 / uppercase"
  caption-sm: "12px / 1.25 / 400"
rounded:
  none: "0px"
  xs: "1px"
  sm: "2px"
spacing:
  xxs: "2px"
  xs: "4px"
  sm: "8px"
  md: "12px"
  lg: "16px"
  xl: "24px"
  xxl: "32px"
  section: "64px"
components:
  button-primary: { background: "{colors.primary}", color: "{colors.on-primary}", height: "44px", padding: "11px 24px", radius: "{rounded.sm}" }
  button-outline: { background: "transparent", color: "{colors.ink}", border: "2px solid {colors.primary}", height: "44px", padding: "11px 13px", radius: "{rounded.sm}" }
  text-input: { background: "{colors.canvas}", color: "{colors.ink}", border: "1px solid {colors.hairline}", height: "44px", padding: "12px 16px", radius: "{rounded.sm}" }
  feature-card: { background: "{colors.canvas}", color: "{colors.ink}", border: "1px solid {colors.hairline}", padding: "32px", radius: "{rounded.sm}" }
  hero-card-dark: { background: "{colors.surface-dark}", color: "{colors.on-dark}", padding: "80px 48px", radius: "{rounded.none}" }
  corner-square: { background: "{colors.primary}", size: "12px", radius: "{rounded.none}" }
---

# NVIDIA-inspired AGM dashboard design

## Design intent

Use a deep black frame for navigation and high-emphasis chapters, and a flat white canvas for working content. NVIDIA Green (#76b900) is the only general interface accent. It carries primary actions, active indicators and small card-corner markers. Keep the UI angular, factual and dense.

This is a visual reference only. Keep AGM's existing information architecture, product copy, data, API behavior and privacy boundaries. Do not imply NVIDIA affiliation.

## Color and surfaces

Use the front-matter tokens as the source of truth. Body content is white; soft comparison and utility surfaces use #f7f7f7; navigation, hero chapters and footer use black. Separate cards with 1px #cccccc rules, not shadows. Use #0046a4 only for inline links inside prose. Error and warning colors are semantic states, not decorative accents.

## Typography

NVIDIA-EMEA is proprietary and is not bundled. Use Inter, then Arial/Helvetica/system sans-serif as the consistent fallback. Use weights 400 and 700. Establish hierarchy through size and weight, not colored text. Use 48px/36px display sizes for large chapter headings, 24px/20px for section headings, 17px for card titles, and 16px/15px for body text. Small metadata may use 12px uppercase bold labels.

## Geometry and spacing

Use 2px radius for cards, buttons, inputs, tabs and badges. Use square corners for hero, footer and navigation surfaces. Avatars may remain circular. The spacing rhythm is 2, 4, 8, 12, 16, 24, 32 and 64px. Use 24px card-grid gutters and 64px between major desktop sections. Content max width is 1280px with 24px minimum gutters.

## Components

- Primary button: green fill, black bold text, 44px minimum height.
- Secondary button: transparent white-canvas fill, 2px green border, black bold text.
- Dark-surface secondary button: transparent with a 1px white border.
- Active navigation: black/near-black surface with a 2px green indicator; active tabs may use black fill with white text.
- Inputs: white fill, black text, 1px gray border; focused state uses a 2px green border.
- Cards: white, 1px hairline, 2px radius, 24–32px padding, no shadow. Add a 12px green corner square where it does not obstruct content.
- Hero: black canvas, white text, green CTA. Keep the existing AGM content and avoid invented product claims.
- Footer: black canvas, muted white text, hairline column separators.

## Responsive behavior

At 1024px, reduce four-column grids to three; at 768px, use two columns and collapse primary navigation into the existing accessible mobile menu; at 480px, use one column. Keep touch targets at least 44px. Reduce section padding from 64px desktop to 48px tablet and 32px mobile. Honor reduced-motion preferences.

## Do

- Keep green scarce and meaningful.
- Keep cards flat and separated by hairlines.
- Preserve clear keyboard focus and WCAG contrast.
- Keep all existing AGM workflows and security copy intact.

## Don't

- Don't use gradients, glass effects, ambient meshes or decorative shadows.
- Don't use rounded pills or radii above 2px, except avatars.
- Don't add a second decorative accent color.
- Don't use blue for buttons or navigation.
- Don't change API behavior, security boundaries, or product claims as part of visual work.
