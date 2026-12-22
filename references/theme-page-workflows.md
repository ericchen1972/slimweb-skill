# Theme, Page, and Homepage Workflows

Use this when the user asks for theme design, page design, homepage updates, landing pages, visual sections, navbar/footer/floating-action changes, preview URLs, or design-system style changes.

## Available Tool Families

- Site and target selection: `slimweb_auth_status`, `slimweb_sites_list`, `slimweb_site_select`.
- Theme shell: `slimweb_themes_list`, `slimweb_themes_create_from_default`, `slimweb_theme_shell_get_context`, `slimweb_themes_update_root_elements`.
- Style memory: `slimweb_theme_style_profile_get`, `slimweb_theme_style_profile_upsert`, `slimweb_theme_style_profile_append_request`.
- Homepage and editable pages: `slimweb_pages_get_content` and `slimweb_pages_update`. Use `page_name: "index"` for the homepage.
- New custom pages: `slimweb_pages_check_title`, then `slimweb_pages_create`. To remove a custom page, use `slimweb_pages_delete`.
- Preview: `slimweb_preview_get_page_url`.
- Supporting content/assets: article, product, category, navigation, upload, and external asset tools as needed.

## Theme Design Pattern

1. Follow the MCP site-selection rules and identify the target site.
2. Read themes with `slimweb_themes_list`.
3. If creating a new visual direction, create a non-Default theme with `slimweb_themes_create_from_default`.
4. Read context with `slimweb_theme_shell_get_context` and style history with `slimweb_theme_style_profile_get`.
5. Plan the fixed `navbar`, `floating_actions`, and `footer` slots plus root CSS, colors, typography, spacing, and responsive behavior.
6. Update root elements with `slimweb_themes_update_root_elements`.
7. Save the design rationale and constraints with style profile tools.
8. Get a preview URL and report what to inspect.

Do not treat `Default` as a theme-shell editing target. Default page content and custom theme shell/root elements are separate concepts.

### Storefront cards, navigation and body backgrounds

Read `slimweb_theme_shell_get_context` for the target custom theme. Use its `storefront_style_hooks` CSS selectors, `background` and `background_contract`. Check that the deployed update tool exposes the field before relying on it. Older sites may need an update. Keep the existing approval flow and the three HTML slots. These controls add no editable fixed-page HTML or Theme JavaScript.

- Style platform cards in the complete root `css`. Preserve existing `root_css.current_css` rules that still apply. Use `[data-storefront-product-grid="listing"]` or `[data-storefront-product-grid="related"]` to limit scope. Both use `[data-storefront-product-card]` including dynamically appended results. The gallery, metadata, sale or category, views, title, price and actions have independent selectors. Actions can be a service link, a cart button, or disabled. Preserve currency, price ranges, stock, variants, gallery controls and disabled state.
- Use `[data-storefront-article-grid]` and `[data-storefront-article-card]` for the cover, title, excerpt and action. Custom homepage and product-bound page markup remains page-owned. Inspect it separately before applying any shared styles.
- Style `[data-storefront-breadcrumb]`, `[data-storefront-category-header]`, `[data-category-link]`, `[data-storefront-category-card]`, and `[data-storefront-sort]` with the selectors returned for their parts. Keep links, current state, native sort form, focus, mobile column controls and pagination functional. Navbar category mode still uses the primary navigation contract.
- Use the optional `background` field of `slimweb_themes_update_root_elements` for a shared body background. A color-only change can send `{"background":{"color":"#FAEFEC"}}` with the target identifiers. Omit the field to keep it, send the full merged object to replace it or `null` to clear. Omit unchanged CSS and fragments. Never clear a background without the user's request.
- Supply a six-digit hex `color` or at least one PNG, JPEG or WebP image. Use committed `asset.media_path` from this site, never public URLs, data URIs or CSS. Use `media_path` as the base image, `tablet_media_path` at widths up to 1023px, `mobile_media_path` up to 767px. Omitted narrower images inherit the larger one. Defaults are `size: cover`, `position: center`, `repeat: no-repeat`. For tiled fabric choose `auto` and `repeat`. See `background_contract.options` for all choices.
- For a floating back-to-top control use an accessible `<a href="#top">` with a localized label. The storefront handles smooth scrolling and reduced motion. Do not create an element named or identified as `top` unless an ordinary anchor target is intended. No custom script is needed.
- Edit navbar, footer and floating_actions once for the entire storefront. Login/registration, profile, order history, checkout and completion use the same saved fragments and background. The platform reconstructs supported branding, navigation slot order, static text/icons, approved site contacts and native destinations. Keep all three required navbar slots even when a screen hides an action. Invalid or missing fragments fall back independently. Never add forms, tracking, arbitrary destinations or scripts. Account, order and payment content stays native. External payment handoffs stay separate.
- Read `protected_shell` and `protected_shell_contract` from the selected theme context. Check `shared_fragments` before assuming support. On older servers follow their contract. Do not build a second shell. Protected screens do not load merchant stylesheets. Use optional `protected_shell` on `slimweb_themes_update_root_elements` for platform decoration including menus and breadcrumbs. Read navbar.brand_rule. Keep a separate home link for branding before the slots. When site.icon_path is set the platform renders the current site logo there on every page. Do not hard-code an icon or copy its URL. Without a site logo, theme branding and optional protected logo decoration apply. Check desktop and mobile on a public page and a protected page. Do not promise pixel parity for arbitrary CSS.
- Read `shared_shell_contract` before editing shared components. If absent, update the site software first. Use `fragments.shared_shell` in `slimweb_themes_update_root_elements` for one renderer across public, member and checkout pages. This switches the theme to platform-safe slots. Read `shared_shell`, merge, then send the complete object. Omit to preserve, null to reset. Public CSS and raw HTML are never imported into sensitive pages.
- Example (replace the ID with a real root ID from product_categories.tree): `{"fragments":{"shared_shell":{"version":1,"components":{"breadcrumb":{"color":"#FFF4E4","shadow":"soft"}},"categories":[{"id":7,"color":"#D3B9FA"}]}}}`. Use only advertised component names and properties. Use same-site committed raster media_path. Preserve unmodified artwork, slots and category overrides. Each unique root ID colors its trigger and focused or hovered descendants, leaving the resting dropdown unchanged.
- Shared `align` accepts only `start`, `center` or `end` for text or row alignment. Merge `"align":"center"` into `components["footer-social"]` to center the entire social row on public, member and checkout pages. Product category links use the same `categories` colors as navbar triggers. Child links inherit the root ID. Never target by name or position. Use the native footer to retain dynamic map, contact data, social links and legal links. Check `shared_shell_contract` first. Its `footer-map`, `footer-contact`, `footer-contact-item`, `footer-social` and `footer-bottom` parts style the map frame, contact panel, individual rows (including plain addresses), each social button and bottom credits. Common `opacity` is an integer background percentage 0–100. It never fades text, controls or the map. `padding` and `margin` accept 0–32 integer pixels or a pair [vertical, horizontal]. No CSS strings, negative offsets or selectors. For a transparent frame use `{"opacity":0,"shadow":"none"}` on `footer`. Merge with the current shared object and verify links and narrow screens. Do not replace native data with static HTML.
- Remove obsolete public CSS for migrated components. Keep content CSS separate. Read back after writing and verify desktop and mobile menus, keyboard focus, mini-cart, breadcrumb, footer and floating controls on home, category, account, orders and checkout without submitting orders.
- Example: `{"protected_shell":{"surface":"#FFFAF3","accent":"#F6C9CD","radius":"round","shadow":"deep"}}`. Colors use #RRGGBB. Radius choices are `square`, `soft`, `round`. Shadow choices are `none`, `soft`, `deep`. Use optional `surface_media_path`, `accent_media_path` for unobtrusive textures and `logo_media_path` for the brand image. Only committed PNG/JPEG/WebP asset.media_path values for this site are accepted. No URLs, markup, CSS or scripts.
- Omit to preserve the existing override. Merge requested changes into the full object before replacing it, then verify by reading back. Send `null` only to reset to automatic styling. The background color supplies the default accent. Only a repeating base background image is reused as a tile. Resetting decoration does not remove shared fragments. Keep text legible. Check existing body rules for conflicts.
- Read the context back. Check a real category URL, article list, related products, dynamic loading, mobile one/two columns and desktop layout. Check the background at mobile, tablet and desktop widths, plus authorized member/checkout screens without submitting a purchase.

### Styling and icons in Theme root fragments

Theme root fragments support custom HTML classes and static inline SVG. Use unique class prefixes and define the matching CSS in the theme. Keep SVG references inside each icon. No scripts, event handlers, foreignObject, external references or SVG animation elements. Use presentation attributes such as `stroke="currentColor"`, not inline executable markup. For example:

```html
<a class="shop-contact" href="/contact"><svg class="shop-icon" viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" d="M3 5h18v14H3Z M3 5l9 7 9-7"/></svg>Contact</a>
```

Keep SVG IDs unique across the page. Use CSS for motion. Theme JavaScript and theme-level libraries remain unsupported. Preserve the three required navbar slots. Read back `root_fragments` with `slimweb_theme_shell_get_context` and verify the rendered icons. Older deployments may strip classes or SVG. These rules do not extend to page body, product or article HTML.

Theme root slots are fixed; arbitrary user-defined static HTML remains allowed inside each root slot. Every Theme navbar has exactly three runtime slots, independent of `website_type` and reference content:

1. Exactly one empty static `div`, `nav`, or `header` with `data-storefront-primary-navigation-slot`.
2. Exactly one clickable `data-storefront-member-auth-slot` for the combined registration/login control.
3. Exactly one clickable `data-storefront-cart-slot`; it may include the chosen icon and a styled `data-cart-count` badge.

Navbar HTML must be balanced static HTML only: no PHP, Blade, components, dynamic attributes, or serialized runtime labels, URLs, category trees, or ordinary navigation trees. Webless fills the empty primary slot and owns the canonical runtime hooks:

- `data-storefront-primary-navigation-runtime`
- `data-storefront-category-menu`
- `data-storefront-navbar-categories`
- `data-storefront-nav-items`
- `data-storefront-nav-trigger`
- `data-storefront-nav-panel`
- `data-storefront-nav-node`
- `data-storefront-nav-children`

Theme root CSS must style all three runtime presentations: grouped categories, direct-navbar categories, and ordinary recursive navigation. Only the category presentation selected by Webless renders at a time. Style the canonical hooks and the runtime-applied hidden, mobile-open, and expanded states, including `[hidden]` and `aria-expanded`, without making hidden content visible. Webless—not Theme JavaScript—is the source of interaction and accessibility state. Do not add Theme JavaScript or Theme-level `enabled_libraries`.

Do not use 1440px as the final desktop proof. Verify 1536px and 1800px, where the canonical 2xl desktop navigation is active; all ordinary top-level links must share one row and the navbar height must remain compact. Open the auth, mobile-menu, and cart overlays and compare their bounding rectangles with the viewport. Navbar ancestors using `backdrop-filter`, `filter`, `transform`, `contain`, or `perspective` are a mandatory overlay-positioning regression case.

Use reference-site styling for the three slots' visual treatment and responsive placement, but never reproduce Webless runtime markup or add `data-storefront-auth-open`, `data-storefront-auth-modal`, `data-storefront-cart-root`, or `data-cart-trigger`; Webless decides visibility and injects behavior. A minimal valid navbar region is:

```html
<nav data-storefront-navbar-shell>
  <div data-storefront-primary-navigation-slot></div>
  <button type="button" data-storefront-member-auth-slot>註冊／登入</button>
  <button type="button" data-storefront-cart-slot aria-label="購物車">
    <svg aria-hidden="true"><!-- Theme cart icon --></svg>
    <span data-cart-count>0</span>
  </button>
</nav>
```

Add other custom content only to the root slot where the user explicitly requested it. Do not move data supplied for one placement into another root slot; footer contact or social URLs do not become `floating_actions` without a separate request. For `floating_actions`, use links and modal content exactly as the user supplies it. Do not bind custom controls to existing contact fields, invent or require missing URLs, or reject an unusual control merely because it has no predefined platform behavior. A missing URL remains a plain control without another clarification round.

## Page Design Pattern

1. Inspect the target page or homepage content.
2. Inspect related products, categories, articles, navigation, and assets if the design depends on them.
3. Plan desktop, tablet, and mobile behavior before writing.
4. Upload or reuse assets.
5. Use `slimweb_pages_update` for an existing page. For a new custom page, check its title with `slimweb_pages_check_title` and use `slimweb_pages_create`.
6. Get a preview URL.
7. Summarize changed sections and responsive behavior.

On SlimWeb SaaS, nonblank `content.javascript` requires the site’s own custom domain and human approval. Tenant scripts run only on that domain. On a shared platform URL, omit page JavaScript and use static HTML/CSS or an isolated `content.animation` block. Omission preserves stored code. Use an empty string only for intentional removal. Standalone uses its own merchant origin.

Put page markup and CSS in `content.html`. Put animation markup and CSS in `content.animation.html` and animation code in `content.animation.javascript`. The block appears below the main body and has an isolated DOM. Use the supported page-level `enabled_libraries`: `animate_css`, `aos`, `swiper`, `gsap`, `scrolltrigger`, `scrollsmoother`, and `three`. Pass `[]` when no library is needed. Do not add CDN tags manually.

Use `three` for Three.js r187 on editable pages. In `content.animation.javascript`, access `window.THREE`, check WebGL 2 availability, and keep a static fallback. The managed library and isolated animation can publish directly.

Use `content.animation.height` to set the frame height (160–1000 px), omit `content.animation` to preserve it, or pass null to remove it. Keep product bindings, navigation and commerce controls in the main page. Whole-page `content.javascript` is subject to the site’s MCP authorization and script validation.

## Homepage Promotion Pattern

1. Read the homepage with `slimweb_pages_get_content` and `page_name: "index"`.
2. Resolve promoted products or categories and upload any campaign media. Use coupon or discount tools for a redeemable offer and navigation tools for a requested menu entry.
3. Save the homepage with `slimweb_pages_update` and `page_name: "index"`. Send the updated `content.html` and the complete `enabled_libraries` array. Omit `content.javascript` to preserve existing behavior, or send the complete script to replace it.
4. Apply page SEO with `slimweb_content_seo_update` and `workflow_context: "page_update"` unless the user opts out. Verify the result with `slimweb_preview_get_page_url`.

Never advertise an active discount in page copy until the discount/coupon tool confirms it exists.

## Design Rules

- Every layout must include mobile, tablet, and desktop behavior.
- Prefer existing assets when appropriate; generate/upload new assets only when the task needs them.
- External CSS/JS should support, not replace, SlimWeb's supported content tools.
- Preview URLs are part of the workflow, not an afterthought.

### Google Fonts on pages and themes

Use this workflow when a merchant asks to add, replace, or remove a font.
Ask for the Google Fonts family name and whether the change applies to one
page or a custom Theme if the request does not identify the scope.

- **Existing page:** Call `slimweb_pages_get_content`, then
  `slimweb_pages_update` with `google_font: "Noto Sans TC"`, the existing
  `content.html`, and the existing `enabled_libraries`. Omit
  `content.javascript` to preserve page behavior. If the page contains a
  previous font-loading script, remove only the font-loading code and keep
  unrelated behavior. Use the same `google_font` field for a new page.
- **Custom Theme:** Read `slimweb_design_context_get` and
  `slimweb_theme_shell_get_context`. Follow the Theme edit policy and call
  `slimweb_themes_update_root_elements` with the family and target Theme ID.
  For a font-only change, omit `fragments` and `css`. Preview the new or
  updated Theme before activating it. Activate it only on explicit request.
- **Precedence and removal:** A page override takes precedence over the
  selected Theme. Omit `google_font` to retain the current value. Pass
  `google_font: null` to clear it. An existing page then inherits the Theme.
  Read the page or Theme again to verify the saved value.
- **Verify the actual font:** Use `slimweb_preview_get_page_url` and open the
  preview with the merchant session if needed. Check that the Google stylesheet
  and font files load. If browser inspection is available, disable page
  JavaScript and inspect the rendered fonts of representative text, including
  Traditional Chinese for families such as Noto Sans TC. A CSS declaration or
  successful save alone does not confirm glyph rendering. If browser access is
  unavailable, report that the setting was saved and rendering is unverified.

Send a family name only, without a Google Fonts URL, weight suffix, HTML
`<link>`, `@import`, or a new JavaScript loader. SlimWeb emits the stylesheet
and Google serves the appropriate glyph subsets. Keep fallback fonts available
for characters outside the selected family's coverage. If the connected tool
schema lacks `google_font`, refresh the tool catalog and check deployment
support before attempting the change.

## Storefront email forms

Use this workflow for contact, inquiry, quotation, and registration forms on SaaS and Standalone 0.0.5 or later when the selected site exposes `slimweb_email_form_prepare`. If the tool is missing, refresh the tool list, check the site's version and report availability before editing the page.

1. Read `slimweb_contact_settings_get` and `slimweb_mail_delivery_settings_get` for the selected site. Verify a valid site contact email and configured site SMTP. If either is missing, identify the setting the merchant needs to complete before continuing.
2. Ask which one to three distinct email addresses should receive submissions, unless the merchant already supplied them. The site contact email is a delivery prerequisite. Use only the merchant's explicitly chosen recipients in the tool's `recipients` array.
3. Call `slimweb_email_form_prepare` and copy its returned `html_attributes` exactly onto the page's `<form>`. Keep recipient addresses out of public markup. Use labeled controls with ASCII snake_case names, distinct except for grouped choices, and a submit button. File attachments are unsupported.
4. For a new page, check the title and use `slimweb_pages_create`. For an existing page, read its content and use `slimweb_pages_update` (homepage uses `index`). Preserve surrounding content. The storefront runtime handles submission and displays a centered success dialog in Traditional Chinese for browser languages starting with `zh`, or English otherwise. No custom JavaScript is needed.
5. Preview the saved page. Report a successful mail delivery only if verified. When recipients change, prepare a fresh contract and replace the form attributes.
