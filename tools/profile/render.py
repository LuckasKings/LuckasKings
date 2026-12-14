"""Renders animated cyberpunk-console SVG slices and bilingual READMEs for LuckasKings.

Outputs:
  - assets/en/*.svg, assets/en/links/*.svg
  - assets/pt/*.svg, assets/pt/links/*.svg
  - README.md (English default)
  - README.pt-BR.md (Portuguese Brazil mirror)

Every slice is a multiple of 40px tall so the 40x40 grid and outer neon rails align
seamlessly across all full-width, 50%-split, and 25%-split rows. Uses Python stdlib only.
"""

from __future__ import annotations

import html
import json
import math
import pathlib
import textwrap

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
STATS_PATH = HERE / "data" / "stats.json"
ASSETS_ROOT = ROOT / "assets"

W = 880
M = 16
FL = M
FR = W - M
X = 52
RX = FR - 36  # 828

BG = "#03040a"
CARD_BG = "#070c17"
CYAN = "#00d9ff"
MAGENTA = "#ff2bd6"
GREEN = "#3fb950"
AMBER = "#f0b429"
BRIGHT = "#f0fbff"
BODY = "#c9d1d9"
MUTED = "#8b949e"

FONT_STACK = "'JetBrains Mono','Cascadia Code','Fira Code',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

e = html.escape

BASE_CSS = f"""text{{font-family:{FONT_STACK};font-size:14px}}
.dim{{fill:{MUTED}}}.cy{{fill:{CYAN}}}.mg{{fill:{MAGENTA}}}.fg{{fill:{BODY}}}.gr{{fill:{GREEN}}}.am{{fill:{AMBER}}}.wh{{fill:{BRIGHT}}}
@keyframes fadein{{from{{opacity:0;transform:translateX(-6px)}}to{{opacity:1;transform:none}}}}
@keyframes blink{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}
@keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:.3}}}}
.ln{{animation:fadein .4s ease-out both}}
.cursor{{animation:blink 1.05s step-end infinite}}
.dot{{animation:pulse 2s ease-in-out infinite}}"""


def load_stats() -> dict:
    if STATS_PATH.exists():
        return json.loads(STATS_PATH.read_text(encoding="utf-8"))
    return {
        "login": "LuckasKings",
        "member_since": "2022-10-12",
        "public_repos": 4,
        "followers": 2,
        "total_stars": 5,
        "total_forks": 7,
        "contributions_last_year": 66,
        "repos": {
            "conecte_sus": {
                "stars": 5,
                "forks": 7,
                "url": "https://github.com/LuckasKings/conecte_sus",
                "homepage": "https://contecte-sus-lucasleodata.streamlit.app/",
            },
            "studyathon_2026": {
                "stars": 0,
                "forks": 0,
                "url": "https://github.com/LuckasKings/studyathon_2026",
                "homepage": "https://studyathon-2026-coracao-gauderio.streamlit.app/",
            },
        },
    }


def base_defs(grid_x: int = 0, extra_defs: str = "") -> str:
    x_attr = f' x="{grid_x}"' if grid_x else ""
    return f"""<pattern id="grid"{x_attr} width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="{CYAN}" stroke-opacity=".06"/></pattern>
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>
<filter id="g" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="4"/></filter>
{extra_defs}"""


def slice_full(
    h: int,
    body: str,
    *,
    title: str,
    desc: str,
    top: bool = False,
    bottom: bool = False,
    css: str = "",
    defs: str = "",
) -> str:
    assert h % 40 == 0, f"Height {h} must be multiple of 40"
    y0 = M if top else 0
    y1 = h - M if bottom else h
    rails = f"M{FL} {y0}V{y1}M{FR} {y0}V{y1}"
    if top:
        rails += f"M{FL} {y0}H{FR}"
    if bottom:
        rails += f"M{FL} {y1}H{FR}"

    gy0 = y0 if top else -40
    gy1 = y1 if bottom else h + 40
    glow_path = (
        f"M{FL} {gy0}V{gy1}M{FR} {gy0}V{gy1}"
        + (f"M{FL} {y0}H{FR}" if top else "")
        + (f"M{FL} {y1}H{FR}" if bottom else "")
    )
    corners = ""
    if top:
        corners += f'<path d="M{FL-7} {y0+18}V{y0-7}H{FL+18}"/><path d="M{FR-18} {y0-7}H{FR+7}V{y0+18}"/>'
    if bottom:
        corners += f'<path d="M{FL-7} {y1-18}V{y1+7}H{FL+18}"/><path d="M{FR-18} {y1+7}H{FR+7}V{y1-18}"/>'

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-labelledby="t d">
<title id="t">{e(title)}</title>
<desc id="d">{e(desc)}</desc>
<style>
{BASE_CSS}
{css}
@media (prefers-reduced-motion:reduce){{*,*::before,*::after{{animation:none!important}}}}
</style>
<defs>
{base_defs(0, defs)}
</defs>
<path d="{glow_path}" fill="none" stroke="{CYAN}" stroke-width="3" opacity=".55" filter="url(#glow)"/>
<rect x="{FL}" y="{y0}" width="{FR-FL}" height="{y1-y0}" fill="{BG}"/>
<rect x="{FL}" y="{y0}" width="{FR-FL}" height="{y1-y0}" fill="url(#grid)"/>
{body}
<path d="{rails}" fill="none" stroke="{CYAN}" stroke-width="1.2"/>
<g fill="none" stroke="{CYAN}" stroke-width="2">{corners}</g>
</svg>
"""


def slice_half(
    col: int,
    h: int,
    body: str,
    *,
    title: str,
    desc: str,
    css: str = "",
    defs: str = "",
) -> str:
    """col=0 (left 440px) or col=1 (right 440px)."""
    assert h % 40 == 0, f"Height {h} must be multiple of 40"
    sw = 440
    if col == 0:
        rx, rw = FL, sw - FL  # 16 .. 440
        rail_x = FL
    else:
        rx, rw = 0, sw - FL  # 0 .. 424
        rail_x = sw - FL
    rail = f"M{rail_x} 0V{h}"
    glow = f"M{rail_x} -40V{h+40}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{sw}" height="{h}" viewBox="0 0 {sw} {h}" role="img" aria-labelledby="t d">
<title id="t">{e(title)}</title>
<desc id="d">{e(desc)}</desc>
<style>
{BASE_CSS}
{css}
@media (prefers-reduced-motion:reduce){{*,*::before,*::after{{animation:none!important}}}}
</style>
<defs>
{base_defs(0, defs)}
</defs>
<path d="{glow}" fill="none" stroke="{CYAN}" stroke-width="3" opacity=".55" filter="url(#glow)"/>
<rect x="{rx}" y="0" width="{rw}" height="{h}" fill="{BG}"/>
<rect x="{rx}" y="0" width="{rw}" height="{h}" fill="url(#grid)"/>
{body}
<path d="{rail}" fill="none" stroke="{CYAN}" stroke-width="1.2"/>
</svg>
"""


def slice_quarter(
    col: int,
    h: int,
    body: str,
    *,
    title: str,
    desc: str,
    css: str = "",
    defs: str = "",
) -> str:
    """col in 0..3 for 4x 220px tiles."""
    assert h % 40 == 0, f"Height {h} must be multiple of 40"
    sw = 220
    grid_x = 20 if (col % 2 == 1) else 0
    if col == 0:
        rx, rw = FL, sw - FL
        rail_x = FL
    elif col == 3:
        rx, rw = 0, sw - FL
        rail_x = sw - FL
    else:
        rx, rw = 0, sw
        rail_x = None

    glow_el = (
        f'<path d="M{rail_x} -40V{h+40}" fill="none" stroke="{CYAN}" stroke-width="3" opacity=".55" filter="url(#glow)"/>'
        if rail_x is not None
        else ""
    )
    rail_el = (
        f'<path d="M{rail_x} 0V{h}" fill="none" stroke="{CYAN}" stroke-width="1.2"/>'
        if rail_x is not None
        else ""
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{sw}" height="{h}" viewBox="0 0 {sw} {h}" role="img" aria-labelledby="t d">
<title id="t">{e(title)}</title>
<desc id="d">{e(desc)}</desc>
<style>
{BASE_CSS}
{css}
@media (prefers-reduced-motion:reduce){{*,*::before,*::after{{animation:none!important}}}}
</style>
<defs>
{base_defs(grid_x, defs)}
</defs>
{glow_el}
<rect x="{rx}" y="0" width="{rw}" height="{h}" fill="{BG}"/>
<rect x="{rx}" y="0" width="{rw}" height="{h}" fill="url(#grid)"/>
{body}
{rail_el}
</svg>
"""


def heading(y: int, name: str, counter: str) -> str:
    return f"""<text x="{X}" y="{y}" font-weight="700" fill="{CYAN}" filter="url(#g)" opacity=".75" style="font-size:19px">~/</text>
<text x="{X}" y="{y}" font-weight="700" style="font-size:19px"><tspan class="cy">~/</tspan><tspan class="wh">{e(name)}</tspan></text>
<text x="{RX}" y="{y}" text-anchor="end" letter-spacing="2" fill="#6e7681" style="font-size:11px">{e(counter)}</text>
<line x1="{X}" y1="{y+13}" x2="{RX}" y2="{y+13}" stroke="{CYAN}" stroke-opacity=".35"/>
<line x1="{X}" y1="{y+13}" x2="{X+130}" y2="{y+13}" stroke="{CYAN}" stroke-width="2"/>
<line x1="{X}" y1="{y+13}" x2="{X+130}" y2="{y+13}" stroke="{CYAN}" stroke-width="3" filter="url(#g)"/>"""


# ---------------------------------------------------------------------------
# Language Content Specifications
# ---------------------------------------------------------------------------

COPY = {
    "en": {
        "lang": "en",
        "title_name": "Lucas Leonardo Ciaramella Reis",
        "sys_left": "SYS://DATA-LAB // NODE:LUCKASKINGS",
        "sys_right": "ONLINE · PORTO ALEGRE, BR",
        "whoami": "$ whoami",
        "role_line": "senior data analyst · analytics engineer · health-tech ai",
        "exp_line": "+8 yrs in BI, SQL, Python ETL & clinical decision systems",
        "edu_line": "MBA Data Science & Analytics (USP/Esalq) · B.Sc. Economics (UFRGS)",
        "motto_prefix": "turning raw datasets into ",
        "motto_accent": "CLINICAL & BUSINESS IMPACT",
        "lang_en_label": "ENGLISH (US)",
        "lang_en_sub": "ACTIVE PROFILE",
        "lang_pt_label": "PORTUGUÊS (BR)",
        "lang_pt_sub": "SWITCH TO PT-BR",
        "portfolio_cta_left": "INTERACTIVE PORTFOLIO // CASE STUDIES, 300-DPI FIGURES & CV",
        "portfolio_cta_right": "luckaskings.github.io  >>",
        "links_heading": "uplinks",
        "links_counter": "01 // CHANNELS",
        "tiles": [
            ("linkedin", "LinkedIn", "in/lucasleonardodata", CYAN),
            ("email", "E-mail", "llcreis@hotmail.com", MAGENTA),
            ("conecte-sus", "Conecte SUS", "live clinical ai app", GREEN),
            ("studyathon", "Study-a-thon", "live rwe dashboard", AMBER),
        ],
        "stats_heading": "impact_telemetry",
        "stats_counter": "02 // VERIFIED METRICS",
        "kpis": [
            ("8+ YRS", "DATA & BI EXPERIENCE", CYAN),
            ("120+", "DASHBOARDS SHIPPED", GREEN),
            ("60+", "ETL & QA AUTOMATIONS", MAGENTA),
            ("38.3M+", "HOSPITALIZATIONS MODELED", AMBER),
        ],
        "bars_title": "CORE CAPABILITY MATRIX // PRODUCTION TELEMETRY",
        "bars": [
            ("SQL, DuckDB & Data Modeling", 0.96, "96%", CYAN),
            ("Python ETL, Pandas & QA Automation", 0.94, "94%", GREEN),
            ("Power BI, DAX & Executive Storytelling", 0.96, "96%", AMBER),
            ("Clinical ML, Econometrics & MLOps", 0.88, "88%", MAGENTA),
        ],
        "gh_live_fmt": "GITHUB LIVE // {repos} public repos · {stars} stars · {forks} forks · {contribs} contributions (12m) · member since {since}",
        "pulse_heading": "data_pipeline_pulse",
        "pulse_counter": "03 // LIVE ARCHITECTURE",
        "pipeline_nodes": [
            ("01. INGEST", "DataSUS · SQL · APIs", CYAN),
            ("02. ENGINEER", "DuckDB · Python · QA", GREEN),
            ("03. MODEL", "LightGBM · Econometrics", MAGENTA),
            ("04. IMPACT", "Power BI · Streamlit", AMBER),
        ],
        "pulse_wave_label": "SUS CARDIAC & CLINICAL TELEMETRY STREAM // CONTINUOUS MLOps",
        "projects_heading": "featured_projects",
        "projects_counter": "04 // PINNED SYSTEMS",
        "proj_conecte": {
            "badge": "LIVE MLOPS · V6",
            "title": "Conecte SUS",
            "subtitle": "SIH/SUS Lakehouse & Clinical AI",
            "metrics": "38.3M+ rows · ROC 0.911 · 27 UFs",
            "desc": "End-to-end SIH/SUS lakehouse & calibrated LightGBM V6 predicting mortality and 15d+ stay with biweekly MLOps.",
            "tags": ["Python", "DuckDB", "LightGBM", "Streamlit"],
            "launch": "LAUNCH LIVE STREAMLIT APP  >>",
        },
        "proj_studyathon": {
            "badge": "RWE · TEAM 03",
            "title": "Study-a-thon 2026",
            "subtitle": "SUS Cardiac Budget & Pharmacoeconomics",
            "metrics": "460.6k adults · R$921.9M · ATO",
            "desc": "Longitudinal RWE across 460k adults proving 92.8% Top-5% transience and cardioprotective CEAF impact in SUS.",
            "tags": ["Econometrics", "DuckDB", "Plotly", "Streamlit"],
            "launch": "LAUNCH RWE DASHBOARD  >>",
        },
        "exp_heading": "career_&_academic_log",
        "exp_counter": "05 // TIMELINE",
        "roles": [
            ("2024–NOW", "Eficiência Hospitalista", "Senior Data Analyst", "-70% insight time · -85% manual ETL (120h/mo) · -3d avg stay", True, CYAN),
            ("2021–2023", "Stefani Transportes", "Data Analyst Jr/Mid", "-90% batch distance calc (R$45k/yr) · reports 24h->4h", False, GREEN),
            ("2020–2021", "CG Contadores", "Junior Data Analyst", "-60% processing time · -8d close · 98% anomaly detection", False, MAGENTA),
            ("2018–2019", "Banrisul", "Data & BI Intern", "-75% reporting time · R$120k/yr impact · Power BI 10 areas", False, AMBER),
        ],
        "edu_strip": "ACADEMIC // MBA Data Science & Analytics · USP/Esalq (2025–27) | B.Sc. Economics · UFRGS (2016–24)",
        "stack_heading": "tech_stack",
        "stack_counter": "06 // TOOLKIT",
        "stack_rows": [
            ("LANGUAGES & QUERY", "Python · SQL (T-SQL / DuckDB / PostgreSQL) · R · DAX", CYAN),
            ("DATA ENGINEERING", "Pandas · Polars · Apache Airflow · Hive Parquet · ETL QA", GREEN),
            ("BI & VISUALIZATION", "Power BI · Streamlit · Plotly · Matplotlib · Excel", AMBER),
            ("ML & ECONOMETRICS", "LightGBM · Scikit-Learn · Overlap Weights · Two-Part GLM", MAGENTA),
            ("CLOUD & MLOPS", "GCP · GitHub Actions · Champion/Challenger · Git", CYAN),
        ],
        "footer_left": "CONNECTION ACTIVE // PORTO ALEGRE, RS · READY FOR HIGH-IMPACT DATA CHALLENGES",
        "footer_right": "LUCKASKINGS // EOF",
    },
    "pt": {
        "lang": "pt",
        "title_name": "Lucas Leonardo Ciaramella Reis",
        "sys_left": "SYS://DATA-LAB // NO:LUCKASKINGS",
        "sys_right": "ONLINE · PORTO ALEGRE, RS",
        "whoami": "$ whoami",
        "role_line": "analista de dados sênior · analytics engineer · ia em saúde",
        "exp_line": "+8 anos em BI, SQL, ETL em Python e sistemas de decisão clínica",
        "edu_line": "MBA Data Science & Analytics (USP/Esalq) · Economia (UFRGS)",
        "motto_prefix": "convertendo dados brutos em ",
        "motto_accent": "IMPACTO CLÍNICO E DE NEGÓCIO",
        "lang_en_label": "ENGLISH (US)",
        "lang_en_sub": "MUDAR PARA INGLÊS",
        "lang_pt_label": "PORTUGUÊS (BR)",
        "lang_pt_sub": "PERFIL ATIVO",
        "portfolio_cta_left": "PORTFÓLIO INTERATIVO // ESTUDOS DE CASO, FIGURAS 300-DPI & CV",
        "portfolio_cta_right": "luckaskings.github.io  >>",
        "links_heading": "conexoes",
        "links_counter": "01 // CANAIS",
        "tiles": [
            ("linkedin", "LinkedIn", "in/lucasleonardodata", CYAN),
            ("email", "E-mail", "llcreis@hotmail.com", MAGENTA),
            ("conecte-sus", "Conecte SUS", "app clínico ao vivo", GREEN),
            ("studyathon", "Study-a-thon", "painel rwe ao vivo", AMBER),
        ],
        "stats_heading": "telemetria_de_impacto",
        "stats_counter": "02 // MÉTRICAS REAIS",
        "kpis": [
            ("8+ ANOS", "EXPERIÊNCIA EM DADOS", CYAN),
            ("120+", "DASHBOARDS ENTREGUES", GREEN),
            ("60+", "AUTOMAÇÕES ETL & QA", MAGENTA),
            ("38.3M+", "INTERNAÇÕES MODELADAS", AMBER),
        ],
        "bars_title": "MATRIZ DE COMPETÊNCIAS // TELEMETRIA EM PRODUÇÃO",
        "bars": [
            ("SQL, DuckDB & Modelagem de Dados", 0.96, "96%", CYAN),
            ("Python ETL, Pandas & Qualidade (QA)", 0.94, "94%", GREEN),
            ("Power BI, DAX & Storytelling Executivo", 0.96, "96%", AMBER),
            ("ML Clínico, Econometria & MLOps", 0.88, "88%", MAGENTA),
        ],
        "gh_live_fmt": "GITHUB AO VIVO // {repos} repos públicos · {stars} stars · {forks} forks · {contribs} contribuições (12m) · desde {since}",
        "pulse_heading": "pulso_pipeline_dados",
        "pulse_counter": "03 // ARQUITETURA ATIVA",
        "pipeline_nodes": [
            ("01. INGESTÃO", "DataSUS · SQL · APIs", CYAN),
            ("02. ENGENHARIA", "DuckDB · Python · QA", GREEN),
            ("03. MODELAGEM", "LightGBM · Econometria", MAGENTA),
            ("04. IMPACTO", "Power BI · Streamlit", AMBER),
        ],
        "pulse_wave_label": "FLUXO DE TELEMETRIA CLÍNICA & CARDÍACA NO SUS // MLOPS CONTÍNUO",
        "projects_heading": "projetos_em_destaque",
        "projects_counter": "04 // SISTEMAS FIXADOS",
        "proj_conecte": {
            "badge": "MLOPS ATIVO · V6",
            "title": "Conecte SUS",
            "subtitle": "Lakehouse SIH/SUS & IA Hospitalar",
            "metrics": "38.3M+ linhas · ROC 0.911 · 27 UFs",
            "desc": "Lakehouse SIH/SUS ponta a ponta e LightGBM V6 calibrado prevendo óbito e permanência 15d+ com MLOps quinzenal.",
            "tags": ["Python", "DuckDB", "LightGBM", "Streamlit"],
            "launch": "ABRIR APP STREAMLIT AO VIVO  >>",
        },
        "proj_studyathon": {
            "badge": "RWE · TIME 03",
            "title": "Study-a-thon 2026",
            "subtitle": "Orçamento Cardíaco SUS & Farmacoeconomia",
            "metrics": "460.6k adultos · R$921.9M · ATO",
            "desc": "Estudo RWE longitudinal (460k adultos) provando 92,8% de transitoriedade no Top 5% e proteção do CEAF no SUS.",
            "tags": ["Econometria", "DuckDB", "Plotly", "Streamlit"],
            "launch": "ABRIR PAINEL RWE AO VIVO  >>",
        },
        "exp_heading": "trajetoria_e_formacao",
        "exp_counter": "05 // LINHA DO TEMPO",
        "roles": [
            ("2024–ATUAL", "Eficiência Hospitalista", "Analista de Dados Sênior", "-70% tempo de insight · -85% ETL manual (120h/mês) · -3d internação", True, CYAN),
            ("2021–2023", "Stefani Transportes", "Analista de Dados Jr/Pl", "-90% cálculo de rotas (R$45k/ano) · relatórios de 24h para 4h", False, GREEN),
            ("2020–2021", "CG Contadores", "Analista de Dados Jr", "-60% tempo de processo · -8d fechamento · 98% detecção anomalias", False, MAGENTA),
            ("2018–2019", "Banrisul", "Estagiário Dados & BI", "-75% tempo de relatórios · R$120k/ano · Power BI em 10 áreas", False, AMBER),
        ],
        "edu_strip": "FORMAÇÃO // MBA Data Science & Analytics · USP/Esalq (2025–27) | Economia · UFRGS (2016–24)",
        "stack_heading": "stack_tecnologica",
        "stack_counter": "06 // FERRAMENTAS",
        "stack_rows": [
            ("LINGUAGENS & SQL", "Python · SQL (T-SQL / DuckDB / PostgreSQL) · R · DAX", CYAN),
            ("ENGENHARIA DE DADOS", "Pandas · Polars · Apache Airflow · Hive Parquet · ETL QA", GREEN),
            ("BI & VISUALIZAÇÃO", "Power BI · Streamlit · Plotly · Matplotlib · Excel", AMBER),
            ("ML & ECONOMETRIA", "LightGBM · Scikit-Learn · Overlap Weights · GLM Two-Part", MAGENTA),
            ("CLOUD & MLOPS", "GCP · GitHub Actions · Champion/Challenger · Git", CYAN),
        ],
        "footer_left": "CONEXÃO ATIVA // PORTO ALEGRE, RS · PRONTO PARA DESAFIOS DE DADOS DE ALTO IMPACTO",
        "footer_right": "LUCKASKINGS // EOF",
    },
}


# ---------------------------------------------------------------------------
# Slice Builders
# ---------------------------------------------------------------------------

def build_header(c: dict) -> str:
    h = 360
    css = """@keyframes type{from{width:0}to{width:130px}}
@keyframes flicker{0%{opacity:0}10%{opacity:1}15%{opacity:.25}24%{opacity:1}32%{opacity:.4}42%,100%{opacity:1}}
@keyframes gm{0%,92%,100%{transform:translate(0,0)}93%{transform:translate(5px,-1px)}95%{transform:translate(-3px,1px)}97%{transform:translate(2px,0)}}
@keyframes gc{0%,92%,100%{transform:translate(0,0)}93%{transform:translate(-5px,1px)}95%{transform:translate(4px,-1px)}97%{transform:translate(-2px,0)}}
.typing{animation:type .75s steps(8) .25s both}
.name{animation:flicker .95s linear .95s both}
.gm{animation:gm 6s linear 2s infinite}
.gc{animation:gc 6s linear 2s infinite}"""

    defs = f"""<pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" fill-opacity=".24"/></pattern>
<filter id="tglow" x="-5%" y="-40%" width="110%" height="180%"><feGaussianBlur stdDeviation="8"/></filter>
<clipPath id="typeclip"><rect class="typing" x="{X}" y="76" width="130" height="30"/></clipPath>"""

    name = c["title_name"].upper()
    body = f"""<rect x="{FL}" y="{M}" width="{FR-FL}" height="34" fill="{CYAN}" fill-opacity=".06"/>
<line x1="{FL}" y1="{M+34}" x2="{FR}" y2="{M+34}" stroke="{CYAN}" stroke-opacity=".3"/>
<text x="{X}" y="{M+22}" font-weight="700" class="cy" style="font-size:12px;letter-spacing:1.2px">{e(c['sys_left'])}</text>
<circle cx="{RX-195}" cy="{M+18}" r="4" fill="{GREEN}" class="dot"/>
<circle cx="{RX-195}" cy="{M+18}" r="4" fill="{GREEN}" filter="url(#g)" class="dot"/>
<text x="{RX}" y="{M+22}" text-anchor="end" class="gr" style="font-size:11.5px;letter-spacing:1px">{e(c['sys_right'])}</text>

<g clip-path="url(#typeclip)">
  <text x="{X}" y="97" font-weight="700" class="gr" style="font-size:14px">{e(c['whoami'])}<tspan class="cursor">_</tspan></text>
</g>

<g class="name">
  <text x="{X}" y="156" font-weight="800" fill="{CYAN}" opacity=".35" filter="url(#tglow)" style="font-size:34px;letter-spacing:1.2px">{e(name)}</text>
  <text x="{X}" y="156" font-weight="800" fill="{MAGENTA}" opacity=".55" class="gm" style="font-size:34px;letter-spacing:1.2px">{e(name)}</text>
  <text x="{X}" y="156" font-weight="800" fill="{CYAN}" opacity=".55" class="gc" style="font-size:34px;letter-spacing:1.2px">{e(name)}</text>
  <text x="{X}" y="156" font-weight="800" class="wh" style="font-size:34px;letter-spacing:1.2px">{e(name)}</text>
</g>

<line x1="{X}" y1="176" x2="{RX}" y2="176" stroke="{CYAN}" stroke-opacity=".28"/>
<line x1="{X}" y1="176" x2="{X+210}" y2="176" stroke="{MAGENTA}" stroke-width="2"/>

<g class="ln" style="animation-delay:.35s">
  <text x="{X}" y="208" font-weight="700" class="cy" style="font-size:14px">&gt; <tspan class="wh">{e(c['role_line'])}</tspan></text>
</g>
<g class="ln" style="animation-delay:.5s">
  <text x="{X}" y="236" class="fg" style="font-size:13.5px"><tspan class="dim">// </tspan>{e(c['exp_line'])}</text>
</g>
<g class="ln" style="animation-delay:.65s">
  <text x="{X}" y="264" class="fg" style="font-size:13.5px"><tspan class="dim">// </tspan>{e(c['edu_line'])}</text>
</g>
<g class="ln" style="animation-delay:.8s">
  <text x="{X}" y="298" class="dim" style="font-size:13px">{e(c['motto_prefix'])}<tspan font-weight="700" class="mg">{e(c['motto_accent'])}</tspan></text>
</g>

<rect x="{FL}" y="{M}" width="{FR-FL}" height="{h-M}" fill="url(#scan)" pointer-events="none"/>"""

    return slice_full(
        h,
        body,
        title=f"{c['title_name']} — Data & Analytics Profile",
        desc=f"{c['role_line']}. {c['exp_line']}.",
        top=True,
        css=css,
        defs=defs,
    )


def build_lang_tab(active_lang: str, tab_lang: str, c: dict) -> str:
    """50%-split language toggle bar (440x40)."""
    h = 40
    is_active = active_lang == tab_lang
    col = 0 if tab_lang == "en" else 1
    bx = X if col == 0 else 10
    bw = 378
    label = c["lang_en_label"] if tab_lang == "en" else c["lang_pt_label"]
    sub = c["lang_en_sub"] if tab_lang == "en" else c["lang_pt_sub"]
    accent = CYAN if is_active else MUTED
    fill_op = ".12" if is_active else ".03"
    stroke_op = ".85" if is_active else ".30"
    dot_el = (
        f'<circle cx="{bx+18}" cy="20" r="4" fill="{GREEN}" class="dot"/>'
        f'<circle cx="{bx+18}" cy="20" r="4" fill="{GREEN}" filter="url(#g)" class="dot"/>'
        if is_active
        else f'<circle cx="{bx+18}" cy="20" r="3.5" fill="none" stroke="{MUTED}" stroke-width="1.2"/>'
    )
    body = f"""<path d="M{bx} 5H{bx+bw-10}L{bx+bw} 15V35H{bx}Z" fill="{accent}" fill-opacity="{fill_op}"/>
<path d="M{bx} 5H{bx+bw-10}L{bx+bw} 15V35H{bx}Z" fill="none" stroke="{accent}" stroke-opacity="{stroke_op}"/>
{dot_el}
<text x="{bx+32}" y="24" font-weight="700" fill="{BRIGHT if is_active else BODY}" style="font-size:12px">{e(label)}</text>
<text x="{bx+bw-14}" y="24" text-anchor="end" fill="{CYAN if is_active else MUTED}" style="font-size:10.5px;letter-spacing:1px">{e(sub)}</text>"""
    return slice_half(col, h, body, title=label, desc=sub)


def build_portfolio_cta(c: dict) -> str:
    """Full-width 880x40 clickable neon banner linking to luckaskings.github.io."""
    h = 40
    body = f"""<path d="M{X} 4H{RX-10}L{RX} 14V36H{X}Z" fill="{MAGENTA}" fill-opacity=".1"/>
<path d="M{X} 4H{RX-10}L{RX} 14V36H{X}Z" fill="none" stroke="{MAGENTA}" stroke-opacity=".75"/>
<circle cx="{X+18}" cy="20" r="3.5" fill="{GREEN}" class="dot"/>
<circle cx="{X+18}" cy="20" r="3.5" fill="{GREEN}" filter="url(#g)" class="dot"/>
<text x="{X+32}" y="24" font-weight="700" class="wh" style="font-size:11.5px;letter-spacing:.7px">{e(c['portfolio_cta_left'])}</text>
<text x="{RX-16}" y="24" text-anchor="end" font-weight="700" class="mg" style="font-size:11.5px;letter-spacing:.8px">{e(c['portfolio_cta_right'])}</text>"""
    return slice_full(h, body, title=c["portfolio_cta_left"], desc=c["portfolio_cta_right"])


def build_links_header(c: dict) -> str:
    h = 80
    body = heading(52, c["links_heading"], c["links_counter"])
    return slice_full(h, body, title=c["links_heading"], desc=c["links_counter"])


def _tile_icon(kind: str, x: int, y: int, color: str) -> str:
    if kind == "linkedin":
        return f"""<rect x="{x}" y="{y}" width="18" height="18" rx="3" fill="{color}"/>
<text x="{x+9}" y="{y+13.5}" text-anchor="middle" font-weight="700" fill="{BG}" style="font-size:11.5px">in</text>"""
    if kind == "email":
        return f"""<rect x="{x}" y="{y+2}" width="20" height="14" rx="2" fill="none" stroke="{color}" stroke-width="1.6"/>
<path d="M{x+1} {y+3}L{x+10} {y+10}L{x+19} {y+3}" fill="none" stroke="{color}" stroke-width="1.6"/>"""
    if kind == "conecte-sus":
        return f"""<rect x="{x}" y="{y}" width="18" height="18" rx="3" fill="{color}" fill-opacity=".18" stroke="{color}" stroke-width="1.3"/>
<path d="M{x+3} {y+10}H{x+6}L{x+8} {y+5}L{x+11} {y+14}L{x+13} {y+8}H{x+16}" fill="none" stroke="{color}" stroke-width="1.6"/>"""
    # studyathon
    return f"""<rect x="{x}" y="{y}" width="18" height="18" rx="3" fill="{color}" fill-opacity=".18" stroke="{color}" stroke-width="1.3"/>
<path d="M{x+4} {y+14}V{y+9}M{x+9} {y+14}V{y+5}M{x+14} {y+14}V{y+7}" stroke="{color}" stroke-width="2" stroke-linecap="round"/>"""


def build_link_tile(col: int, tile: tuple[str, str, str, str]) -> str:
    """25%-split tile (220x80). Card width=178px, gap=32px across seams."""
    kind, label, sub, color = tile
    h = 80
    bx = [36, 26, 16, 6][col]
    bw = 178
    icon = _tile_icon(kind, bx + 12, 22, color)
    body = f"""<g class="ln" style="animation-delay:{0.18 + col*0.08:.2f}s">
<path d="M{bx} 12H{bx+bw-12}L{bx+bw} 24V68H{bx}Z" fill="{color}" fill-opacity=".06"/>
<path d="M{bx} 12H{bx+bw-12}L{bx+bw} 24V68H{bx}Z" fill="none" stroke="{color}" stroke-opacity=".55"/>
<path d="M{bx+bw-12} 12L{bx+bw} 24" stroke="{color}" stroke-width="2"/>
<circle cx="{bx+bw-18}" cy="58" r="2.5" fill="{color}" class="dot"/>
{icon}
<text x="{bx+38}" y="35" font-weight="700" fill="{color}" style="font-size:13px">{e(label)}</text>
<text x="{bx+12}" y="57" class="dim" style="font-size:10.5px">{e(sub)}</text>
</g>"""
    return slice_quarter(col, h, body, title=label, desc=sub)


def build_stats(c: dict, stats: dict) -> str:
    h = 360
    css = """@keyframes growbar{from{transform:scaleX(0)}to{transform:scaleX(1)}}
.barfill{transform-box:fill-box;transform-origin:left center;animation:growbar 1.1s cubic-bezier(.22,1,.36,1) .35s both}"""

    parts = [heading(52, c["stats_heading"], c["stats_counter"])]

    # 4 KPI cards across 776px (X=52..828): 4 * 182 + 3 * 16 = 776
    kw, kgap = 182, 16
    ky = 84
    for i, (val, lbl, color) in enumerate(c["kpis"]):
        kx = X + i * (kw + kgap)
        parts.append(
            f"""<g class="ln" style="animation-delay:{0.2 + i*0.08:.2f}s">
<path d="M{kx} {ky}H{kx+kw-12}L{kx+kw} {ky+12}V{ky+76}H{kx}Z" fill="{CARD_BG}"/>
<path d="M{kx} {ky}H{kx+kw-12}L{kx+kw} {ky+12}V{ky+76}H{kx}Z" fill="{color}" fill-opacity=".05" stroke="{color}" stroke-opacity=".55"/>
<text x="{kx+16}" y="{ky+36}" font-weight="800" fill="{color}" filter="url(#g)" opacity=".5" style="font-size:26px">{e(val)}</text>
<text x="{kx+16}" y="{ky+36}" font-weight="800" fill="{BRIGHT}" style="font-size:26px">{e(val)}</text>
<text x="{kx+16}" y="{ky+60}" font-weight="700" fill="{color}" style="font-size:10px;letter-spacing:.7px">{e(lbl)}</text>
</g>"""
        )

    # Animated capability matrix bars
    parts.append(
        f'<text x="{X}" y="190" font-weight="700" class="dim" style="font-size:11px;letter-spacing:1.4px">{e(c["bars_title"])}</text>'
    )
    bar_x = 390
    bar_w = 386
    for idx, (label, ratio, pct_txt, color) in enumerate(c["bars"]):
        by = 218 + idx * 28
        fill_w = int(round(bar_w * ratio))
        parts.append(
            f"""<g class="ln" style="animation-delay:{0.35 + idx*0.1:.2f}s">
<text x="{X}" y="{by}" class="fg" style="font-size:12.5px">{e(label)}</text>
<rect x="{bar_x}" y="{by-10}" width="{bar_w}" height="10" rx="2" fill="{CARD_BG}" stroke="{color}" stroke-opacity=".28"/>
<rect x="{bar_x}" y="{by-10}" width="{fill_w}" height="10" rx="2" fill="{color}" fill-opacity=".8" class="barfill"/>
<text x="{RX}" y="{by}" text-anchor="end" font-weight="700" fill="{color}" style="font-size:12px">{e(pct_txt)}</text>
</g>"""
        )

    gh_line = c["gh_live_fmt"].format(
        repos=stats.get("public_repos", 4),
        stars=stats.get("total_stars", 5),
        forks=stats.get("total_forks", 7),
        contribs=stats.get("contributions_last_year", 66),
        since=stats.get("member_since", "2022-10-12"),
    )
    parts.append(
        f"""<rect x="{X}" y="322" width="{RX-X}" height="24" rx="3" fill="{CYAN}" fill-opacity=".05" stroke="{CYAN}" stroke-opacity=".28"/>
<circle cx="{X+14}" cy="334" r="3.5" fill="{GREEN}" class="dot"/>
<text x="{X+26}" y="338" class="cy" style="font-size:11px">{e(gh_line)}</text>"""
    )

    return slice_full(h, "\n".join(parts), title=c["stats_heading"], desc=gh_line, css=css)


def build_data_pulse(c: dict) -> str:
    """880x280 animated data engineering & clinical telemetry waveform slice."""
    h = 280
    css = """@keyframes flow{from{stroke-dashoffset:48}to{stroke-dashoffset:0}}
@keyframes ecg{0%{stroke-dashoffset:820}100%{stroke-dashoffset:0}}
@keyframes eq{0%,100%{transform:scaleY(.35)}50%{transform:scaleY(1)}}
.flow{stroke-dasharray:10 14;animation:flow 1.4s linear infinite}
.ecg{stroke-dasharray:820;animation:ecg 4.2s linear infinite}
.eqbar{transform-box:fill-box;transform-origin:bottom center;animation:eq 2.2s ease-in-out infinite}"""

    parts = [heading(52, c["pulse_heading"], c["pulse_counter"])]

    # 4 connected pipeline nodes across X=52..828 (776px): node w=170, gap=32 -> 4*170 + 3*32 = 776
    nw, nh, ngap = 170, 68, 32
    ny = 84
    for i, (ntitle, nsub, color) in enumerate(c["pipeline_nodes"]):
        nx = X + i * (nw + ngap)
        parts.append(
            f"""<g class="ln" style="animation-delay:{0.18 + i*0.1:.2f}s">
<path d="M{nx} {ny}H{nx+nw-10}L{nx+nw} {ny+10}V{ny+nh}H{nx}Z" fill="{CARD_BG}"/>
<path d="M{nx} {ny}H{nx+nw-10}L{nx+nw} {ny+10}V{ny+nh}H{nx}Z" fill="{color}" fill-opacity=".06" stroke="{color}" stroke-opacity=".6"/>
<circle cx="{nx+14}" cy="{ny+22}" r="3.5" fill="{color}" class="dot"/>
<text x="{nx+24}" y="{ny+26}" font-weight="700" fill="{color}" style="font-size:12px">{e(ntitle)}</text>
<text x="{nx+14}" y="{ny+49}" class="fg" style="font-size:11px">{e(nsub)}</text>
</g>"""
        )
        if i < 3:
            lx1 = nx + nw
            lx2 = nx + nw + ngap
            ly = ny + nh // 2
            parts.append(
                f"""<line x1="{lx1}" y1="{ly}" x2="{lx2}" y2="{ly}" stroke="{CYAN}" stroke-opacity=".25" stroke-width="2"/>
<line x1="{lx1}" y1="{ly}" x2="{lx2}" y2="{ly}" stroke="{CYAN}" stroke-width="2.5" class="flow"/>"""
            )

    # Clinical telemetry / ECG panel (X=52..828, y=174..262)
    parts.append(
        f"""<rect x="{X}" y="174" width="{RX-X}" height="88" rx="4" fill="{CARD_BG}" stroke="{CYAN}" stroke-opacity=".35"/>
<text x="{X+14}" y="194" font-weight="700" class="dim" style="font-size:10.5px;letter-spacing:1.2px">{e(c['pulse_wave_label'])}</text>
<circle cx="{RX-18}" cy="190" r="4" fill="{MAGENTA}" class="dot"/>"""
    )

    # Subtle animated telemetry spectrum bars along bottom-left of panel
    bar_colors = [CYAN, GREEN, MAGENTA, AMBER]
    for b in range(28):
        bx = X + 14 + b * 27
        bh = 10 + ((b * 17) % 24)
        col_b = bar_colors[b % len(bar_colors)]
        delay = (b % 7) * 0.22
        parts.append(
            f'<rect x="{bx}" y="{254-bh}" width="14" height="{bh}" rx="1.5" fill="{col_b}" fill-opacity=".24" class="eqbar" style="animation-delay:{delay:.2f}s"/>'
        )

    # Continuous glowing ECG / data-pulse waveform across the panel
    ecg_pts = (
        f"M{X+14} 228 H140 L152 228 L160 218 L168 236 L176 202 L185 246 L194 216 L202 228 "
        f"H340 L352 228 L360 215 L368 238 L376 200 L385 248 L394 214 L402 228 "
        f"H540 L552 228 L560 216 L568 235 L576 204 L585 245 L594 216 L602 228 "
        f"H730 L740 218 L748 236 L756 205 L765 244 L774 218 L782 228 H{RX-14}"
    )
    parts.append(
        f"""<path d="{ecg_pts}" fill="none" stroke="{CYAN}" stroke-opacity=".22" stroke-width="1.5"/>
<path d="{ecg_pts}" fill="none" stroke="{CYAN}" stroke-width="2.2" filter="url(#g)" class="ecg"/>
<path d="{ecg_pts}" fill="none" stroke="{BRIGHT}" stroke-width="1.4" class="ecg"/>"""
    )

    return slice_full(h, "\n".join(parts), title=c["pulse_heading"], desc=c["pulse_wave_label"], css=css)


def build_projects_header(c: dict) -> str:
    h = 80
    body = heading(52, c["projects_heading"], c["projects_counter"])
    return slice_full(h, body, title=c["projects_heading"], desc=c["projects_counter"])


def _mini_viz(kind: str, ox: int, oy: int, color: str) -> str:
    if kind == "conecte_sus":
        # Mini animated ECG / clinical risk curve
        p = f"M{ox} {oy+22} H{ox+14} L{ox+20} {oy+10} L{ox+26} {oy+32} L{ox+33} {oy+4} L{ox+40} {oy+28} L{ox+46} {oy+22} H{ox+64}"
        return (
            f'<rect x="{ox-4}" y="{oy}" width="72" height="38" rx="3" fill="{color}" fill-opacity=".06" stroke="{color}" stroke-opacity=".35"/>'
            f'<path d="{p}" fill="none" stroke="{color}" stroke-width="1.8" class="pulsewave"/>'
        )
    # studyathon: mini animated Pareto / quantile bars
    bars = [(8, 14), (20, 24), (32, 30), (44, 18), (56, 10)]
    rects = "".join(
        f'<rect x="{ox+dx}" y="{oy+34-bh}" width="7" height="{bh}" rx="1" fill="{color}" fill-opacity=".75"/>'
        for dx, bh in bars
    )
    return (
        f'<rect x="{ox-4}" y="{oy}" width="72" height="38" rx="3" fill="{color}" fill-opacity=".06" stroke="{color}" stroke-opacity=".35"/>'
        f"{rects}"
    )


def build_project_card(
    col: int,
    kind: str,
    proj: dict,
    accent: str,
    stars: int,
    forks: int,
) -> str:
    """50%-split project card (440x240)."""
    h = 240
    css = """@keyframes wave{0%{stroke-dashoffset:140}100%{stroke-dashoffset:0}}
.pulsewave{stroke-dasharray:140;animation:wave 2.6s linear infinite}"""

    bx = X if col == 0 else 10
    bw = 378
    tx = bx + 18
    wrapped = textwrap.wrap(proj["desc"], width=44)[:4]

    desc_lines = "\n".join(
        f'<text x="{tx}" y="{134 + i*18}" class="fg" style="font-size:11.5px">{e(line)}</text>'
        for i, line in enumerate(wrapped)
    )

    # Tech pills row at y=204
    px = tx
    pills = []
    for tag in proj["tags"]:
        pw = max(56, len(tag) * 7 + 18)
        pills.append(
            f'<rect x="{px}" y="202" width="{pw}" height="20" rx="3" fill="{accent}" fill-opacity=".1" stroke="{accent}" stroke-opacity=".45"/>'
            f'<text x="{px + pw/2:.1f}" y="216" text-anchor="middle" font-weight="700" fill="{accent}" style="font-size:10.5px">{e(tag)}</text>'
        )
        px += pw + 8

    stats_txt = f"★ {stars}  ·  ⑂ {forks}"
    body = f"""<g class="ln" style="animation-delay:{0.2 + col*0.1:.2f}s">
<path d="M{bx} 10H{bx+bw-14}L{bx+bw} 24V232H{bx}Z" fill="{CARD_BG}"/>
<path d="M{bx} 10H{bx+bw-14}L{bx+bw} 24V232H{bx}Z" fill="{accent}" fill-opacity=".04" stroke="{accent}" stroke-opacity=".6"/>
<path d="M{bx+bw-14} 10L{bx+bw} 24" stroke="{accent}" stroke-width="2"/>

<circle cx="{tx+4}" cy="31" r="3.5" fill="{accent}" class="dot"/>
<text x="{tx+14}" y="35" font-weight="700" fill="{accent}" style="font-size:10.5px;letter-spacing:1px">{e(proj['badge'])}</text>

{_mini_viz(kind, bx+bw-90, 22, accent)}

<text x="{tx}" y="62" font-weight="800" class="wh" style="font-size:19px">{e(proj['title'])}</text>
<text x="{tx}" y="82" class="cy" style="font-size:11.5px">{e(proj['subtitle'])}</text>

<rect x="{tx}" y="92" width="{bw-36}" height="22" rx="3" fill="{accent}" fill-opacity=".08" stroke="{accent}" stroke-opacity=".28"/>
<text x="{tx+10}" y="107" font-weight="700" fill="{BRIGHT}" style="font-size:10.5px">{e(proj['metrics'])}</text>
<text x="{bx+bw-26}" y="107" text-anchor="end" class="dim" style="font-size:10.5px">{e(stats_txt)}</text>

{desc_lines}
{''.join(pills)}
</g>"""

    return slice_half(col, h, body, title=proj["title"], desc=proj["desc"], css=css)


def build_project_launch(col: int, label: str, accent: str) -> str:
    """50%-split live Streamlit launch bar (440x40)."""
    h = 40
    bx = X if col == 0 else 10
    bw = 378
    body = f"""<path d="M{bx} 4H{bx+bw}V30L{bx+bw-10} 36H{bx}Z" fill="{accent}" fill-opacity=".1"/>
<path d="M{bx} 4H{bx+bw}V30L{bx+bw-10} 36H{bx}Z" fill="none" stroke="{accent}" stroke-opacity=".65"/>
<circle cx="{bx+18}" cy="20" r="3.5" fill="{GREEN}" class="dot"/>
<text x="{bx+32}" y="24" font-weight="700" fill="{accent}" style="font-size:11.5px;letter-spacing:.8px">{e(label)}</text>"""
    return slice_half(col, h, body, title=label, desc=label)


def build_experience(c: dict) -> str:
    h = 360
    parts = [heading(52, c["exp_heading"], c["exp_counter"])]

    rail_x = X + 10
    parts.append(
        f'<line x1="{rail_x}" y1="90" x2="{rail_x}" y2="288" stroke="{CYAN}" stroke-opacity=".35" stroke-width="2"/>'
    )

    for idx, (period, company, role, impact, is_current, color) in enumerate(c["roles"]):
        ry = 98 + idx * 58
        dot_el = (
            f'<circle cx="{rail_x}" cy="{ry}" r="6" fill="{color}" filter="url(#g)" class="dot"/>'
            f'<circle cx="{rail_x}" cy="{ry}" r="4.5" fill="{color}" class="dot"/>'
            if is_current
            else f'<circle cx="{rail_x}" cy="{ry}" r="4" fill="{CARD_BG}" stroke="{color}" stroke-width="2"/>'
        )
        parts.append(
            f"""<g class="ln" style="animation-delay:{0.2 + idx*0.1:.2f}s">
{dot_el}
<text x="{rail_x+18}" y="{ry+4}" font-weight="700" fill="{color}" style="font-size:12px">{e(period)}</text>
<text x="{rail_x+112}" y="{ry+4}" font-weight="700" class="wh" style="font-size:13.5px">{e(company)}<tspan class="dim" font-weight="400"> · {e(role)}</tspan></text>
<text x="{rail_x+112}" y="{ry+24}" class="fg" style="font-size:11.8px">{e(impact)}</text>
</g>"""
        )

    parts.append(
        f"""<rect x="{X}" y="312" width="{RX-X}" height="32" rx="3" fill="{CARD_BG}" stroke="{CYAN}" stroke-opacity=".35"/>
<text x="{X+14}" y="332" font-weight="700" class="cy" style="font-size:11.5px">{e(c['edu_strip'])}</text>"""
    )

    return slice_full(h, "\n".join(parts), title=c["exp_heading"], desc=c["edu_strip"])


def build_stack(c: dict) -> str:
    h = 280
    parts = [heading(52, c["stack_heading"], c["stack_counter"])]

    for idx, (cat, items, color) in enumerate(c["stack_rows"]):
        sy = 98 + idx * 36
        parts.append(
            f"""<g class="ln" style="animation-delay:{0.2 + idx*0.08:.2f}s">
<rect x="{X}" y="{sy-12}" width="{RX-X}" height="28" rx="3" fill="{CARD_BG}" stroke="{color}" stroke-opacity=".28"/>
<rect x="{X}" y="{sy-12}" width="4" height="28" fill="{color}"/>
<text x="{X+16}" y="{sy+6}" font-weight="700" fill="{color}" style="font-size:11.5px;letter-spacing:.7px">{e(cat)}</text>
<text x="{X+200}" y="{sy+6}" class="wh" style="font-size:12.5px">{e(items)}</text>
</g>"""
        )

    return slice_full(h, "\n".join(parts), title=c["stack_heading"], desc=c["stack_counter"])


def build_footer(c: dict) -> str:
    h = 80
    body = f"""<circle cx="{X+6}" cy="34" r="4" fill="{GREEN}" class="dot"/>
<circle cx="{X+6}" cy="34" r="4" fill="{GREEN}" filter="url(#g)" class="dot"/>
<text x="{X+20}" y="38" class="dim" style="font-size:11.5px;letter-spacing:.8px">{e(c['footer_left'])}</text>
<text x="{RX-14}" y="38" text-anchor="end" font-weight="700" class="cy" style="font-size:11.5px;letter-spacing:1.2px">{e(c['footer_right'])}</text>
<text x="{RX}" y="38" text-anchor="end" font-weight="700" class="gr cursor" style="font-size:13px">█</text>"""
    return slice_full(h, body, title=c["footer_right"], desc=c["footer_left"], bottom=True)


# ---------------------------------------------------------------------------
# README Generation (Zero whitespace between side-by-side <a><img></a> tags)
# ---------------------------------------------------------------------------

def build_readme(lang: str, c: dict, stats: dict) -> str:
    p = f"./assets/{lang}"
    repos = stats.get("repos", {})
    cs = repos.get("conecte_sus", {})
    st = repos.get("studyathon_2026", {})

    en_url = "https://github.com/LuckasKings"
    pt_url = "https://github.com/LuckasKings/LuckasKings/blob/main/README.pt-BR.md"
    linkedin_url = "https://www.linkedin.com/in/lucasleonardodata/"
    email_url = "mailto:llcreis@hotmail.com"
    cs_repo = cs.get("url", "https://github.com/LuckasKings/conecte_sus")
    cs_live = cs.get("homepage", "https://contecte-sus-lucasleodata.streamlit.app/")
    st_repo = st.get("url", "https://github.com/LuckasKings/studyathon_2026")
    st_live = st.get("homepage", "https://studyathon-2026-coracao-gauderio.streamlit.app/")

    lang_row = (
        f'<a href="{en_url}"><img src="{p}/lang-en.svg" width="50%" align="top" alt="English (US)"></a>'
        f'<a href="{pt_url}"><img src="{p}/lang-pt.svg" width="50%" align="top" alt="Português (BR)"></a>'
    )
    links_row = (
        f'<a href="{linkedin_url}"><img src="{p}/links/linkedin.svg" width="25%" align="top" alt="LinkedIn"></a>'
        f'<a href="{email_url}"><img src="{p}/links/email.svg" width="25%" align="top" alt="Email"></a>'
        f'<a href="{cs_live}"><img src="{p}/links/conecte-sus.svg" width="25%" align="top" alt="Conecte SUS Live App"></a>'
        f'<a href="{st_live}"><img src="{p}/links/studyathon.svg" width="25%" align="top" alt="Study-a-thon 2026 Live App"></a>'
    )
    proj_row = (
        f'<a href="{cs_repo}"><img src="{p}/card-conecte-sus.svg" width="50%" align="top" alt="{e(c["proj_conecte"]["title"])} — {e(c["proj_conecte"]["desc"])}"></a>'
        f'<a href="{st_repo}"><img src="{p}/card-studyathon.svg" width="50%" align="top" alt="{e(c["proj_studyathon"]["title"])} — {e(c["proj_studyathon"]["desc"])}"></a>'
    )
    launch_row = (
        f'<a href="{cs_live}"><img src="{p}/launch-conecte-sus.svg" width="50%" align="top" alt="{e(c["proj_conecte"]["launch"])}"></a>'
        f'<a href="{st_live}"><img src="{p}/launch-studyathon.svg" width="50%" align="top" alt="{e(c["proj_studyathon"]["launch"])}"></a>'
    )

    portfolio_url = "https://luckaskings.github.io/"
    portfolio_row = (
        f'<a href="{portfolio_url}"><img src="{p}/portfolio-cta.svg" width="100%" align="top" alt="{e(c["portfolio_cta_left"])} — {e(c["portfolio_cta_right"])}"></a>'
    )

    lines = [
        '<p align="center">',
        f'<img src="{p}/header.svg" width="100%" align="top" alt="{e(c["title_name"])} — {e(c["role_line"])}">',
        lang_row,
        portfolio_row,
        f'<img src="{p}/links.svg" width="100%" align="top" alt="{e(c["links_heading"])}">',
        links_row,
        f'<img src="{p}/stats.svg" width="100%" align="top" alt="{e(c["stats_heading"])}">',
        f'<img src="{p}/data-pulse.svg" width="100%" align="top" alt="{e(c["pulse_heading"])}">',
        f'<img src="{p}/projects.svg" width="100%" align="top" alt="{e(c["projects_heading"])}">',
        proj_row,
        launch_row,
        f'<img src="{p}/experience.svg" width="100%" align="top" alt="{e(c["exp_heading"])}">',
        f'<img src="{p}/stack.svg" width="100%" align="top" alt="{e(c["stack_heading"])}">',
        f'<img src="{p}/footer.svg" width="100%" align="top" alt="{e(c["footer_right"])}">',
        "</p>",
        "",
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------

def render_language(lang: str, stats: dict) -> None:
    c = COPY[lang]
    out_dir = ASSETS_ROOT / lang
    links_dir = out_dir / "links"
    links_dir.mkdir(parents=True, exist_ok=True)

    repos = stats.get("repos", {})
    cs = repos.get("conecte_sus", {"stars": 5, "forks": 7})
    st = repos.get("studyathon_2026", {"stars": 0, "forks": 0})

    files: dict[pathlib.Path, str] = {
        out_dir / "header.svg": build_header(c),
        out_dir / "lang-en.svg": build_lang_tab(lang, "en", c),
        out_dir / "lang-pt.svg": build_lang_tab(lang, "pt", c),
        out_dir / "portfolio-cta.svg": build_portfolio_cta(c),
        out_dir / "links.svg": build_links_header(c),
        out_dir / "stats.svg": build_stats(c, stats),
        out_dir / "data-pulse.svg": build_data_pulse(c),
        out_dir / "projects.svg": build_projects_header(c),
        out_dir / "card-conecte-sus.svg": build_project_card(
            0, "conecte_sus", c["proj_conecte"], CYAN, cs.get("stars", 5), cs.get("forks", 7)
        ),
        out_dir / "card-studyathon.svg": build_project_card(
            1, "studyathon", c["proj_studyathon"], MAGENTA, st.get("stars", 0), st.get("forks", 0)
        ),
        out_dir / "launch-conecte-sus.svg": build_project_launch(0, c["proj_conecte"]["launch"], CYAN),
        out_dir / "launch-studyathon.svg": build_project_launch(1, c["proj_studyathon"]["launch"], MAGENTA),
        out_dir / "experience.svg": build_experience(c),
        out_dir / "stack.svg": build_stack(c),
        out_dir / "footer.svg": build_footer(c),
    }

    for idx, tile in enumerate(c["tiles"]):
        files[links_dir / f"{tile[0]}.svg"] = build_link_tile(idx, tile)

    for path, content in files.items():
        path.write_text(content, encoding="utf-8")


def main() -> int:
    stats = load_stats()
    render_language("en", stats)
    render_language("pt", stats)

    (ROOT / "README.md").write_text(build_readme("en", COPY["en"], stats), encoding="utf-8")
    (ROOT / "README.pt-BR.md").write_text(build_readme("pt", COPY["pt"], stats), encoding="utf-8")

    print("Rendered assets/en, assets/pt, README.md, and README.pt-BR.md.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
