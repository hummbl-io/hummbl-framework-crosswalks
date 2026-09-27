#!/usr/bin/env python3
"""
Build script for hummbl-framework-crosswalks edge surface (crosswalks.hummbl.dev).
Aggregates all framework crosswalk records, source authorities, and receipts into
a zero-dependency static SPA with JSON CDN endpoints.
"""

import json
import os
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
FRAMEWORKS_DIR = REPO_ROOT / "frameworks"
PUBLIC_DIR = REPO_ROOT / "public"
API_DIR = PUBLIC_DIR / "api"

def load_frameworks():
    frameworks = []
    crosswalks = []
    
    if FRAMEWORKS_DIR.exists():
        for fw_dir in sorted(FRAMEWORKS_DIR.iterdir()):
            if not fw_dir.is_dir():
                continue
            for v_dir in sorted(fw_dir.iterdir()):
                if not v_dir.is_dir():
                    continue
                source_file = v_dir / "source.json"
                crosswalk_file = v_dir / "crosswalk.jsonl"
                
                source_data = {}
                if source_file.exists():
                    try:
                        source_data = json.loads(source_file.read_text(encoding="utf-8"))
                    except Exception as e:
                        print(f"Warning: could not parse {source_file}: {e}", file=sys.stderr)
                
                rows = []
                if crosswalk_file.exists():
                    for line in crosswalk_file.read_text(encoding="utf-8").splitlines():
                        line = line.strip()
                        if line:
                            try:
                                r = json.loads(line)
                                r["framework_id"] = source_data.get("framework_id") or source_data.get("framework_name", fw_dir.name)
                                r["framework_version"] = source_data.get("version") or source_data.get("framework_version", v_dir.name)
                                rows.append(r)
                                crosswalks.append(r)
                            except Exception as e:
                                print(f"Warning: could not parse JSONL in {crosswalk_file}: {e}", file=sys.stderr)
                
                source_data["rows_count"] = len(rows)
                source_data["version_dir"] = v_dir.name
                source_data["framework_key"] = fw_dir.name
                frameworks.append(source_data)
                
    return frameworks, crosswalks

def generate_html(frameworks, crosswalks):
    total_frameworks = len(frameworks)
    total_rows = len(crosswalks)
    
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>HUMMBL Framework Crosswalks — Governed Compliance &amp; Authz Corpus</title>
  <meta name="description" content="Canonical repository of governed crosswalks mapping external authorization, compliance, and governance frameworks to HUMMBL primitives.">
  <link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><rect width='100' height='100' rx='20' fill='%2312633c'/><text x='50' y='65' font-size='32' font-family='monospace' font-weight='bold' fill='%23ffffff' text-anchor='middle'>XWKS</text></svg>">
  <style>
    :root {{
      --grove: #12633c;
      --verderer: #1b7a3d;
      --light-green: #eaf5ee;
      --bg: #0b0f17;
      --card-bg: #111827;
      --card-border: #1f2937;
      --text: #f3f4f6;
      --text-muted: #9ca3af;
      --accent: #10b981;
      --warning: #f59e0b;
      --danger: #ef4444;
      --info: #3b82f6;
      --code-bg: #030712;
      --font: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      background: var(--bg);
      color: var(--text);
      font-family: var(--font);
      line-height: 1.6;
      padding-bottom: 60px;
    }}
    header {{
      background: #0f172a;
      border-bottom: 1px solid var(--card-border);
      padding: 32px 0 24px;
    }}
    .container {{
      max-width: 1240px;
      margin: 0 auto;
      padding: 0 20px;
    }}
    .header-content {{
      display: flex;
      flex-direction: column;
      gap: 16px;
    }}
    .title-group h1 {{
      font-size: 28px;
      font-weight: 800;
      color: #fff;
      display: flex;
      align-items: center;
      gap: 12px;
      letter-spacing: -0.02em;
    }}
    .badge {{
      background: var(--grove);
      color: #fff;
      font-size: 13px;
      font-weight: 600;
      padding: 3px 10px;
      border-radius: 6px;
      border: 1px solid var(--verderer);
      font-family: var(--font-mono);
    }}
    .subhead {{
      font-size: 15px;
      color: var(--text-muted);
      margin-top: 4px;
    }}
    .meta-bar {{
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      margin-top: 8px;
    }}
    .stat-pill {{
      background: rgba(255, 255, 255, 0.05);
      border: 1px solid var(--card-border);
      padding: 6px 14px;
      border-radius: 8px;
      font-size: 13px;
      color: var(--text-muted);
    }}
    .stat-pill span {{
      color: #fff;
      font-weight: 700;
    }}
    .tabs {{
      display: flex;
      gap: 8px;
      margin: 24px 0 32px;
      border-bottom: 1px solid var(--card-border);
      overflow-x: auto;
      padding-bottom: 8px;
    }}
    .tab-btn {{
      background: transparent;
      border: 1px solid transparent;
      color: var(--text-muted);
      font-size: 14px;
      font-weight: 600;
      padding: 8px 18px;
      border-radius: 6px;
      cursor: pointer;
      transition: all 0.2s;
    }}
    .tab-btn:hover {{
      color: var(--text);
      background: rgba(255, 255, 255, 0.05);
    }}
    .tab-btn.active {{
      background: var(--grove);
      color: #fff;
      border-color: var(--verderer);
    }}
    .tab-pane {{
      display: none;
    }}
    .tab-pane.active {{
      display: block;
    }}
    .card {{
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      border-radius: 12px;
      padding: 24px;
      margin-bottom: 24px;
    }}
    .card h2 {{
      font-size: 20px;
      margin-bottom: 16px;
      color: #fff;
    }}
    .hero-banner {{
      background: linear-gradient(135deg, rgba(18, 99, 60, 0.25) 0%, rgba(17, 24, 39, 0.8) 100%);
      border: 1px solid var(--verderer);
      border-radius: 12px;
      padding: 24px;
      margin-bottom: 24px;
    }}
    .hero-banner p.thesis {{
      font-size: 16px;
      font-weight: 500;
      color: #e5e7eb;
      font-style: italic;
      border-left: 4px solid var(--accent);
      padding-left: 16px;
      margin: 12px 0;
    }}
    .filter-bar {{
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      margin-bottom: 20px;
      align-items: center;
    }}
    select, input[type="text"] {{
      background: var(--code-bg);
      border: 1px solid var(--card-border);
      color: #fff;
      padding: 8px 12px;
      border-radius: 6px;
      font-size: 14px;
      outline: none;
    }}
    select:focus, input[type="text"]:focus {{
      border-color: var(--accent);
    }}
    .crosswalk-table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
      text-align: left;
    }}
    .crosswalk-table th {{
      background: rgba(3, 7, 18, 0.8);
      color: var(--text-muted);
      font-weight: 600;
      padding: 12px 14px;
      border-bottom: 2px solid var(--card-border);
      text-transform: uppercase;
      font-size: 11px;
      letter-spacing: 0.05em;
    }}
    .crosswalk-table td {{
      padding: 12px 14px;
      border-bottom: 1px solid var(--card-border);
      vertical-align: top;
    }}
    .crosswalk-table tr:hover td {{
      background: rgba(255, 255, 255, 0.02);
    }}
    .tag {{
      display: inline-block;
      padding: 2px 8px;
      border-radius: 4px;
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      font-family: var(--font-mono);
    }}
    .tag-direct {{ background: rgba(16, 185, 129, 0.15); color: #34d399; border: 1px solid #059669; }}
    .tag-partial {{ background: rgba(245, 158, 11, 0.15); color: #fbbf24; border: 1px solid #d97706; }}
    .tag-gap {{ background: rgba(239, 68, 68, 0.15); color: #f87171; border: 1px solid #dc2626; }}
    .primitive-badge {{
      background: rgba(59, 130, 246, 0.15);
      color: #93c5fd;
      border: 1px solid #2563eb;
      padding: 2px 8px;
      border-radius: 4px;
      font-family: var(--font-mono);
      font-size: 12px;
      font-weight: 600;
    }}
    .grid-2 {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(340px, 1fr));
      gap: 20px;
    }}
    .fw-card {{
      background: rgba(3, 7, 18, 0.6);
      border: 1px solid var(--card-border);
      border-radius: 10px;
      padding: 20px;
      border-top: 3px solid var(--grove);
    }}
    .fw-header {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      margin-bottom: 8px;
    }}
    .fw-title {{
      font-size: 16px;
      font-weight: 700;
      color: #fff;
    }}
    .fw-version {{
      font-family: var(--font-mono);
      font-size: 11px;
      background: var(--grove);
      padding: 2px 6px;
      border-radius: 4px;
      color: #fff;
    }}
    .boundary-box {{
      background: rgba(239, 68, 68, 0.08);
      border: 1px solid rgba(239, 68, 68, 0.3);
      border-radius: 8px;
      padding: 16px;
      margin-top: 16px;
    }}
    .boundary-box h4 {{
      color: #f87171;
      font-size: 14px;
      margin-bottom: 8px;
    }}
    .boundary-box ul {{
      margin-left: 20px;
      color: #d1d5db;
      font-size: 13px;
    }}
    footer {{
      margin-top: 48px;
      text-align: center;
      color: var(--text-muted);
      font-size: 13px;
      border-top: 1px solid var(--card-border);
      padding-top: 24px;
    }}
  </style>
</head>
<body>
  <header>
    <div class="container header-content">
      <div class="title-group">
        <h1>
          <span>HUMMBL FRAMEWORK CROSSWALKS</span>
          <span class="badge">crosswalks.hummbl.dev</span>
        </h1>
        <p class="subhead">Canonical Corpus of Governed Multi-Agent Compliance &amp; Authz Crosswalks</p>
      </div>
      <div class="meta-bar">
        <div class="stat-pill">Corpus Frameworks: <span>{total_frameworks}</span></div>
        <div class="stat-pill">Mapped Rows: <span>{total_rows} Verified</span></div>
        <div class="stat-pill">Authority Model: <span>Advisory &amp; Spec</span></div>
        <div class="stat-pill">Compute Floor: <span>$0 Marginal</span></div>
      </div>
    </div>
  </header>

  <main class="container">
    <nav class="tabs">
      <button class="tab-btn active" onclick="openTab(event, 'tab-explorer')">Crosswalk Explorer</button>
      <button class="tab-btn" onclick="openTab(event, 'tab-corpus')">Framework Corpus</button>
      <button class="tab-btn" onclick="openTab(event, 'tab-boundaries')">Negative Boundaries (Do Not Infer)</button>
      <button class="tab-btn" onclick="openTab(event, 'tab-receipts')">Receipt Verification</button>
      <button class="tab-btn" onclick="openTab(event, 'tab-api')">JSON CDN Endpoints</button>
    </nav>

    <!-- Tab 1: Explorer -->
    <div id="tab-explorer" class="tab-pane active">
      <div class="hero-banner">
        <h2>Multi-Agent Authorization &amp; Compliance Crosswalk Explorer</h2>
        <p class="thesis">"Canonical repository of crosswalk matrices evaluating external standards (MCP, A2A, capability tokens, commercial agent platforms) against HUMMBL governance primitives."</p>
      </div>

      <div class="card">
        <div class="filter-bar">
          <label style="font-size: 13px; color: var(--text-muted);">Framework:</label>
          <select id="fw-filter" onchange="filterRows()">
            <option value="all">All Registered Frameworks</option>
            {"".join([f'<option value="{fw.get("framework_name", fw.get("framework_id", "unknown"))}">{fw.get("framework_name", fw.get("name", "Unknown"))} ({fw.get("version_dir")})</option>' for fw in frameworks])}
          </select>

          <label style="font-size: 13px; color: var(--text-muted); margin-left: 12px;">Mapping Type:</label>
          <select id="type-filter" onchange="filterRows()">
            <option value="all">All Types</option>
            <option value="direct">Direct</option>
            <option value="partial">Partial</option>
            <option value="gap">Gap</option>
          </select>
        </div>

        <div style="overflow-x: auto;">
          <table class="crosswalk-table" id="crosswalk-table">
            <thead>
              <tr>
                <th>Row ID</th>
                <th>Source Ref</th>
                <th>Requirement Summary</th>
                <th>HUMMBL Primitive</th>
                <th>Type</th>
                <th>Confidence</th>
                <th>Rationale &amp; Gaps</th>
              </tr>
            </thead>
            <tbody>
              {"".join([f'''<tr data-framework="{r.get("framework_id", "")}" data-type="{r.get("mapping_type", "")}">
                <td style="font-family: var(--font-mono); font-size: 11px; color: var(--accent); white-space: nowrap;">{r.get("row_id")}</td>
                <td style="font-family: var(--font-mono); font-weight: 700; color: #fff; white-space: nowrap;">{r.get("source_ref")}</td>
                <td>{r.get("source_text_summary")}</td>
                <td><span class="primitive-badge">{r.get("hummbl_primitive")}</span></td>
                <td><span class="tag tag-{r.get("mapping_type")}">{r.get("mapping_type")}</span></td>
                <td style="font-family: var(--font-mono); font-weight: 700; color: var(--accent);">{int(r.get("confidence", 0)*100)}%</td>
                <td style="font-size: 12px; color: var(--text-muted);">
                  {r.get("rationale", "")}
                  {f'<div style="color: var(--warning); margin-top: 4px;"><strong>Gap:</strong> {r.get("gap_or_conflict")}</div>' if r.get("gap_or_conflict") else ''}
                  {f'<div style="color: #f87171; margin-top: 4px; font-size: 11px;"><strong>Boundary:</strong> {r.get("do_not_infer")}</div>' if r.get("do_not_infer") else ''}
                </td>
              </tr>''' for r in crosswalks])}
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- Tab 2: Corpus -->
    <div id="tab-corpus" class="tab-pane">
      <div class="card">
        <h2>Registered Framework Corpus Definitions</h2>
        <div class="grid-2" style="margin-top: 16px;">
          {"".join([f'''<div class="fw-card">
            <div class="fw-header">
              <span class="fw-title">{fw.get("framework_name", fw.get("name", "Unknown"))}</span>
              <span class="fw-version">{fw.get("framework_version", fw.get("version", "v0.0"))}</span>
            </div>
            <p style="font-size: 13px; color: var(--text-muted); margin-bottom: 12px;">{fw.get("description", fw.get("notes", "No description provided."))}</p>
            <div style="font-size: 12px; border-top: 1px solid var(--card-border); padding-top: 8px;">
              <p><strong>Source Authority:</strong> {fw.get("source_authority", "N/A")}</p>
              <p style="margin-top: 4px;"><strong>Row Count:</strong> {fw.get("rows_count", 0)} mapped items</p>
              {f'<p style="margin-top: 4px; color: var(--accent);"><strong>Source Families:</strong> {", ".join(fw.get("source_families", []))}</p>' if "source_families" in fw else ''}
            </div>
          </div>''' for fw in frameworks])}
        </div>
      </div>
    </div>

    <!-- Tab 3: Boundaries -->
    <div id="tab-boundaries" class="tab-pane">
      <div class="card">
        <h2>Constitutional Negative Boundaries ("Do Not Infer")</h2>
        <p style="color: var(--text-muted); font-size: 14px; margin-bottom: 16px;">
          Epistemic integrity requires declaring what a crosswalk does NOT claim. The following boundaries are codified across the corpus:
        </p>

        <div class="boundary-box">
          <h4>Agent Authorization Negative Invariants:</h4>
          <ul>
            <li>Do not infer that this crosswalk represents all agent authorization approaches.</li>
            <li>Do not infer that HUMMBL primitives are externally validated or endorsed by standards bodies.</li>
            <li>Do not infer that commercial products (e.g. Arcade.dev) have feature parity with HUMMBL.</li>
            <li>Do not infer that customer discovery has been completed.</li>
            <li>Do not claim compliance certification based on this crosswalk.</li>
          </ul>
        </div>
      </div>
    </div>

    <!-- Tab 4: Receipts -->
    <div id="tab-receipts" class="tab-pane">
      <div class="card">
        <h2>Cryptographic Execution Receipts</h2>
        <p style="color: var(--text-muted); font-size: 14px; margin-bottom: 16px;">
          All crosswalk admissions and mappings generate durable JSONL receipts in <code>_receipts/</code>:
        </p>
        <ul style="margin-left: 20px; font-family: var(--font-mono); font-size: 13px; line-height: 2;">
          <li><code>agent-authz-receipt-0001.jsonl</code> &mdash; Phase 1 admission receipt for agent-authorization crosswalk</li>
          <li><code>bootstrap.jsonl</code> &mdash; Initial repository bootstrapping receipt with commit hashes</li>
        </ul>
      </div>
    </div>

    <!-- Tab 5: API Endpoints -->
    <div id="tab-api" class="tab-pane">
      <div class="card">
        <h2>Machine-Readable CDN Schemas</h2>
        <p style="color: var(--text-muted); font-size: 14px; margin-bottom: 16px;">
          Static JSON endpoints distributed globally via Cloudflare edge:
        </p>
        <ul style="margin-left: 20px; font-family: var(--font-mono); font-size: 14px; line-height: 2;">
          <li><a href="/api/data.json" target="_blank" style="color: var(--accent);">/api/data.json</a> &mdash; Master crosswalk corpus bundle</li>
          <li><a href="/api/crosswalks.json" target="_blank" style="color: var(--accent);">/api/crosswalks.json</a> &mdash; All mapped crosswalk rows</li>
          <li><a href="/api/frameworks.json" target="_blank" style="color: var(--accent);">/api/frameworks.json</a> &mdash; Registered framework metadata</li>
          <li><a href="/api/agent-authorization.json" target="_blank" style="color: var(--accent);">/api/agent-authorization.json</a> &mdash; Agent authz crosswalk deep-dive</li>
        </ul>
      </div>
    </div>
  </main>

  <footer>
    <div class="container">
      HUMMBL Framework Crosswalks &bull; Canonical Governance Corpus &bull; <a href="https://hummbl.dev" style="color: var(--accent); text-decoration: none;">hummbl.dev</a>
    </div>
  </footer>

  <script>
    function openTab(evt, tabName) {{
      const panes = document.getElementsByClassName("tab-pane");
      for (let i = 0; i < panes.length; i++) panes[i].classList.remove("active");
      const btns = document.getElementsByClassName("tab-btn");
      for (let i = 0; i < btns.length; i++) btns[i].classList.remove("active");
      document.getElementById(tabName).classList.add("active");
      evt.currentTarget.classList.add("active");
    }}

    function filterRows() {{
      const fw = document.getElementById("fw-filter").value;
      const type = document.getElementById("type-filter").value;
      const rows = document.querySelectorAll("#crosswalk-table tbody tr");

      rows.forEach(row => {{
        const rowFw = row.getAttribute("data-framework");
        const rowType = row.getAttribute("data-type");
        const matchFw = (fw === "all" || rowFw === fw);
        const matchType = (type === "all" || rowType === type);

        if (matchFw && matchType) {{
          row.style.display = "";
        }} else {{
          row.style.display = "none";
        }}
      }});
    }}
  </script>
</body>
</html>
"""

def main():
    print("[*] Building hummbl-framework-crosswalks static SPA and JSON CDN endpoints...")
    PUBLIC_DIR.mkdir(parents=True, exist_ok=True)
    API_DIR.mkdir(parents=True, exist_ok=True)

    frameworks, crosswalks = load_frameworks()
    print(f"    - Loaded {len(frameworks)} frameworks and {len(crosswalks)} crosswalk rows")

    # 1. HTML index
    html_content = generate_html(frameworks, crosswalks)
    (PUBLIC_DIR / "index.html").write_text(html_content, encoding="utf-8")
    print(f"    - public/index.html ({len(html_content)} bytes)")

    # 2. JSON CDN Endpoints
    master_data = {
        "title": "HUMMBL Framework Crosswalks",
        "subdomain": "crosswalks.hummbl.dev",
        "version": "0.1.0",
        "status": "candidate",
        "frameworks_count": len(frameworks),
        "crosswalk_rows_count": len(crosswalks),
        "frameworks": frameworks,
        "crosswalk_rows": crosswalks
    }
    (API_DIR / "data.json").write_text(json.dumps(master_data, indent=2), encoding="utf-8")
    print("    - public/api/data.json")

    (API_DIR / "crosswalks.json").write_text(json.dumps(crosswalks, indent=2), encoding="utf-8")
    print("    - public/api/crosswalks.json")

    (API_DIR / "frameworks.json").write_text(json.dumps(frameworks, indent=2), encoding="utf-8")
    print("    - public/api/frameworks.json")

    # Agent Authz specific endpoint
    authz_rows = [r for r in crosswalks if "agent-authz" in r.get("row_id", "")]
    (API_DIR / "agent-authorization.json").write_text(json.dumps(authz_rows, indent=2), encoding="utf-8")
    print("    - public/api/agent-authorization.json")

    # 3. Security headers & manifest
    headers_content = """/*
  X-Frame-Options: DENY
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: document-domain=(), geolocation=(), microphone=(), camera=()
  Content-Security-Policy: default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self';
  Cache-Control: public, max-age=3600
"""
    (PUBLIC_DIR / "_headers").write_text(headers_content.strip() + "\n", encoding="utf-8")

    manifest = {
        "name": "HUMMBL Framework Crosswalks",
        "short_name": "Crosswalks",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#0b0f17",
        "theme_color": "#12633c",
        "description": "Corpus of governed multi-agent compliance, authorization, and standard crosswalks at crosswalks.hummbl.dev"
    }
    (PUBLIC_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("    - public/_headers and public/manifest.json")

    print("[+] hummbl-framework-crosswalks build complete.")

if __name__ == "__main__":
    main()
