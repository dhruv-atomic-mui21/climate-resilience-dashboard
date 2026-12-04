"""
Populate 'Build 2036 _ Prototype Submission Deck Template.pptx' for Climate Resilience Dashboard.
Outputs: climate-resilience-dashboard/Climate_Resilience_Dashboard_Build2036.pptx
"""

from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

ROOT = Path(__file__).parent.parent
TEMPLATE = ROOT / "Build 2036 _ Prototype Submission Deck Template.pptx"
OUT_PPT = ROOT / "Climate_Resilience_Dashboard_Build2036.pptx"
MEDIA_DIR = Path(__file__).parent / "media"

DARK = RGBColor(0x1E, 0x29, 0x3B)
MUTED = RGBColor(0x47, 0x55, 0x69)
ACCENT = RGBColor(0x02, 0x84, 0xC7)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_BG = RGBColor(0xF1, 0xF5, 0xF9)
BORDER = RGBColor(0xCB, 0xD5, 0xE1)


def set_textbox(shape, lines, font_size=13, bold_prefix=True, color=DARK):
    tf = shape.text_frame
    tf.word_wrap = True
    tf.clear()
    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(6)
        if bold_prefix and ":" in line and not line.startswith("http"):
            prefix, rest = line.split(":", 1)
            r1 = p.add_run()
            r1.text = prefix + ":"
            r1.font.bold = True
            r1.font.size = Pt(font_size)
            r1.font.color.rgb = color
            r2 = p.add_run()
            r2.text = rest
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = line
            r.font.size = Pt(font_size)
            r.font.color.rgb = color


def add_body_box(slide, left, top, width, height, lines, font_size=13, title=None):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    first = True
    if title:
        p = tf.paragraphs[0]
        first = False
        p.space_after = Pt(8)
        r = p.add_run()
        r.text = title
        r.font.bold = True
        r.font.size = Pt(16)
        r.font.color.rgb = ACCENT

    for line in lines:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_after = Pt(5)
        if ":" in line and not line.startswith("http"):
            prefix, rest = line.split(":", 1)
            r1 = p.add_run()
            r1.text = prefix + ":"
            r1.font.bold = True
            r1.font.size = Pt(font_size)
            r1.font.color.rgb = DARK
            r2 = p.add_run()
            r2.text = rest
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = DARK
        else:
            r = p.add_run()
            r.text = line
            r.font.size = Pt(font_size)
            r.font.color.rgb = DARK
    return tb


def add_flow_boxes(slide, items, top=2.1, box_h=1.2):
    n = len(items)
    margin = 0.45
    gap = 0.25
    total_w = 10.0 - 2 * margin
    box_w = (total_w - gap * (n - 1)) / n
    for i, (head, sub) in enumerate(items):
        x = margin + i * (box_w + gap)
        rect = slide.shapes.add_shape(1, Inches(x), Inches(top), Inches(box_w), Inches(box_h))
        rect.fill.solid()
        rect.fill.fore_color.rgb = LIGHT_BG
        rect.line.color.rgb = ACCENT
        rect.line.width = Pt(1.2)
        tf = rect.text_frame
        tf.word_wrap = True
        p0 = tf.paragraphs[0]
        p0.alignment = PP_ALIGN.CENTER
        r0 = p0.add_run()
        r0.text = head
        r0.font.bold = True
        r0.font.size = Pt(12)
        r0.font.color.rgb = ACCENT
        p1 = tf.add_paragraph()
        p1.alignment = PP_ALIGN.CENTER
        r1 = p1.add_run()
        r1.text = sub
        r1.font.size = Pt(10.5)
        r1.font.color.rgb = DARK


def build():
    prs = Presentation(str(TEMPLATE))

    # Slide 1: Cover
    s1 = prs.slides[0]
    for sh in s1.shapes:
        if not sh.has_text_frame:
            continue
        t = sh.text_frame.text
        if "Team Name" in t:
            set_textbox(sh, ["Team Name : Climate Resilience Builders"], font_size=15)
        elif "Team Leader" in t:
            set_textbox(sh, ["Team Leader Name : Dhruv"], font_size=15)
        elif "Problem Statement" in t:
            set_textbox(
                sh,
                ["Problem Statement : Climate & Clean Energy — Multi-Hazard Resilience & Adaptation"],
                font_size=15,
            )

    # Slide 2: Brief about the Prototype
    s2 = prs.slides[1]
    add_body_box(
        s2,
        0.55,
        1.75,
        8.9,
        3.4,
        [
            "Overview: Full-stack Climate Resilience Dashboard delivering real-time multi-hazard risk intelligence and adaptation planning.",
            "ML Risk Engine: Trained on 20,000 geo-climatic & socioeconomic samples using MultiOutputRegressor (GradientBoostingRegressor) to score Flood, Heatwave, Wildfire, Drought, and Composite Risk (R² 0.84–0.93).",
            "Interactive Map & Simulator: Leaflet dark-mode map lets planners click any global coordinate or regional hotspot, tune climate sliders (temp, precip, drought, FWI, elevation, coast distance), and get instant risk breakdowns.",
            "Actionable Output: Maps top predicted hazards to concrete adaptation measures, alongside an early-warning alert feed and 1980–2026 climate trend analytics.",
        ],
        font_size=13,
    )

    # Slide 3: Opportunity / Differentiation / USP
    s3 = prs.slides[2]
    set_textbox(
        s3.shapes[1],
        [
            "Opportunity & Differentiation",
            "• Problem Solved: Replaces fragmented, slow physical hazard simulations with sub-10ms ML multi-hazard scoring + prioritized adaptation actions.",
            "• How It Differs: Unifies 4 compound hazards (Flood, Heat, Wildfire, Drought) in one composite index instead of siloed single-hazard tools.",
            "• USP 1 — Interactive What-If Simulation: Real-time sliders + map pin clicking for instant scenario stress-testing.",
            "• USP 2 — Actionable Adaptation Engine: Automatically translates top hazards into municipal interventions (cool roofs, riparian buffers, WUI firebreaks).",
            "• USP 3 — Lightweight & Deployable: Runs on standard Python + React without heavy GIS cluster overhead.",
        ],
        font_size=13,
    )

    # Slide 4: Features
    s4 = prs.slides[3]
    set_textbox(
        s4.shapes[1],
        [
            "Core Features Offered",
            "• Global Multi-Hazard Risk Map: Interactive Leaflet map with color-coded regional hotspots (LOW → CRITICAL) and click-to-pin coordinates.",
            "• Real-Time ML Risk Predictor: Adjusts 6 key geo-climatic parameters and returns 5 continuous risk scores (0–100%) in <10ms.",
            "• Automated Adaptation Recommendations: Ranks top 2 hazards per location and surfaces 4 targeted resilience actions.",
            "• Early-Warning Alert Feed: Severity-filtered (CRITICAL / HIGH / MEDIUM) active hazard alerts across global regions.",
            "• Historical Climate Trends (1980–2026): Interactive Recharts time-series for Temperature, Sea-Level Rise, CO₂ ppm, and Disaster Events.",
        ],
        font_size=13,
    )

    # Slide 5: Process Flow Diagram
    s5 = prs.slides[4]
    set_textbox(s5.shapes[1], ["Process Flow: End-to-End Risk Scoring & Adaptation"], font_size=15)
    add_flow_boxes(
        s5,
        [
            ("1. Geo & Climate Input", "Map pin (lat/lon) + 6 climate/terrain sliders"),
            ("2. Feature Scaling", "StandardScaler normalizes 12 input features"),
            ("3. ML Inference", "MultiOutput GBR predicts 5 hazard scores"),
            ("4. Risk Classification", "Composite score → LOW / MED / HIGH / CRITICAL"),
            ("5. Adaptation & Alerts", "Top-2 hazards → 4 action tips + UI charts"),
        ],
        top=1.9,
        box_h=1.45,
    )
    add_body_box(
        s5,
        0.5,
        3.65,
        9.0,
        1.5,
        [
            "Batch & Regional Support: Supports single-point (/api/v1/predict), batch (/api/v1/predict/batch), and pre-computed regional snapshots (/api/v1/region/{id}).",
        ],
        font_size=12,
    )

    # Slide 6: Wireframes / UI Layout
    s6 = prs.slides[5]
    set_textbox(s6.shapes[1], ["UI Layout & Dashboard Wireframe"], font_size=15)
    add_flow_boxes(
        s6,
        [
            ("Top-Left (7 cols)", "Leaflet Global Risk Map + 5-Metric Regional Strip"),
            ("Top-Right (5 cols)", "ML Predictor Sliders + Risk Bars + Adaptation Tips"),
        ],
        top=1.65,
        box_h=1.4,
    )
    add_flow_boxes(
        s6,
        [
            ("Bottom-Left (5 cols)", "Early-Warning Alerts Feed + Severity Filter"),
            ("Bottom-Right (7 cols)", "Recharts 1980–2026 Climate Trend Explorer"),
        ],
        top=3.3,
        box_h=1.4,
    )

    # Slide 7: Architecture Diagram
    s7 = prs.slides[6]
    set_textbox(s7.shapes[1], ["System Architecture"], font_size=15)
    add_flow_boxes(
        s7,
        [
            ("Frontend (React 18)", "Vite + TypeScript + Tailwind + Leaflet + Recharts"),
            ("API Gateway (Vite Proxy)", "Proxies /api/v1/* & /healthz → :8000"),
            ("Backend (FastAPI)", "Pydantic v2 validation + CORS + REST endpoints"),
            ("ML Layer (scikit-learn)", "StandardScaler + MultiOutput GBR (.joblib)"),
        ],
        top=1.85,
        box_h=1.5,
    )
    add_body_box(
        s7,
        0.5,
        3.65,
        9.0,
        1.5,
        [
            "Data Layer: Synthetic 20,000-row geo-climatic dataset stored in Apache Parquet (climate_risk.parquet).",
            "Reproducibility: Seeded RNG (seed=42) in data/generate_data.py and train_model.py.",
        ],
        font_size=12,
    )

    # Slide 8: Technologies Used
    s8 = prs.slides[7]
    set_textbox(
        s8.shapes[1],
        [
            "Technologies Used",
            "• Backend & API: Python, FastAPI 0.111, Uvicorn, Pydantic v2, Joblib.",
            "• Machine Learning & Data: scikit-learn 1.4 (MultiOutputRegressor, GradientBoostingRegressor, StandardScaler), NumPy, Pandas, Apache Parquet.",
            "• Frontend: React 18, TypeScript 5.4, Vite 5.3, Tailwind CSS 3.4, Axios.",
            "• Mapping & Visualization: Leaflet 1.9, React-Leaflet 4.2 (CARTO dark tiles), Recharts 2.12, Lucide React.",
        ],
        font_size=13,
    )

    # Slide 9: Estimated Implementation Cost
    s9 = prs.slides[8]
    set_textbox(
        s9.shapes[1],
        [
            "Estimated Implementation Cost (MVP / Pilot)",
            "• Compute & Hosting: $0–$25/month (FastAPI on single 2-vCPU container + static Vite build on Vercel/Cloudflare Pages).",
            "• Basemaps & Data: $0 (OpenStreetMap / CARTO basemaps + open climate datasets like ERA5 / NOAA / NASA).",
            "• ML Training Cost: <$1 one-time (trains 20,000 samples in ~15 seconds on CPU; no GPU required).",
            "• Scaling Path: Horizontal FastAPI replicas behind load balancer for municipal/enterprise SLAs.",
        ],
        font_size=13,
    )

    # Slide 10: Snapshots of the Prototype
    s10 = prs.slides[9]
    set_textbox(
        s10.shapes[1],
        ["Snapshots of the Prototype (Live Running App)"],
        font_size=15,
    )
    img1 = MEDIA_DIR / "dashboard_map_predictor.png"
    img2 = MEDIA_DIR / "dashboard_alerts_trends.png"
    if img1.exists():
        s10.shapes.add_picture(str(img1), Inches(0.45), Inches(1.55), width=Inches(4.4))
    if img2.exists():
        s10.shapes.add_picture(str(img2), Inches(5.15), Inches(1.55), width=Inches(4.4))
    add_body_box(
        s10,
        0.45,
        4.65,
        9.1,
        0.7,
        [
            "Left: Global Multi-Hazard Map + Live ML Risk Predictor (56.6% Composite, Top: FLOOD)  |  Right: Early-Warning Alerts + 1980–2026 Trends",
        ],
        font_size=10.5,
    )

    # Slide 11: Prototype Performance Report / Benchmarking
    s11 = prs.slides[10]
    set_textbox(
        s11.shapes[1],
        [
            "Prototype Performance & ML Benchmarking (15% Holdout Test Set, n=3,000)",
            "• Flood Risk: MAE = 0.0479  |  R² = 0.8936",
            "• Heatwave Risk: MAE = 0.0407  |  R² = 0.8418",
            "• Wildfire Risk: MAE = 0.0400  |  R² = 0.9191",
            "• Drought Risk: MAE = 0.0405  |  R² = 0.9277",
            "• Composite Risk: MAE = 0.0224  |  R² = 0.9225",
            "• API & Build: Sub-10ms single-point inference; TypeScript + Vite production bundle built cleanly (0 errors).",
        ],
        font_size=13,
    )

    # Slide 12: Future Development
    s12 = prs.slides[11]
    set_textbox(
        s12.shapes[1],
        [
            "Future Development Roadmap",
            "• Live Satellite & Weather Ingestion: Connect ERA5, NOAA GFS, and NASA FIRMS feeds for real-time automated scoring.",
            "• Grid & Infrastructure Overlay: Map substations, hospitals, and water plants against predicted hazard polygons.",
            "• Multi-Scenario IPCC Projections: Compare SSP2-4.5 vs SSP5-8.5 warming trajectories (2030, 2050).",
            "• Municipal Alerting Webhooks: SMS/email/Slack dispatch when composite risk crosses CRITICAL thresholds.",
        ],
        font_size=13,
    )

    # Slide 13: GitHub & Demo Video URL
    s13 = prs.slides[12]
    set_textbox(
        s13.shapes[1],
        [
            "GitHub & Demo Links",
            "• GitHub Repository: <Add your GitHub repo URL>",
            "• Demo Video URL: <Add your Loom / YouTube demo URL>",
            "• Deployed App URL: <Add your live Vercel / Render URL>",
        ],
        font_size=14,
    )

    # Slide 14: Hackathon Requirements Summary
    s14 = prs.slides[13]
    set_textbox(
        s14.shapes[1],
        [
            "Hackathon Submission Checklist",
            "• Track: Climate & Clean Energy (CleanTech · Grids · Decarbonization)",
            "• Evaluation Alignment: Multi-hazard ML accuracy (R² > 0.84–0.93), real-time FastAPI + React full-stack prototype, actionable adaptation engine.",
            "• Artifacts Ready: Source code, trained ML model (.joblib), API smoke tests, production frontend build, and SUBMISSION.md.",
        ],
        font_size=13,
    )

    prs.save(str(OUT_PPT))
    print(f"Saved PPTX → {OUT_PPT}")


if __name__ == "__main__":
    build()
