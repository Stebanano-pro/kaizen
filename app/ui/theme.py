"""Sistema visual de Kaizen.

La interfaz se construye con componentes NiceGUI. Este módulo solo centraliza
la paleta y el CSS de presentación; no contiene estructura HTML independiente.
"""

from __future__ import annotations

from nicegui import ui

PRIMARY = "#0C5C51"
PRIMARY_DARK = "#083F38"
PRIMARY_SOFT = "#E7F1EE"
ACCENT = "#C8A24A"
INK = "#14211F"
BODY = "#40504C"
MUTED = "#74827E"
BACKGROUND = "#F3F5F1"
SURFACE = "#FFFFFF"
LINE = "#E2E8E2"
DANGER = "#B42318"
POSITIVE = "#0C6B5F"
NEGATIVE = "#B45309"

THEME_CSS = """
:root {
  --kz-primary: #0C5C51;
  --kz-primary-dark: #083F38;
  --kz-primary-soft: #E7F1EE;
  --kz-accent: #C8A24A;
  --kz-ink: #14211F;
  --kz-body: #40504C;
  --kz-muted: #74827E;
  --kz-bg: #F3F5F1;
  --kz-surface: #FFFFFF;
  --kz-line: #E2E8E2;
  --kz-danger: #B42318;
  --kz-positive: #0C6B5F;
  --kz-negative: #B45309;
  --kz-radius: 20px;
  --kz-radius-sm: 13px;
  --kz-shadow: 0 16px 40px rgba(15, 42, 36, .07);
  --kz-shadow-soft: 0 6px 20px rgba(15, 42, 36, .05);
}

html { background: var(--kz-bg); }
body {
  background: var(--kz-bg) !important;
  color: var(--kz-ink);
  font-family: 'Inter', 'Segoe UI', 'Helvetica Neue', Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
}
h1, h2, h3, h4, h5, h6 { color: var(--kz-ink); }
a { color: var(--kz-primary); }

.q-page { background: var(--kz-bg); }
.q-page > .nicegui-content { padding: 0 !important; gap: 0 !important; }

/* ---------------------------------------------------------------- shell */
.kz-header {
  height: 72px;
  padding: 0 26px !important;
  background: rgba(255, 255, 255, .94) !important;
  border-bottom: 1px solid var(--kz-line);
  color: var(--kz-ink) !important;
  backdrop-filter: blur(14px);
}
.kz-header-inner { width: 100%; height: 72px; align-items: center; }
.kz-header-title { font-size: 15px; font-weight: 650; letter-spacing: -.01em; color: var(--kz-ink); }
.kz-header-subtitle { font-size: 12px; color: var(--kz-muted); }
.kz-header-date { white-space: nowrap; }
.kz-menu-button { display: none !important; color: var(--kz-ink) !important; }

.kz-drawer {
  background: var(--kz-surface) !important;
  border-right: 1px solid var(--kz-line);
  color: var(--kz-body);
}
.kz-drawer .q-drawer__content { display: flex; flex-direction: column; height: 100%; padding: 22px 16px 16px; }
.kz-brand { display: flex; align-items: center; gap: 12px; padding: 0 8px 26px; }
.kz-logo {
  width: 42px; height: 42px; flex: 0 0 42px;
  display: flex; align-items: center; justify-content: center;
  border-radius: 14px;
  background: linear-gradient(145deg, #147A6C 0%, #0C5C51 52%, #083F38 100%);
  color: #fff; font-size: 21px; font-weight: 800; letter-spacing: -.05em;
  box-shadow: 0 8px 18px rgba(12, 92, 81, .22);
}
.kz-brand-name { font-size: 19px; font-weight: 750; letter-spacing: -.03em; color: var(--kz-ink); line-height: 1.1; }
.kz-brand-tag { font-size: 10.5px; color: var(--kz-muted); letter-spacing: .1em; text-transform: uppercase; margin-top: 3px; }
.kz-nav-section {
  padding: 0 12px; margin: 2px 0 8px;
  font-size: 10px; text-transform: uppercase; letter-spacing: .14em;
  color: #97A39F; font-weight: 650;
}
.kz-nav-item {
  display: flex; align-items: center; gap: 13px; width: 100%;
  padding: 11px 13px; margin: 2px 0;
  border-radius: 12px; color: var(--kz-body);
  font-size: 14px; font-weight: 520; cursor: pointer;
  transition: background .16s ease, color .16s ease;
  user-select: none;
}
.kz-nav-item .q-icon { font-size: 20px; color: #7E8B87; transition: color .16s ease; }
.kz-nav-item:hover { background: #F5F8F5; color: var(--kz-primary); }
.kz-nav-item:hover .q-icon { color: var(--kz-primary); }
.kz-nav-item.active { background: var(--kz-primary-soft); color: var(--kz-primary); font-weight: 650; }
.kz-nav-item.active .q-icon { color: var(--kz-primary); }
.kz-nav-badge {
  margin-left: auto; font-size: 9px; font-weight: 700; letter-spacing: .04em;
  color: #8A6A18; background: #FBF4DF; padding: 2px 6px; border-radius: 6px;
}
.kz-drawer-footer { margin-top: auto; padding: 16px 8px 4px; border-top: 1px solid var(--kz-line); }
.kz-drawer-user { display: flex; align-items: center; gap: 10px; }
.kz-drawer-user-name { font-size: 12.5px; font-weight: 650; color: var(--kz-ink); line-height: 1.2; }
.kz-drawer-user-email { font-size: 10.5px; color: var(--kz-muted); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; max-width: 150px; }
.kz-drawer-note { margin-top: 14px; font-size: 10.5px; line-height: 1.45; color: #98A39F; }

.kz-avatar {
  width: 38px; height: 38px; flex: 0 0 38px;
  border-radius: 50%; display: flex; align-items: center; justify-content: center;
  background: var(--kz-primary-soft); color: var(--kz-primary);
  font-size: 12px; font-weight: 750; letter-spacing: .02em;
}
.kz-avatar.small { width: 32px; height: 32px; flex-basis: 32px; font-size: 10.5px; }
.kz-header-user { display: flex; align-items: center; gap: 10px; margin-left: 8px; }
.kz-header-user-name { font-size: 12.5px; font-weight: 650; color: var(--kz-ink); line-height: 1.2; }
.kz-header-user-role { font-size: 10.5px; color: var(--kz-muted); }

.kz-content {
  width: 100%; max-width: 1320px; margin: 0 auto;
  padding: 32px 34px 54px; gap: 24px;
}

/* --------------------------------------------------------------- headers */
.kz-page-head { width: 100%; display: flex; align-items: flex-end; justify-content: space-between; gap: 18px; flex-wrap: wrap; }
.kz-page-head-main { min-width: 0; }
.kz-eyebrow {
  font-size: 10.5px; font-weight: 700; letter-spacing: .14em;
  text-transform: uppercase; color: var(--kz-primary); margin-bottom: 7px;
}
.kz-page-title { font-size: 29px; line-height: 1.15; font-weight: 750; letter-spacing: -.035em; margin: 0; }
.kz-page-subtitle { margin: 7px 0 0; font-size: 13.5px; line-height: 1.55; color: var(--kz-muted); max-width: 720px; }
.kz-page-actions { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }

/* ----------------------------------------------------------------- cards */
.kz-card {
  background: var(--kz-surface);
  border: 1px solid var(--kz-line);
  border-radius: var(--kz-radius);
  box-shadow: var(--kz-shadow-soft);
}
.kz-card-pad { padding: 22px 24px; }
.kz-card-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 14px; margin-bottom: 18px; }
.kz-card-title { font-size: 14.5px; font-weight: 700; letter-spacing: -.01em; color: var(--kz-ink); }
.kz-card-caption { font-size: 11.5px; color: var(--kz-muted); margin-top: 3px; }

.kz-grid-stats { width: 100%; display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 18px; }
.kz-stat { padding: 21px 22px; display: flex; flex-direction: column; justify-content: space-between; min-height: 137px; }
.kz-stat-top { display: flex; align-items: center; justify-content: space-between; }
.kz-stat-label { font-size: 11px; text-transform: uppercase; letter-spacing: .1em; font-weight: 700; color: var(--kz-muted); }
.kz-stat-icon {
  width: 40px; height: 40px; border-radius: 13px;
  display: flex; align-items: center; justify-content: center;
  background: var(--kz-primary-soft); color: var(--kz-primary);
}
.kz-stat-icon .q-icon { font-size: 21px; }
.kz-stat-value { margin-top: 16px; font-size: 27px; line-height: 1.05; font-weight: 750; letter-spacing: -.045em; font-variant-numeric: tabular-nums; color: var(--kz-ink); }
.kz-stat-value.small { font-size: 24px; }
.kz-stat-hint { margin-top: 8px; font-size: 11px; color: var(--kz-muted); }
.kz-stat-income .kz-stat-icon { background: #E7F4F0; color: #0B6B5E; }
.kz-stat-expense .kz-stat-icon { background: #FBF0E3; color: var(--kz-negative); }
.kz-stat-balance .kz-stat-icon { background: #EEF1FA; color: #415B9B; }
.kz-stat-count .kz-stat-icon { background: #F4F1E4; color: #8A6A18; }
.kz-value-negative { color: var(--kz-danger) !important; }
.kz-value-positive { color: var(--kz-positive) !important; }

.kz-dashboard-main { width: 100%; display: grid; grid-template-columns: minmax(0, 1.55fr) minmax(300px, 1fr); gap: 20px; align-items: stretch; }
.kz-chart-wrap { min-height: 330px; }
.kz-chart-empty { min-height: 260px; }

/* ------------------------------------------------------------ empty state */
.kz-empty {
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  text-align: center; padding: 38px 26px; min-height: 220px;
}
.kz-empty-icon {
  width: 54px; height: 54px; border-radius: 17px;
  display: flex; align-items: center; justify-content: center;
  background: #F4F7F3; color: var(--kz-primary); margin-bottom: 15px;
}
.kz-empty-icon .q-icon { font-size: 27px; }
.kz-empty-title { font-size: 16px; font-weight: 700; color: var(--kz-ink); margin-bottom: 5px; }
.kz-empty-text { font-size: 12.5px; line-height: 1.55; color: var(--kz-muted); max-width: 390px; }
.kz-empty-action { margin-top: 18px; }

/* -------------------------------------------------------------- list rows */
.kz-list-head {
  display: grid; align-items: center; gap: 14px; padding: 0 16px 10px;
  font-size: 10px; font-weight: 700; letter-spacing: .11em; text-transform: uppercase; color: #98A39F;
}
.kz-tx-head { grid-template-columns: 106px minmax(0, 1.65fr) minmax(120px, .95fr) 132px 76px; }
.kz-tx-row {
  display: grid; align-items: center; gap: 14px;
  grid-template-columns: 106px minmax(0, 1.65fr) minmax(120px, .95fr) 132px 76px;
  grid-template-areas: "date desc cat amount actions";
  padding: 13px 16px; border-radius: 13px;
  transition: background .14s ease;
}
.kz-tx-row:hover { background: #F8FAF7; }
.kz-tx-row + .kz-tx-row { border-top: 1px solid #EEF1ED; border-radius: 0; }
.kz-tx-date { grid-area: date; font-size: 11.5px; color: var(--kz-muted); font-variant-numeric: tabular-nums; }
.kz-tx-desc { grid-area: desc; min-width: 0; }
.kz-tx-desc-main { font-size: 13px; font-weight: 600; color: var(--kz-ink); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.kz-tx-cat { grid-area: cat; }
.kz-tx-amount { grid-area: amount; text-align: right; font-size: 13px; font-weight: 700; font-variant-numeric: tabular-nums; white-space: nowrap; }
.kz-tx-actions { grid-area: actions; display: flex; justify-content: flex-end; gap: 2px; }
.kz-tx-actions .q-btn { color: #8C9894; }
.kz-tx-actions .q-btn:hover { color: var(--kz-primary); }

.kz-badge {
  display: inline-flex; align-items: center; gap: 5px;
  padding: 4px 8px; border-radius: 7px;
  font-size: 10px; font-weight: 700; letter-spacing: .02em;
  white-space: nowrap;
}
.kz-badge-income { background: #E7F4F0; color: #0B6B5E; }
.kz-badge-expense { background: #FBF0E3; color: #A15C07; }
.kz-badge-planned { background: #F4F1E4; color: #8A6A18; }
.kz-badge-neutral { background: #F1F4F1; color: #5D6B67; }
.kz-badge-dot { width: 5px; height: 5px; border-radius: 50%; background: currentColor; }

.kz-cat-head { grid-template-columns: minmax(0, 1.5fr) 100px 110px 80px; }
.kz-cat-row {
  display: grid; align-items: center; gap: 14px;
  grid-template-columns: minmax(0, 1.5fr) 100px 110px 80px;
  grid-template-areas: "name kind count actions";
  padding: 13px 16px; border-radius: 13px; transition: background .14s ease;
}
.kz-cat-row:hover { background: #F8FAF7; }
.kz-cat-row + .kz-cat-row { border-top: 1px solid #EEF1ED; border-radius: 0; }
.kz-cat-name { grid-area: name; min-width: 0; }
.kz-cat-name-main { font-size: 13px; font-weight: 650; color: var(--kz-ink); }
.kz-cat-name-desc { font-size: 11px; color: var(--kz-muted); margin-top: 2px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.kz-cat-kind { grid-area: kind; }
.kz-cat-count { grid-area: count; font-size: 11.5px; color: var(--kz-muted); }
.kz-cat-actions { grid-area: actions; display: flex; justify-content: flex-end; gap: 2px; }

/* ---------------------------------------------------------------- filters */
.kz-filters { display: grid; grid-template-columns: 150px 150px 150px minmax(180px, 1fr) auto; gap: 12px; align-items: end; width: 100%; }
.kz-filter-actions { display: flex; gap: 8px; align-items: center; padding-bottom: 1px; }
.kz-summary-strip { display: flex; flex-wrap: wrap; gap: 24px; padding: 16px 20px; border-radius: 14px; background: #F8FAF7; border: 1px solid #EDF1EC; }
.kz-summary-item { min-width: 100px; }
.kz-summary-label { font-size: 10px; text-transform: uppercase; letter-spacing: .1em; color: var(--kz-muted); font-weight: 700; }
.kz-summary-value { font-size: 16px; font-weight: 750; margin-top: 2px; font-variant-numeric: tabular-nums; }

/* ----------------------------------------------------------------- forms */
.kz-form { width: 100%; display: flex; flex-direction: column; gap: 14px; }
.kz-form-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
.kz-form-actions { display: flex; justify-content: flex-end; gap: 10px; margin-top: 4px; }
.kz-field .q-field__control { border-radius: 11px !important; }
.kz-field .q-field__control:before { border-color: #D9E1DA; }
.kz-field.q-field--focused .q-field__control:after { border-color: var(--kz-primary); }
.kz-field .q-field__label { font-size: 12.5px; }
.kz-help { font-size: 10.5px; line-height: 1.45; color: var(--kz-muted); }
.kz-form-error {
  font-size: 12px; line-height: 1.45; color: var(--kz-danger);
  background: #FDF1F0; border: 1px solid #F5D3CF;
  border-radius: 9px; padding: 9px 11px;
}
.kz-form-error:empty { display: none; }
.kz-banner-success {
  font-size: 12px; line-height: 1.45; color: #0B6B5E;
  background: #EAF6F2; border: 1px solid #CBE9E0;
  border-radius: 9px; padding: 9px 11px;
}
.kz-dialog-card { width: min(520px, calc(100vw - 32px)); padding: 26px; border-radius: 20px; }
.kz-dialog-title { font-size: 19px; font-weight: 750; letter-spacing: -.02em; }
.kz-dialog-caption { font-size: 12px; color: var(--kz-muted); margin-top: 3px; }

/* ------------------------------------------------------------- auth pages */
.kz-auth { min-height: 100vh; width: 100%; display: grid; grid-template-columns: minmax(360px, .9fr) minmax(460px, 1.1fr); background: var(--kz-bg); }
.kz-auth-brand {
  position: relative; overflow: hidden; display: flex; flex-direction: column; justify-content: space-between;
  padding: 52px 56px; color: #F7FBF9;
  background: linear-gradient(145deg, #083F38 0%, #0C5C51 55%, #127568 100%);
}
.kz-auth-brand::before, .kz-auth-brand::after {
  content: ""; position: absolute; border-radius: 50%; pointer-events: none;
  border: 1px solid rgba(255,255,255,.13);
}
.kz-auth-brand::before { width: 460px; height: 460px; right: -190px; top: -170px; background: radial-gradient(circle at 50% 50%, rgba(200,162,74,.13), transparent 65%); }
.kz-auth-brand::after { width: 330px; height: 330px; left: -170px; bottom: -150px; }
.kz-auth-brand > * { position: relative; z-index: 1; }
.kz-auth-brand .kz-logo { background: rgba(255,255,255,.14); box-shadow: none; border: 1px solid rgba(255,255,255,.22); }
.kz-auth-brand-name { font-size: 20px; font-weight: 750; letter-spacing: -.03em; }
.kz-auth-brand-tag { font-size: 10px; letter-spacing: .16em; text-transform: uppercase; color: rgba(255,255,255,.6); margin-top: 3px; }
.kz-auth-headline { font-size: clamp(32px, 3.4vw, 48px); line-height: 1.08; font-weight: 750; letter-spacing: -.045em; color: #fff; max-width: 500px; }
.kz-auth-headline em { font-style: normal; color: #E8D6A6; }
.kz-auth-copy { font-size: 13.5px; line-height: 1.65; color: rgba(255,255,255,.72); max-width: 420px; margin-top: 16px; }
.kz-auth-features { display: flex; flex-direction: column; gap: 12px; margin-top: 28px; }
.kz-auth-feature { display: flex; align-items: center; gap: 11px; font-size: 12px; color: rgba(255,255,255,.82); }
.kz-auth-feature-icon { width: 27px; height: 27px; border-radius: 8px; background: rgba(255,255,255,.11); display: flex; align-items: center; justify-content: center; }
.kz-auth-feature-icon .q-icon { font-size: 15px; color: #E8D6A6; }
.kz-auth-footnote { font-size: 10.5px; color: rgba(255,255,255,.45); line-height: 1.5; }
.kz-auth-panel { display: flex; align-items: center; justify-content: center; padding: 40px 28px; }
.kz-auth-card { width: 100%; max-width: 430px; padding: 34px 36px 30px; background: var(--kz-surface); border: 1px solid var(--kz-line); border-radius: 24px; box-shadow: var(--kz-shadow); }
.kz-auth-mobile-brand { display: none; align-items: center; gap: 10px; margin-bottom: 24px; }
.kz-auth-title { font-size: 25px; font-weight: 750; letter-spacing: -.035em; line-height: 1.2; }
.kz-auth-subtitle { font-size: 12.5px; color: var(--kz-muted); margin-top: 6px; line-height: 1.5; }
.kz-auth-form { display: flex; flex-direction: column; gap: 14px; margin-top: 24px; }
.kz-auth-meta { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-top: 2px; }
.kz-auth-link { font-size: 11.5px; color: var(--kz-primary); font-weight: 600; text-decoration: none; }
.kz-auth-link:hover { text-decoration: underline; }
.kz-auth-footer { margin-top: 22px; padding-top: 18px; border-top: 1px solid var(--kz-line); font-size: 12px; color: var(--kz-muted); text-align: center; }
.kz-auth-legal { margin-top: 14px; font-size: 10px; line-height: 1.5; color: #98A39F; text-align: center; }
.kz-auth-policy { margin-top: 18px; padding-top: 14px; border-top: 1px solid var(--kz-line); text-align: center; }
.kz-auth-policy-note { margin-top: 5px; font-size: 10px; line-height: 1.45; color: #98A39F; }
.kz-consent { margin-top: 4px; }
.kz-consent .q-checkbox__label { font-size: 11.5px; line-height: 1.45; color: var(--kz-body); }
.kz-consent-link-row { align-items: center; gap: 4px; flex-wrap: wrap; margin-top: -6px; }

/* ----------------------------------------------------------------- legal */
.kz-legal-shell { min-height: 100vh; display: flex; flex-direction: column; background: var(--kz-bg); }
.kz-legal-header {
  position: sticky; top: 0; z-index: 20; display: flex; align-items: center;
  justify-content: space-between; gap: 18px; padding: 14px clamp(18px, 5vw, 56px);
  background: rgba(255, 255, 255, .95); border-bottom: 1px solid var(--kz-line);
  backdrop-filter: blur(14px);
}
.kz-legal-header .kz-logo { width: 36px; height: 36px; flex-basis: 36px; border-radius: 12px; font-size: 18px; }
.kz-legal-main { flex: 1; width: 100%; padding: 34px 18px 60px; display: flex; justify-content: center; }
.kz-legal-doc {
  width: 100%; max-width: 900px; padding: clamp(24px, 4.5vw, 52px);
  background: var(--kz-surface); border: 1px solid var(--kz-line);
  border-radius: 22px; box-shadow: var(--kz-shadow);
}
.kz-legal-title { margin-top: 4px; font-size: clamp(27px, 3.4vw, 38px); line-height: 1.12; font-weight: 760; letter-spacing: -.04em; }
.kz-legal-meta { margin-top: 9px; font-size: 11.5px; color: var(--kz-muted); }
.kz-legal-callout { margin-top: 24px; padding: 15px 17px; border-radius: 13px; background: #EAF6F2; border: 1px solid #CBE9E0; }
.kz-legal-callout-title { font-size: 12.5px; font-weight: 750; color: #0B6B5E; }
.kz-legal-callout-text { margin-top: 4px; font-size: 11.5px; line-height: 1.55; color: #315F57; }
.kz-legal-markdown { margin-top: 26px; }
.kz-legal-markdown h2 { margin: 30px 0 12px; padding-top: 10px; border-top: 1px solid #EEF1ED; font-size: 20px; font-weight: 760; letter-spacing: -.025em; }
.kz-legal-markdown h2:first-child { margin-top: 0; padding-top: 0; border-top: 0; }
.kz-legal-markdown h3 { margin: 20px 0 7px; font-size: 14.5px; font-weight: 720; }
.kz-legal-markdown p { margin: 0 0 11px; font-size: 12.5px; line-height: 1.7; color: var(--kz-body); }
.kz-legal-markdown ul, .kz-legal-markdown ol { margin: 0 0 14px 20px; padding: 0; }
.kz-legal-markdown li { margin: 4px 0; font-size: 12.5px; line-height: 1.65; color: var(--kz-body); }
.kz-legal-markdown strong { color: var(--kz-ink); font-weight: 700; }
.kz-legal-markdown a { color: var(--kz-primary); font-weight: 600; text-decoration: none; }
.kz-legal-markdown a:hover { text-decoration: underline; }
.kz-legal-actions { margin-top: 34px; padding-top: 22px; border-top: 1px solid var(--kz-line); display: flex; justify-content: flex-end; }
.kz-legal-back { min-height: 42px; }
.kz-legal-footer { padding: 20px 18px 28px; text-align: center; font-size: 10.5px; color: var(--kz-muted); }

/* ------------------------------------------------------------- placeholder */
.kz-placeholder { display: flex; flex-direction: column; align-items: flex-start; padding: 34px 36px; width: 100%; }
.kz-placeholder-icon { width: 52px; height: 52px; border-radius: 16px; background: var(--kz-primary-soft); color: var(--kz-primary); display: flex; align-items: center; justify-content: center; margin-bottom: 18px; }
.kz-placeholder-icon .q-icon { font-size: 26px; }
.kz-placeholder-title { font-size: 20px; font-weight: 750; letter-spacing: -.025em; margin-top: 12px; }
.kz-placeholder-text { font-size: 13px; line-height: 1.65; color: var(--kz-muted); max-width: 700px; margin-top: 7px; }
.kz-placeholder-list { margin-top: 18px; display: grid; grid-template-columns: 1fr 1fr; gap: 10px 26px; width: 100%; max-width: 760px; }
.kz-placeholder-item { display: flex; gap: 9px; align-items: flex-start; font-size: 12px; color: var(--kz-body); line-height: 1.45; }
.kz-placeholder-item .q-icon { color: #A7B3AF; font-size: 16px; margin-top: 1px; }

/* --------------------------------------------------------------- profile */
.kz-profile-grid { display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(280px, .75fr); gap: 20px; width: 100%; align-items: start; }
.kz-info-row { display: flex; justify-content: space-between; gap: 20px; padding: 11px 0; border-bottom: 1px solid #EEF1ED; font-size: 12.5px; }
.kz-info-row:last-child { border-bottom: 0; }
.kz-info-label { color: var(--kz-muted); }
.kz-info-value { color: var(--kz-ink); font-weight: 600; text-align: right; }
.kz-status-dot { display: inline-block; width: 6px; height: 6px; border-radius: 50%; background: #1B9A72; margin-right: 6px; }

/* --------------------------------------------------------------- reports */
.kz-report-charts { width: 100%; display: grid; grid-template-columns: 1fr 1fr; gap: 20px; align-items: stretch; }
.kz-report-head {
  display: grid; align-items: center; gap: 14px; padding: 0 16px 10px;
  grid-template-columns: 96px minmax(0, 1.6fr) minmax(150px, .9fr) 130px;
  font-size: 10px; font-weight: 700; letter-spacing: .11em; text-transform: uppercase; color: #98A39F;
}
.kz-report-row {
  display: grid; align-items: center; gap: 14px;
  grid-template-columns: 96px minmax(0, 1.6fr) minmax(150px, .9fr) 130px;
  grid-template-areas: "date desc cat amount";
  padding: 13px 16px; border-radius: 13px; transition: background .14s ease;
}
.kz-report-row:hover { background: #F8FAF7; }
.kz-report-row + .kz-report-row { border-top: 1px solid #EEF1ED; border-radius: 0; }
.kz-report-date { grid-area: date; font-size: 11.5px; color: var(--kz-muted); font-variant-numeric: tabular-nums; }
.kz-report-desc { grid-area: desc; font-size: 13px; font-weight: 600; color: var(--kz-ink); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.kz-report-cat { grid-area: cat; font-size: 10.5px; color: var(--kz-muted); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.kz-report-amount { grid-area: amount; text-align: right; font-size: 13px; font-weight: 700; font-variant-numeric: tabular-nums; white-space: nowrap; }

/* ------------------------------------------------------------- reminders */
.kz-reminder-head {
  display: grid; align-items: center; gap: 14px; padding: 0 16px 10px;
  grid-template-columns: minmax(0, 1.7fr) 150px 120px 96px 100px;
  font-size: 10px; font-weight: 700; letter-spacing: .11em; text-transform: uppercase; color: #98A39F;
}
.kz-reminder-row {
  display: grid; align-items: center; gap: 14px;
  grid-template-columns: minmax(0, 1.7fr) 150px 120px 96px 100px;
  grid-template-areas: "main dates amount status actions";
  padding: 13px 16px; border-radius: 13px; transition: background .14s ease;
}
.kz-reminder-row:hover { background: #F8FAF7; }
.kz-reminder-row + .kz-reminder-row { border-top: 1px solid #EEF1ED; border-radius: 0; }
.kz-reminder-main { grid-area: main; min-width: 0; }
.kz-reminder-title { font-size: 13px; font-weight: 650; color: var(--kz-ink); }
.kz-reminder-desc { font-size: 11px; color: var(--kz-muted); margin-top: 2px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.kz-reminder-dates { grid-area: dates; font-size: 11.5px; color: var(--kz-muted); font-variant-numeric: tabular-nums; }
.kz-reminder-amount { grid-area: amount; text-align: right; font-size: 13px; font-weight: 700; font-variant-numeric: tabular-nums; white-space: nowrap; }
.kz-reminder-status { grid-area: status; }
.kz-reminder-actions { grid-area: actions; display: flex; justify-content: flex-end; gap: 2px; }
.kz-reminder-actions .q-btn { color: #8C9894; }
.kz-reminder-actions .q-btn:hover { color: var(--kz-primary); }
.kz-status-pill { display: inline-flex; align-items: center; padding: 4px 8px; border-radius: 7px; font-size: 10px; font-weight: 700; white-space: nowrap; }
.kz-status-pending { background: #F1F4F1; color: #5D6B67; }
.kz-status-soon { background: #F4F1E4; color: #8A6A18; }
.kz-status-overdue { background: #FDF1F0; color: #B3261E; }
.kz-status-paid { background: #E7F4F0; color: #0B6B5E; }

/* --------------------------------------------------------------- errors */
.kz-error-page { min-height: 100vh; display: flex; align-items: center; justify-content: center; padding: 24px; background: var(--kz-bg); }
.kz-error-card { width: 100%; max-width: 560px; padding: 38px; text-align: center; }
.kz-error-card .kz-placeholder-icon { margin-left: auto; margin-right: auto; }
.kz-error-title { font-size: 21px; font-weight: 750; letter-spacing: -.025em; margin-top: 14px; }

/* ------------------------------------------------------------ responsive */
@media (max-width: 1180px) {
  .kz-grid-stats { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .kz-dashboard-main { grid-template-columns: 1fr; }
  .kz-report-charts { grid-template-columns: 1fr; }
  .kz-filters { grid-template-columns: 1fr 1fr; }
  .kz-filter-search { grid-column: 1 / -1; }
}
@media (max-width: 1100px) {
  .kz-menu-button { display: inline-flex !important; }
  .kz-header-user-name { display: none; }
}
@media (max-width: 980px) {
  .kz-auth { grid-template-columns: 1fr; }
  .kz-auth-brand { display: none; }
  .kz-auth-mobile-brand { display: flex; }
  .kz-auth-panel { min-height: 100vh; padding: 24px 18px; }
  .kz-profile-grid { grid-template-columns: 1fr; }
  .kz-placeholder-list { grid-template-columns: 1fr; }
}
@media (max-width: 760px) {
  .kz-content { padding: 22px 16px 42px; gap: 18px; }
  .kz-page-title { font-size: 25px; }
  .kz-header-date { display: none; }
  .kz-grid-stats { grid-template-columns: 1fr 1fr; gap: 12px; }
  .kz-stat { min-height: 124px; padding: 17px; }
  .kz-stat-value { font-size: 23px; }
  .kz-header { padding: 0 14px !important; }
  .kz-list-head { display: none; }
  .kz-report-head, .kz-reminder-head { display: none; }
  .kz-report-row {
    grid-template-columns: minmax(0, 1fr) auto;
    grid-template-areas: "date amount" "desc desc" "cat cat";
    gap: 5px 12px; padding: 14px 10px;
  }
  .kz-reminder-row {
    grid-template-columns: minmax(0, 1fr) auto;
    grid-template-areas: "main status" "dates dates" "amount actions";
    gap: 6px 12px; padding: 14px 10px;
  }
  .kz-reminder-amount { text-align: left; }
  .kz-reminder-actions { align-self: end; }
  .kz-tx-row {
    grid-template-columns: minmax(0, 1fr) auto;
    grid-template-areas: "date amount" "desc amount" "cat actions";
    gap: 5px 12px; padding: 14px 10px;
  }
  .kz-tx-amount { align-self: center; }
  .kz-tx-actions { align-self: end; }
  .kz-cat-row {
    grid-template-columns: minmax(0, 1fr) auto;
    grid-template-areas: "name actions" "kind count";
    gap: 5px 12px; padding: 14px 10px;
  }
  .kz-cat-actions { align-self: start; }
  .kz-cat-count { text-align: right; }
  .kz-filters { grid-template-columns: 1fr 1fr; gap: 10px; }
  .kz-form-grid { grid-template-columns: 1fr; }
  .kz-auth-card { padding: 28px 22px 24px; }
  .kz-legal-header { padding: 12px 16px; }
  .kz-legal-main { padding: 20px 12px 40px; }
  .kz-legal-doc { padding: 22px 18px; border-radius: 16px; }
  .kz-legal-title { font-size: 27px; }
  .kz-legal-markdown h2 { font-size: 18px; }
  .kz-legal-actions { justify-content: stretch; }
  .kz-legal-back { width: 100%; }
  .kz-page-actions { width: 100%; }
  .kz-page-actions .q-btn { flex: 1; }
  .kz-summary-strip { gap: 16px; }
  .kz-placeholder { padding: 26px 20px; }
}
@media (max-width: 430px) {
  .kz-grid-stats { grid-template-columns: 1fr; }
  .kz-stat { min-height: 112px; }
  .kz-filters { grid-template-columns: 1fr; }
  .kz-filter-search { grid-column: auto; }
}
"""


def apply_theme() -> None:
    """Aplica colores de Quasar y la hoja de estilos de Kaizen a la página."""
    ui.colors(
        primary=PRIMARY,
        secondary=INK,
        accent=ACCENT,
        positive=POSITIVE,
        negative=DANGER,
        warning=NEGATIVE,
        info="#315C9B",
        dark="#14211F",
        dark_page="#0B1513",
    )
    ui.dark_mode(False)
    ui.add_css(THEME_CSS, shared=True)


__all__ = [
    "ACCENT",
    "BACKGROUND",
    "BODY",
    "DANGER",
    "INK",
    "LINE",
    "MUTED",
    "NEGATIVE",
    "POSITIVE",
    "PRIMARY",
    "PRIMARY_DARK",
    "PRIMARY_SOFT",
    "SURFACE",
    "apply_theme",
]
