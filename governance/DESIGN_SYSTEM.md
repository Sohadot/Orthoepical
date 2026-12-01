# Linguistic Architecture — Orthoepical design system v1.1
Date: 2026-12-01 | Sprint 01B, wordmark update Sprint 02A

## Principle
The interface embodies the thesis: written form can diverge into context-dependent spoken realizations. No black backgrounds, generic AI imagery, decorative sound waves or SaaS card grids. The diverging line is the signature, not a claim of measured audio.

## Tokens
Ivory #F5F1E8 (canvas); Jade #193D36 (titles and primary text); Bronze #A07839 (graphic accents), darker #795321 for readable text; Sage #E1E7DC (evidence surfaces); Graphite #393F3C (body); #48665D muted text. Use light color scheme. System Georgia/serif, system sans, system monospace; no remote fonts or tracking.

## Dual-color wordmark (v1.1)
The wordmark is set as one connected word with a two-color segmentation: **Ortho** in Deep Jade #193D36 and **epical** in Refined Bronze, on Warm Ivory #F5F1E8. No space, dot, hyphen or other separator is ever inserted.

| Tier | Use | epical color | Contrast on ivory |
| --- | --- | --- | --- |
| Display | Rendered at 24 CSS px or larger (site header, `design/wordmark.svg`) | #947039 | 4.02:1 (meets 3:1 for large text) |
| Small / reduced | Under 24 px, footer, social card (previews are downscaled) | #795321 | 6.06:1 (meets 4.5:1) |

Ortho in jade is 10.57:1 on ivory. On sage #E1E7DC, #947039 falls to 3.59:1, so display-tier bronze is used only on ivory.

Markup: `<span class="wordmark"><span class="wm-ortho">Ortho</span><span class="wm-epical">epical</span></span>`. The spans add no whitespace, so the text content is exactly `Orthoepical`. Where the wordmark is not inside a labelled link, the outer span carries `role="img" aria-label="Orthoepical"`. Titles, metadata, structured data, canonical terminology, documentation, dataset attribution and citation metadata always use the plain spelling **Orthoepical**, never the segmented form.

The segmentation is a visual brand device intended to aid recognition and reading. It is not a claim about the word's etymology (orthoepy derives from Greek *orth-* + *epos* "word", per Merriam-Webster; the visual split Ortho|epical does not follow that boundary), and no claim is made that it measurably improves memorability or pronunciation; that has not been tested.

Sources: `design/wordmark.svg` (vector), `design/social-card.svg` (social artwork). Future reference publication templates reuse the same two tiers.

## Structure
Four homepage sections: thesis, OE-001, conceptual pronunciation chamber, acquisition. The acquisition section distinguishes Scope A (domain only) from Scope B (asset package under separate agreement), offers a direct mailto link to agent@sohadot.com with an acquisition subject, and links the verified Afternic listing. No asking price is published without owner approval. Supporting routes for definition, methodology and Global-50 status; no dataset structured data or download before release. The pending Global-50 route is noindex. Illustrations are explicitly pedagogical, not model observations.

## Social identity
Original SVG source: design/social-card.svg. Build rasterizes to 1200×630 PNG at /assets/social-card-v2.png (v2: enlarged dual-color wordmark; versioned filename so platforms re-fetch); absolute HTTPS Open Graph and X card metadata on all four routes. Keep headline, mark and domain inside safe margins. Do not point crawlers to SVG as the social image. Verify public HTTPS status, MIME, dimensions and metadata after deployment; social platforms may cache cards.

## Quality
Responsive layouts, keyboard-native radio groups, focus indicators, skip link, accessible SVG title and description, reduced motion, no JavaScript needed to read thesis or definition. Acquisition remains a distinct section. No claimed trademark clearance, operational platform, dataset publication or external endorsement.
