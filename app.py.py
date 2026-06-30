import gradio as gr

# ── Employee Data ────────────────────────────────────────────────────────────
valid_employees = {
    "harsha": "24", "sagar": "26", "kushanth": "31", "naveen": "02",
    "vishnu": "36", "teja": "40", "jonty": "43", "praveena": "31", "teddy": "20"
}

product_list = [
    "Electronics & Gadgets", "Automotive Spare Parts", "Pharmaceuticals",
    "Perishable Food Items", "Fashion Apparel", "Industrial Machinery Parts",
    "E-commerce Parcels", "Cold Chain Products", "Construction Materials"
]
supplier_list = [
    "Delhivery", "Blue Dart", "DTDC", "Gati KWE", "Shadowfax",
    "Mahindra Logistics", "TVS Supply Chain", "VRL Logistics", "Allcargo"
]
warehouse_list = [
    "Gajuwaka Distribution Hub", "Madhurawada Logistics Park",
    "Parawada Warehouse Complex", "Anakapalle Cargo Terminal",
    "Atchutapuram Industrial Park", "Duvvada Freight Terminal"
]
region_list = [
    "Andhra Pradesh", "Telangana", "Tamil Nadu", "Karnataka",
    "Maharashtra", "Odisha", "Kerala"
]

def verify_employee(name, code):
    return name.lower() in valid_employees and valid_employees[name.lower()] == str(code).strip()

def predict_demand(product, inventory, supplier, warehouse, transport_cost, region):
    base_map = {
        "Electronics": 2400, "Pharmaceuticals": 2400,
        "Cold Chain": 2100,  "Perishable": 2100,
        "Automotive": 1900,  "Industrial": 1900,
        "E-commerce": 1800,  "Fashion": 1600,
        "Construction": 1700
    }
    base = 1700
    for key, val in base_map.items():
        if key.lower() in product.lower():
            base = val
            break
    inv_effect      = min(inventory * 0.10, 600)
    cost_effect     = min((transport_cost / 9000) * 300, 300)
    region_boost    = 320 if region in ["Andhra Pradesh", "Telangana"] else 150
    warehouse_boost = 80  if warehouse in ["Gajuwaka Distribution Hub", "Duvvada Freight Terminal"] else 0
    supplier_boost  = 100 if supplier in ["Blue Dart", "Delhivery", "Mahindra Logistics"] else 0
    result = int(base - inv_effect - cost_effect + region_boost + warehouse_boost + supplier_boost)
    return max(600, result)

def inventory_intelligence(predicted, inventory):
    safety  = int(predicted * 0.28)
    reorder = max(0, predicted + safety - inventory)
    if reorder > 1150:   priority, icon, color = "CRITICAL", "🔴", "#ef4444"
    elif reorder > 680:  priority, icon, color = "HIGH",     "🟠", "#f97316"
    elif reorder > 320:  priority, icon, color = "MEDIUM",   "🟡", "#eab308"
    else:                priority, icon, color = "NORMAL",   "🟢", "#22c55e"
    health = max(5, min(100, int((inventory / (predicted * 1.22)) * 100)))
    return {"reorder": reorder, "priority": priority, "icon": icon,
            "color": color, "health": health, "safety": safety}

def build_output_html(employee_name, product, supplier, warehouse, region,
                      predicted, inventory, transport_cost, intel):
    shortage  = max(0, predicted - inventory)
    p         = intel["priority"]
    icon      = intel["icon"]
    color     = intel["color"]
    health    = intel["health"]
    reorder   = intel["reorder"]
    safety    = intel["safety"]
    ratio     = predicted / max(inventory, 1)
    if ratio > 2.0:   trend, trend_col = "📈📈📈 VERY HIGH SURGE",  "#ef4444"
    elif ratio > 1.5: trend, trend_col = "📈📈 HIGH DEMAND",        "#f97316"
    elif ratio > 1.0: trend, trend_col = "📈 DEMAND EXCEEDS STOCK", "#eab308"
    elif ratio > 0.7: trend, trend_col = "➡️  BALANCED",            "#22c55e"
    else:             trend, trend_col = "📉 LOW DEMAND",           "#60a5fa"
    filled   = int(health / 10)
    bar_html = (
        f"<span style='color:{color};font-size:22px;letter-spacing:2px;'>" + "█" * filled + "</span>" +
        f"<span style='color:#334155;font-size:22px;letter-spacing:2px;'>" + "█" * (10 - filled) + "</span>" +
        f" <span style='color:white;font-weight:700;'>{health}%</span>"
    )
    sup_tier    = "⭐⭐⭐ Premium" if supplier in ["Blue Dart","Delhivery","Mahindra Logistics"] else "⭐⭐ Standard"
    reorder_msg = "🚨 URGENT — Place reorder NOW to avoid stockout!" if reorder > 700 else "✅ Schedule routine procurement next cycle."
    cost_msg    = "⚠️  HIGH cost — consolidate shipments or find alternate route." if transport_cost > 400 else "✅ Cost is within optimal range."
    region_msg  = "📍 High-demand zone — accelerate replenishment cycles." if region in ["Andhra Pradesh","Telangana"] else "📍 Standard zone — maintain regular schedule."

    return f"""
<div style="font-family:'Segoe UI',Arial,sans-serif;background:#080e1a;padding:8px;border-radius:0;">
  <div style="text-align:center;margin-bottom:32px;padding:20px 0 0 0;">
    <div style="display:inline-block;background:linear-gradient(135deg,#1e3a8a,#1e40af);border-radius:12px;padding:10px 32px;">
      <span style="color:#bfdbfe;font-size:12px;font-weight:700;letter-spacing:3px;">✅ ANALYSIS COMPLETE</span>
    </div>
  </div>
  <div style="display:grid;grid-template-columns:1fr 1fr 1fr 1fr;gap:20px;margin-bottom:24px;">
    <div style="background:linear-gradient(145deg,#0f172a,#1e2937);border:1px solid #3b82f6;border-radius:18px;padding:28px 20px;text-align:center;box-shadow:0 0 20px rgba(59,130,246,0.15);">
      <div style="font-size:36px;margin-bottom:8px;">🎯</div>
      <div style="color:#94a3b8;font-size:11px;font-weight:700;letter-spacing:2px;margin-bottom:10px;">PREDICTED DEMAND</div>
      <div style="color:#3b82f6;font-size:42px;font-weight:800;line-height:1;">{predicted:,}</div>
      <div style="color:#475569;font-size:12px;margin-top:6px;">units / month</div>
    </div>
    <div style="background:linear-gradient(145deg,#0f172a,#1e2937);border:1px solid #10b981;border-radius:18px;padding:28px 20px;text-align:center;box-shadow:0 0 20px rgba(16,185,129,0.15);">
      <div style="font-size:36px;margin-bottom:8px;">📦</div>
      <div style="color:#94a3b8;font-size:11px;font-weight:700;letter-spacing:2px;margin-bottom:10px;">CURRENT STOCK</div>
      <div style="color:#10b981;font-size:42px;font-weight:800;line-height:1;">{inventory:,}</div>
      <div style="color:#475569;font-size:12px;margin-top:6px;">units available</div>
    </div>
    <div style="background:linear-gradient(145deg,#0f172a,#1e2937);border:1px solid {'#ef4444' if shortage > 0 else '#334155'};border-radius:18px;padding:28px 20px;text-align:center;box-shadow:0 0 20px rgba(239,68,68,{'0.2' if shortage > 0 else '0'});">
      <div style="font-size:36px;margin-bottom:8px;">{'⚠️' if shortage > 0 else '✅'}</div>
      <div style="color:#94a3b8;font-size:11px;font-weight:700;letter-spacing:2px;margin-bottom:10px;">EXPECTED SHORTAGE</div>
      <div style="color:{'#ef4444' if shortage > 0 else '#22c55e'};font-size:42px;font-weight:800;line-height:1;">{shortage:,}</div>
      <div style="color:#475569;font-size:12px;margin-top:6px;">{'units short' if shortage > 0 else 'no shortage'}</div>
    </div>
    <div style="background:linear-gradient(145deg,#0f172a,#1e2937);border:1px solid {color};border-radius:18px;padding:28px 20px;text-align:center;box-shadow:0 0 20px rgba(0,0,0,0.3);">
      <div style="font-size:36px;margin-bottom:8px;">🔄</div>
      <div style="color:#94a3b8;font-size:11px;font-weight:700;letter-spacing:2px;margin-bottom:10px;">REORDER QTY</div>
      <div style="color:{color};font-size:42px;font-weight:800;line-height:1;">{reorder:,}</div>
      <div style="color:#475569;font-size:12px;margin-top:6px;">units to order</div>
    </div>
  </div>
  <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:20px;margin-bottom:24px;">
    <div style="background:linear-gradient(145deg,#0f172a,#1e2937);border:2px solid {color};border-radius:18px;padding:32px 20px;text-align:center;box-shadow:0 0 30px {color}33;">
      <div style="font-size:56px;margin-bottom:12px;">{icon}</div>
      <div style="color:#94a3b8;font-size:11px;font-weight:700;letter-spacing:2px;margin-bottom:8px;">PRIORITY LEVEL</div>
      <div style="color:{color};font-size:30px;font-weight:800;">{p}</div>
      <div style="background:{color}22;border:1px solid {color}44;border-radius:8px;padding:6px 16px;margin-top:12px;display:inline-block;">
        <span style="color:{color};font-size:12px;font-weight:700;">{'⚡ IMMEDIATE ACTION' if p in ['CRITICAL','HIGH'] else '📋 MONITOR' if p == 'MEDIUM' else '✅ ALL GOOD'}</span>
      </div>
    </div>
    <div style="background:linear-gradient(145deg,#0f172a,#1e2937);border:1px solid #334155;border-radius:18px;padding:32px 24px;">
      <div style="color:#94a3b8;font-size:11px;font-weight:700;letter-spacing:2px;margin-bottom:20px;">❤️ INVENTORY HEALTH</div>
      <div style="font-size:48px;font-weight:800;color:{color};margin-bottom:16px;">{health}%</div>
      <div style="margin-bottom:8px;">{bar_html}</div>
      <div style="color:#475569;font-size:12px;margin-top:12px;">Safety buffer: <span style="color:#8b5cf6;font-weight:700;">{safety:,} units</span></div>
    </div>
    <div style="background:linear-gradient(145deg,#0f172a,#1e2937);border:1px solid #334155;border-radius:18px;padding:32px 24px;text-align:center;">
      <div style="color:#94a3b8;font-size:11px;font-weight:700;letter-spacing:2px;margin-bottom:20px;">📉 DEMAND TREND</div>
      <div style="font-size:22px;font-weight:700;color:{trend_col};margin-bottom:20px;line-height:1.4;">{trend}</div>
      <div style="background:#0f172a;border:1px solid #1e3a8a;border-radius:10px;padding:14px;">
        <div style="color:#94a3b8;font-size:11px;margin-bottom:4px;">DEMAND / STOCK RATIO</div>
        <div style="color:#60a5fa;font-size:26px;font-weight:800;">{ratio:.2f}x</div>
      </div>
    </div>
  </div>
  <div style="background:linear-gradient(145deg,#0f172a,#1e2937);border:1px solid #1e3a8a;border-radius:18px;padding:32px;margin-bottom:24px;">
    <div style="color:#60a5fa;font-size:13px;font-weight:700;letter-spacing:2px;margin-bottom:24px;">🤖 AI RECOMMENDATIONS</div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;">
      <div style="background:#080e1a;border-left:4px solid #3b82f6;border-radius:12px;padding:20px;">
        <div style="color:#3b82f6;font-size:11px;font-weight:700;letter-spacing:1px;margin-bottom:8px;">📦 REORDER ACTION</div>
        <div style="color:#e2e8f0;font-size:14px;line-height:1.6;">{reorder_msg}</div>
      </div>
      <div style="background:#080e1a;border-left:4px solid #10b981;border-radius:12px;padding:20px;">
        <div style="color:#10b981;font-size:11px;font-weight:700;letter-spacing:1px;margin-bottom:8px;">🚚 LOGISTICS PARTNER</div>
        <div style="color:#e2e8f0;font-size:14px;line-height:1.6;"><b>{supplier}</b><br>{sup_tier}</div>
      </div>
      <div style="background:#080e1a;border-left:4px solid #f59e0b;border-radius:12px;padding:20px;">
        <div style="color:#f59e0b;font-size:11px;font-weight:700;letter-spacing:1px;margin-bottom:8px;">💰 COST ANALYSIS</div>
        <div style="color:#e2e8f0;font-size:14px;line-height:1.6;">{cost_msg}</div>
      </div>
      <div style="background:#080e1a;border-left:4px solid #8b5cf6;border-radius:12px;padding:20px;">
        <div style="color:#8b5cf6;font-size:11px;font-weight:700;letter-spacing:1px;margin-bottom:8px;">🌍 REGION INSIGHT</div>
        <div style="color:#e2e8f0;font-size:14px;line-height:1.6;">{region_msg}</div>
      </div>
    </div>
    <div style="background:#080e1a;border-left:4px solid #ec4899;border-radius:12px;padding:20px;margin-top:16px;">
      <div style="color:#ec4899;font-size:11px;font-weight:700;letter-spacing:1px;margin-bottom:8px;">💡 OPTIMISATION TIP</div>
      <div style="color:#e2e8f0;font-size:14px;line-height:1.6;">
        Route consolidation from <b>{warehouse}</b> can reduce logistics cost by <b>15–25%</b>.
        Maintain <b>{safety:,} units</b> as safety buffer. Next review in
        <b>{'3 days' if p == 'CRITICAL' else '1 week' if p == 'HIGH' else '2 weeks' if p == 'MEDIUM' else '1 month'}</b>.
      </div>
    </div>
  </div>
  <div style="text-align:center;padding:16px 0 4px 0;border-top:1px solid #1e2937;">
    <span style="color:#334155;font-size:12px;">📦 LOGX Enterprise &nbsp;|&nbsp; 👤 {employee_name.title()} &nbsp;|&nbsp; 📦 {product} &nbsp;|&nbsp; 🌍 {region}</span>
  </div>
</div>"""

def generate_report(employee_name, employee_code, product, supplier,
                    warehouse, region, inventory, transport_cost):
    if not verify_employee(employee_name, employee_code):
        return """
<div style="font-family:'Segoe UI',Arial,sans-serif;background:#080e1a;padding:60px 40px;text-align:center;border-radius:18px;border:2px solid #ef4444;">
  <div style="font-size:80px;margin-bottom:16px;">🚫</div>
  <div style="color:#ef4444;font-size:28px;font-weight:800;margin-bottom:12px;">Authentication Failed</div>
  <div style="color:#94a3b8;font-size:16px;">Invalid Employee Name or Code.<br>Please check your credentials and try again.</div>
</div>"""
    predicted = predict_demand(product, int(inventory), supplier, warehouse, float(transport_cost), region)
    intel     = inventory_intelligence(predicted, int(inventory))
    return build_output_html(employee_name, product, supplier, warehouse, region,
                             predicted, int(inventory), float(transport_cost), intel)

css = """
* { box-sizing: border-box; }
body, .gradio-container { background: #080e1a !important; font-family: 'Segoe UI', Arial, sans-serif !important; }
footer { display: none !important; }
label > span { font-size: 11px !important; font-weight: 700 !important; color: #64748b !important; letter-spacing: 1.5px !important; text-transform: uppercase !important; }
input, textarea, select, .wrap.svelte-fxypak, .wrap { background: #0f172a !important; border: 1px solid #1e3a8a !important; color: white !important; border-radius: 12px !important; font-size: 15px !important; min-height: 52px !important; padding: 12px 16px !important; }
input:focus, textarea:focus { border-color: #3b82f6 !important; box-shadow: 0 0 0 3px rgba(59,130,246,0.15) !important; outline: none !important; }
input[type=number] { font-size: 18px !important; font-weight: 700 !important; color: #60a5fa !important; }
button.primary { background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%) !important; border: none !important; color: white !important; font-size: 18px !important; font-weight: 700 !important; min-height: 62px !important; border-radius: 14px !important; box-shadow: 0 4px 24px rgba(37,99,235,0.45) !important; width: 100% !important; }
button.primary:hover { transform: translateY(-2px) !important; box-shadow: 0 8px 32px rgba(37,99,235,0.55) !important; }
.gr-row { gap: 20px !important; }
.output-html > div { background: transparent !important; border: none !important; padding: 0 !important; }
"""

# ═══════════════════════════════════════════════════════════════════════════════
# STORY ANIMATION SVG
# Scene timeline (10s loop):
#  0.00–0.15  → Pickers walk out of warehouse door carrying parcels
#  0.15–0.30  → Pickers load coloured boxes onto truck flatbed one by one
#  0.30–0.45  → Loading complete — "LOADED!" badge pops up, pickers step back
#  0.45–0.60  → Truck drives right across scene, exhaust puff
#  0.60–0.75  → Delivery person walks in from right carrying parcel
#  0.75–0.88  → Customer figure appears, hands meet (handoff)
#  0.88–1.00  → "DELIVERED!" badge, customer raises arm, scene resets
# ═══════════════════════════════════════════════════════════════════════════════

STORY_SVG = """
<svg viewBox="0 0 560 170" width="100%" xmlns="http://www.w3.org/2000/svg" style="display:block;border-radius:16px;overflow:hidden;">
  <defs>
    <!-- Sky gradient day-to-dusk -->
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#0a1628"/>
      <stop offset="100%" stop-color="#0f2a5c"/>
    </linearGradient>
    <!-- Ground -->
    <linearGradient id="gnd" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#1e293b"/>
      <stop offset="100%" stop-color="#0f172a"/>
    </linearGradient>
    <!-- Truck body -->
    <linearGradient id="trbody" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#2563eb"/>
      <stop offset="60%" stop-color="#1d4ed8"/>
      <stop offset="100%" stop-color="#1e3a8a"/>
    </linearGradient>
    <!-- Truck cab -->
    <linearGradient id="trcab" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#1e40af"/>
      <stop offset="100%" stop-color="#1e3a8a"/>
    </linearGradient>
    <!-- Cab window shine -->
    <linearGradient id="winsh" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#7dd3fc" stop-opacity="0.7"/>
      <stop offset="100%" stop-color="#0369a1" stop-opacity="0.3"/>
    </linearGradient>
    <!-- Wheel -->
    <radialGradient id="whl" cx="50%" cy="40%" r="55%">
      <stop offset="0%" stop-color="#475569"/>
      <stop offset="70%" stop-color="#1e293b"/>
      <stop offset="100%" stop-color="#0f172a"/>
    </radialGradient>
    <!-- Box colours (3D look: top face lighter, front face normal, side darker) -->
    <linearGradient id="boxR" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#fca5a5"/>
      <stop offset="100%" stop-color="#ef4444"/>
    </linearGradient>
    <linearGradient id="boxG" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#6ee7b7"/>
      <stop offset="100%" stop-color="#10b981"/>
    </linearGradient>
    <linearGradient id="boxY" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#fde68a"/>
      <stop offset="100%" stop-color="#f59e0b"/>
    </linearGradient>
    <linearGradient id="boxP" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#c4b5fd"/>
      <stop offset="100%" stop-color="#8b5cf6"/>
    </linearGradient>
    <!-- House/door gradient -->
    <linearGradient id="houseg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#1e3a8a"/>
      <stop offset="100%" stop-color="#0f172a"/>
    </linearGradient>
    <!-- Road dashes -->
    <clipPath id="sceneClip"><rect x="0" y="0" width="560" height="170"/></clipPath>
  </defs>

  <!-- ── BACKGROUND ── -->
  <rect width="560" height="170" fill="url(#sky)"/>
  <!-- Stars -->
  <circle cx="40"  cy="12" r="0.9" fill="white" opacity="0.5"/>
  <circle cx="110" cy="7"  r="1.1" fill="white" opacity="0.4"/>
  <circle cx="200" cy="18" r="0.8" fill="white" opacity="0.35"/>
  <circle cx="310" cy="6"  r="1.0" fill="white" opacity="0.45"/>
  <circle cx="420" cy="14" r="0.9" fill="white" opacity="0.4"/>
  <circle cx="500" cy="9"  r="0.8" fill="white" opacity="0.3"/>
  <circle cx="540" cy="22" r="0.7" fill="white" opacity="0.35"/>
  <!-- Moon -->
  <circle cx="520" cy="20" r="9"  fill="#dbeafe" opacity="0.18"/>
  <circle cx="524" cy="17" r="7"  fill="#0a1628"  opacity="0.55"/>

  <!-- Ground plane -->
  <rect x="0" y="130" width="560" height="40" fill="url(#gnd)"/>
  <!-- Road surface -->
  <rect x="0" y="133" width="560" height="24" fill="#1e293b"/>
  <rect x="0" y="133" width="560" height="1"  fill="#334155"/>
  <rect x="0" y="156" width="560" height="1"  fill="#334155"/>

  <!-- Road centre dashes (animated scrolling) -->
  <g clip-path="url(#sceneClip)">
    <g id="dashgrp">
      <rect x="0"   y="143" width="36" height="3" rx="1.5" fill="#1e3a8a" opacity="0.6"/>
      <rect x="56"  y="143" width="36" height="3" rx="1.5" fill="#1e3a8a" opacity="0.6"/>
      <rect x="112" y="143" width="36" height="3" rx="1.5" fill="#1e3a8a" opacity="0.6"/>
      <rect x="168" y="143" width="36" height="3" rx="1.5" fill="#1e3a8a" opacity="0.6"/>
      <rect x="224" y="143" width="36" height="3" rx="1.5" fill="#1e3a8a" opacity="0.6"/>
      <rect x="280" y="143" width="36" height="3" rx="1.5" fill="#1e3a8a" opacity="0.6"/>
      <rect x="336" y="143" width="36" height="3" rx="1.5" fill="#1e3a8a" opacity="0.6"/>
      <rect x="392" y="143" width="36" height="3" rx="1.5" fill="#1e3a8a" opacity="0.6"/>
      <rect x="448" y="143" width="36" height="3" rx="1.5" fill="#1e3a8a" opacity="0.6"/>
      <rect x="504" y="143" width="36" height="3" rx="1.5" fill="#1e3a8a" opacity="0.6"/>
      <rect x="560" y="143" width="36" height="3" rx="1.5" fill="#1e3a8a" opacity="0.6"/>
      <!-- Road dashes scroll when truck drives (phase 0.45-0.65) -->
      <animateTransform attributeName="transform" type="translate"
        values="0,0; 0,0; 0,0; 0,0; -56,0; -112,0; 0,0; 0,0"
        keyTimes="0; 0.43; 0.45; 0.55; 0.58; 0.65; 0.67; 1"
        dur="10s" repeatCount="indefinite"/>
    </g>
  </g>

  <!-- ══════════════════════════════════════════
       WAREHOUSE  (left, x=6..106, y=30..130)
  ══════════════════════════════════════════ -->
  <!-- Back wall -->
  <rect x="6" y="38" width="100" height="92" rx="2" fill="#0f172a" stroke="#1e3a8a" stroke-width="1"/>
  <!-- Roof top edge (3D overhang) -->
  <polygon points="4,38 108,38 112,32 0,32" fill="#1e3a8a" opacity="0.9"/>
  <rect x="0" y="30" width="114" height="8" rx="2" fill="#2563eb" opacity="0.7"/>
  <!-- Roof ridge line -->
  <line x1="0" y1="30" x2="114" y2="30" stroke="#60a5fa" stroke-width="0.8" opacity="0.5"/>
  <!-- Header band -->
  <rect x="6" y="38" width="100" height="14" fill="#1e3a8a"/>
  <text x="56" y="49" text-anchor="middle" font-family="Arial" font-size="7" fill="#93c5fd" font-weight="700" letter-spacing="1">WAREHOUSE</text>
  <!-- Left window -->
  <rect x="14" y="58" width="22" height="16" rx="2" fill="#0ea5e9" opacity="0.25" stroke="#1e3a8a" stroke-width="0.8"/>
  <line x1="25" y1="58" x2="25" y2="74" stroke="#1e3a8a" stroke-width="0.5"/>
  <line x1="14" y1="66" x2="36" y2="66" stroke="#1e3a8a" stroke-width="0.5"/>
  <!-- Right window -->
  <rect x="70" y="58" width="22" height="16" rx="2" fill="#0ea5e9" opacity="0.25" stroke="#1e3a8a" stroke-width="0.8"/>
  <line x1="81" y1="58" x2="81" y2="74" stroke="#1e3a8a" stroke-width="0.5"/>
  <line x1="70" y1="66" x2="92" y2="66" stroke="#1e3a8a" stroke-width="0.5"/>
  <!-- Door frame -->
  <rect x="38" y="82" width="30" height="48" rx="2" fill="#0a1628" stroke="#1e3a8a" stroke-width="1"/>
  <!-- Door panels -->
  <rect x="40" y="84" width="12" height="44" rx="1" fill="#0f172a" stroke="#1e3a8a" stroke-width="0.5"/>
  <rect x="54" y="84" width="12" height="44" rx="1" fill="#0f172a" stroke="#1e3a8a" stroke-width="0.5"/>
  <!-- Door handles -->
  <circle cx="52" cy="108" r="1.5" fill="#60a5fa"/>
  <circle cx="56" cy="108" r="1.5" fill="#60a5fa"/>
  <!-- Loading dock step -->
  <rect x="30" y="126" width="46" height="4" rx="1" fill="#1e3a8a" opacity="0.8"/>
  <!-- Shelves visible through door gap (detail) -->
  <line x1="42" y1="96"  x2="66" y2="96"  stroke="#1e3a8a" stroke-width="0.7" opacity="0.5"/>
  <line x1="42" y1="108" x2="66" y2="108" stroke="#1e3a8a" stroke-width="0.7" opacity="0.5"/>
  <!-- Small boxes on shelves -->
  <rect x="44" y="90" width="6" height="6" rx="1" fill="#f59e0b" opacity="0.6"/>
  <rect x="52" y="90" width="6" height="6" rx="1" fill="#10b981" opacity="0.6"/>
  <rect x="44" y="102" width="6" height="6" rx="1" fill="#8b5cf6" opacity="0.6"/>
  <rect x="52" y="102" width="6" height="6" rx="1" fill="#ef4444" opacity="0.6"/>

  <!-- ══════════════════════════════════════════
       CUSTOMER HOUSE  (right, x=450..554)
  ══════════════════════════════════════════ -->
  <rect x="450" y="55" width="104" height="75" rx="2" fill="#0f172a" stroke="#1e3a8a" stroke-width="1"/>
  <!-- Roof -->
  <polygon points="445,55 558,55 502,28" fill="#1e3a8a" opacity="0.95"/>
  <polygon points="445,55 558,55 502,28" fill="none" stroke="#2563eb" stroke-width="0.8" opacity="0.6"/>
  <!-- Chimney -->
  <rect x="520" y="30" width="8" height="18" rx="1" fill="#1e3a8a"/>
  <!-- House windows -->
  <rect x="458" y="68" width="22" height="18" rx="2" fill="#fef08a" opacity="0.3" stroke="#1e3a8a" stroke-width="0.8"/>
  <line x1="469" y1="68" x2="469" y2="86" stroke="#1e3a8a" stroke-width="0.5"/>
  <line x1="458" y1="77" x2="480" y2="77" stroke="#1e3a8a" stroke-width="0.5"/>
  <!-- Warm window glow -->
  <rect x="458" y="68" width="22" height="18" rx="2" fill="#fef08a" opacity="0.1">
    <animate attributeName="opacity" values="0.08;0.18;0.08" dur="3s" repeatCount="indefinite"/>
  </rect>
  <rect x="530" y="68" width="16" height="14" rx="2" fill="#fef08a" opacity="0.2" stroke="#1e3a8a" stroke-width="0.8"/>
  <!-- House door -->
  <rect x="488" y="96" width="28" height="34" rx="2" fill="#0a1628" stroke="#1e3a8a" stroke-width="1"/>
  <rect x="490" y="98" width="12" height="30" rx="1" fill="#0f172a" stroke="#1e3a8a" stroke-width="0.4"/>
  <rect x="504" y="98" width="10" height="30" rx="1" fill="#0f172a" stroke="#1e3a8a" stroke-width="0.4"/>
  <circle cx="502" cy="114" r="1.8" fill="#fef08a" opacity="0.8"/>
  <!-- Door step -->
  <rect x="484" y="128" width="36" height="4" rx="1" fill="#1e3a8a"/>
  <!-- House number -->
  <text x="502" y="92" text-anchor="middle" font-family="Arial" font-size="6" fill="#60a5fa" opacity="0.7">HOME</text>

  <!-- ══════════════════════════════════════════
       SCENE LABELS  (phase badges)
  ══════════════════════════════════════════ -->
  <!-- LOADING badge (phase 0–0.40) -->
  <g>
    <rect x="160" y="28" width="68" height="18" rx="9" fill="#1e3a8a">
      <animate attributeName="opacity" values="1;1;1;1;0;0;0;0;1" keyTimes="0;0.10;0.38;0.42;0.44;0.88;0.90;0.97;1" dur="10s" repeatCount="indefinite"/>
    </rect>
    <text x="194" y="41" text-anchor="middle" font-family="Arial" font-size="8" fill="#93c5fd" font-weight="700" letter-spacing="0.5">
      LOADING...
      <animate attributeName="opacity" values="1;1;1;1;0;0;0;0;1" keyTimes="0;0.10;0.38;0.42;0.44;0.88;0.90;0.97;1" dur="10s" repeatCount="indefinite"/>
    </text>
  </g>
  <!-- DISPATCHED badge (phase 0.44–0.62) -->
  <g opacity="0">
    <animate attributeName="opacity" values="0;0;1;1;1;0;0;0;0" keyTimes="0;0.43;0.46;0.50;0.62;0.65;0.70;0.97;1" dur="10s" repeatCount="indefinite"/>
    <rect x="155" y="28" width="80" height="18" rx="9" fill="#10b981"/>
    <text x="195" y="41" text-anchor="middle" font-family="Arial" font-size="8" fill="white" font-weight="700" letter-spacing="0.5">DISPATCHED! 🚚</text>
  </g>
  <!-- DELIVERED badge (phase 0.82–0.97) -->
  <g opacity="0">
    <animate attributeName="opacity" values="0;0;0;0;0;0;1;1;0" keyTimes="0;0.43;0.50;0.65;0.70;0.80;0.83;0.96;1" dur="10s" repeatCount="indefinite"/>
    <rect x="155" y="28" width="82" height="18" rx="9" fill="#f59e0b"/>
    <text x="196" y="41" text-anchor="middle" font-family="Arial" font-size="8" fill="white" font-weight="700" letter-spacing="0.5">DELIVERED! ✅</text>
  </g>

  <!-- ══════════════════════════════════════════
       PARCELS on ground near warehouse
       (visible phase 0–0.30, disappear as loaded)
  ══════════════════════════════════════════ -->
  <!-- Parcel stack on dock -->
  <g>
    <animate attributeName="opacity" values="1;1;0.6;0;0;0;0;0;1" keyTimes="0;0.14;0.30;0.34;0.44;0.65;0.70;0.97;1" dur="10s" repeatCount="indefinite"/>
    <!-- Box bottom red -->
    <rect x="114" y="112" width="14" height="12" rx="2" fill="url(#boxR)" stroke="#b91c1c" stroke-width="0.7"/>
    <rect x="114" y="112" width="14" height="4"  rx="1" fill="#fca5a5" opacity="0.5"/>
    <!-- Box mid green -->
    <rect x="118" y="102" width="14" height="12" rx="2" fill="url(#boxG)" stroke="#059669" stroke-width="0.7"/>
    <rect x="118" y="102" width="14" height="4"  rx="1" fill="#6ee7b7" opacity="0.5"/>
    <!-- Box top yellow -->
    <rect x="116" y="93"  width="12" height="10" rx="2" fill="url(#boxY)" stroke="#d97706" stroke-width="0.7"/>
    <rect x="116" y="93"  width="12" height="3"  rx="1" fill="#fde68a" opacity="0.5"/>
    <!-- Tape lines on boxes -->
    <line x1="114" y1="118" x2="128" y2="118" stroke="#b91c1c" stroke-width="0.6" opacity="0.8"/>
    <line x1="121" y1="112" x2="121" y2="124" stroke="#b91c1c" stroke-width="0.6" opacity="0.8"/>
  </g>

  <!-- ══════════════════════════════════════════
       PICKER 1  (orange vest, walks out + loads)
  ══════════════════════════════════════════ -->
  <g id="picker1">
    <!--
      Phase 0.00–0.08 : standing inside warehouse (x=155)
      Phase 0.08–0.18 : walks to parcel stack (x=155→130)
      Phase 0.18–0.28 : bends, picks box, straightens
      Phase 0.28–0.38 : walks to truck (x=130→195), carrying box
      Phase 0.38–0.42 : loads box, returns (x=195→145)
      Phase 0.42–1.00 : waits at side, waves
    -->
    <animateTransform attributeName="transform" type="translate"
      values="0,0; 0,0; -22,0; -22,0; -22,0; 40,0; -10,0; -10,0; -10,0; 0,0"
      keyTimes="0; 0.07; 0.18; 0.20; 0.28; 0.38; 0.43; 0.65; 0.97; 1"
      dur="10s" repeatCount="indefinite"/>
    <!-- Body (orange vest) -->
    <rect x="148" y="98" width="12" height="20" rx="3" fill="#f97316"/>
    <!-- Vest stripe -->
    <rect x="148" y="103" width="12" height="3" fill="#fbbf24" opacity="0.8"/>
    <!-- Head -->
    <circle cx="154" cy="94" r="6.5" fill="#fcd34d"/>
    <!-- Hair -->
    <rect x="148" y="88" width="12" height="5" rx="3" fill="#78350f"/>
    <!-- Eyes -->
    <circle cx="151" cy="93" r="1" fill="#1e293b"/>
    <circle cx="157" cy="93" r="1" fill="#1e293b"/>
    <!-- Smile -->
    <path d="M151,97 Q154,100 157,97" fill="none" stroke="#1e293b" stroke-width="0.8"/>
    <!-- Left arm -->
    <rect x="140" y="100" width="8" height="4" rx="2" fill="#f97316">
      <!-- Arm swings when walking -->
      <animateTransform attributeName="transform" type="rotate"
        values="0,144,102; 20,144,102; -20,144,102; 0,144,102"
        keyTimes="0; 0.25; 0.75; 1" dur="0.6s" repeatCount="indefinite"/>
    </rect>
    <!-- Right arm (holding box phase 0.28–0.42) -->
    <rect x="160" y="100" width="8" height="4" rx="2" fill="#f97316"/>
    <!-- Carried box (appears phase 0.22–0.40) -->
    <g>
      <animate attributeName="opacity" values="0;0;1;1;1;0;0;0;0;0" keyTimes="0;0.21;0.23;0.28;0.39;0.41;0.44;0.65;0.97;1" dur="10s" repeatCount="indefinite"/>
      <rect x="156" y="92" width="10" height="9" rx="2" fill="url(#boxR)" stroke="#b91c1c" stroke-width="0.7"/>
      <rect x="156" y="92" width="10" height="3" rx="1" fill="#fca5a5" opacity="0.6"/>
    </g>
    <!-- Legs -->
    <rect x="150" y="117" width="5" height="13" rx="2" fill="#1e3a8a">
      <animateTransform attributeName="transform" type="rotate"
        values="0,152,117; 15,152,117; -15,152,117; 0,152,117"
        keyTimes="0; 0.25; 0.75; 1" dur="0.6s" repeatCount="indefinite"/>
    </rect>
    <rect x="157" y="117" width="5" height="13" rx="2" fill="#1e3a8a">
      <animateTransform attributeName="transform" type="rotate"
        values="0,159,117; -15,159,117; 15,159,117; 0,159,117"
        keyTimes="0; 0.25; 0.75; 1" dur="0.6s" repeatCount="indefinite"/>
    </rect>
  </g>

  <!-- ══════════════════════════════════════════
       PICKER 2  (purple vest, second loader)
  ══════════════════════════════════════════ -->
  <g id="picker2">
    <animateTransform attributeName="transform" type="translate"
      values="0,0; 0,0; -18,0; -18,0; 48,0; 48,0; -8,0; -8,0; 0,0"
      keyTimes="0; 0.15; 0.25; 0.30; 0.42; 0.45; 0.48; 0.97; 1"
      dur="10s" repeatCount="indefinite"/>
    <!-- Body -->
    <rect x="150" y="100" width="11" height="18" rx="3" fill="#8b5cf6"/>
    <!-- Vest stripe -->
    <rect x="150" y="105" width="11" height="3" fill="#c4b5fd" opacity="0.8"/>
    <!-- Head -->
    <circle cx="155.5" cy="96" r="6" fill="#fdba74"/>
    <!-- Hair -->
    <rect x="150" y="91" width="11" height="4" rx="2" fill="#374151"/>
    <!-- Eyes -->
    <circle cx="153" cy="95" r="0.9" fill="#1e293b"/>
    <circle cx="158" cy="95" r="0.9" fill="#1e293b"/>
    <!-- Arms -->
    <rect x="142" y="102" width="8" height="4" rx="2" fill="#8b5cf6">
      <animateTransform attributeName="transform" type="rotate"
        values="0,146,104; -20,146,104; 20,146,104; 0,146,104"
        keyTimes="0; 0.25; 0.75; 1" dur="0.55s" repeatCount="indefinite"/>
    </rect>
    <rect x="161" y="102" width="8" height="4" rx="2" fill="#8b5cf6"/>
    <!-- Carried parcel (phase 0.25–0.44) -->
    <g>
      <animate attributeName="opacity" values="0;0;1;1;1;0;0;0;0" keyTimes="0;0.24;0.26;0.30;0.43;0.46;0.65;0.97;1" dur="10s" repeatCount="indefinite"/>
      <rect x="158" y="94" width="9" height="9" rx="2" fill="url(#boxG)" stroke="#059669" stroke-width="0.7"/>
      <rect x="158" y="94" width="9" height="3" rx="1" fill="#6ee7b7" opacity="0.6"/>
    </g>
    <!-- Legs -->
    <rect x="151" y="117" width="4" height="13" rx="2" fill="#0f172a">
      <animateTransform attributeName="transform" type="rotate"
        values="0,153,117; -15,153,117; 15,153,117; 0,153,117"
        keyTimes="0; 0.25; 0.75; 1" dur="0.55s" repeatCount="indefinite"/>
    </rect>
    <rect x="157" y="117" width="4" height="13" rx="2" fill="#0f172a">
      <animateTransform attributeName="transform" type="rotate"
        values="0,159,117; 15,159,117; -15,159,117; 0,159,117"
        keyTimes="0; 0.25; 0.75; 1" dur="0.55s" repeatCount="indefinite"/>
    </rect>
  </g>

  <!-- ══════════════════════════════════════════
       TRUCK  (parked phase 0–0.43, drives phase 0.45–0.65)
       Truck body x=195..365, cab x=365..430
  ══════════════════════════════════════════ -->
  <g clip-path="url(#sceneClip)">
    <g id="truckgrp">
      <animateTransform id="truckdrive" attributeName="transform" type="translate"
        values="0,0; 0,0; 0,0; 600,0; 600,0; 0,0"
        keyTimes="0; 0.43; 0.46; 0.65; 0.97; 1"
        dur="10s" repeatCount="indefinite"/>

      <!-- Flatbed / cargo floor -->
      <rect x="195" y="115" width="172" height="15" rx="2" fill="#1e3a8a" stroke="#334155" stroke-width="0.8"/>

      <!-- Truck body (cargo box) -->
      <rect x="195" y="72" width="170" height="43" rx="3" fill="url(#trbody)" stroke="#1e3a8a" stroke-width="1.2"/>
      <!-- Side ribbing (3D panel lines) -->
      <line x1="225" y1="72" x2="225" y2="115" stroke="#1e40af" stroke-width="0.6" opacity="0.7"/>
      <line x1="265" y1="72" x2="265" y2="115" stroke="#1e40af" stroke-width="0.6" opacity="0.7"/>
      <line x1="305" y1="72" x2="305" y2="115" stroke="#1e40af" stroke-width="0.6" opacity="0.7"/>
      <line x1="345" y1="72" x2="345" y2="115" stroke="#1e40af" stroke-width="0.6" opacity="0.7"/>
      <!-- Top highlight -->
      <rect x="195" y="72" width="170" height="6" rx="2" fill="#3b82f6" opacity="0.35"/>
      <!-- LOGX text on truck -->
      <text x="281" y="98" text-anchor="middle" font-family="Arial" font-size="15" fill="white" font-weight="900" letter-spacing="4" opacity="0.95">LOGX</text>
      <!-- Sub brand -->
      <text x="281" y="110" text-anchor="middle" font-family="Arial" font-size="6" fill="#93c5fd" letter-spacing="2" opacity="0.7">EXPRESS LOGISTICS</text>
      <!-- Rear door handle -->
      <rect x="195" y="91" width="4" height="12" rx="2" fill="#1e3a8a"/>
      <circle cx="197" cy="97" r="2" fill="#60a5fa" opacity="0.8"/>

      <!-- Boxes inside truck (loaded, phase 0.32+) -->
      <g>
        <animate attributeName="opacity" values="0;0;0;0;1;1;1;0;0" keyTimes="0;0.28;0.30;0.31;0.33;0.65;0.70;0.97;1" dur="10s" repeatCount="indefinite"/>
        <!-- Row of coloured boxes visible through gap -->
        <rect x="210" y="82" width="14" height="12" rx="2" fill="url(#boxR)" opacity="0.9"/>
        <rect x="226" y="82" width="14" height="12" rx="2" fill="url(#boxG)" opacity="0.9"/>
        <rect x="242" y="82" width="14" height="12" rx="2" fill="url(#boxY)" opacity="0.9"/>
        <rect x="258" y="82" width="14" height="12" rx="2" fill="url(#boxP)" opacity="0.9"/>
        <rect x="274" y="82" width="14" height="12" rx="2" fill="url(#boxR)" opacity="0.8"/>
        <rect x="290" y="82" width="14" height="12" rx="2" fill="url(#boxG)" opacity="0.8"/>
        <!-- Top face highlights -->
        <rect x="210" y="82" width="14" height="4" rx="1" fill="#fca5a5" opacity="0.5"/>
        <rect x="226" y="82" width="14" height="4" rx="1" fill="#6ee7b7" opacity="0.5"/>
        <rect x="242" y="82" width="14" height="4" rx="1" fill="#fde68a" opacity="0.5"/>
        <rect x="258" y="82" width="14" height="4" rx="1" fill="#c4b5fd" opacity="0.5"/>
      </g>

      <!-- CAB -->
      <rect x="365" y="80" width="66" height="50" rx="6" fill="url(#trcab)" stroke="#1e3a8a" stroke-width="1.2"/>
      <!-- Cab top bevel -->
      <rect x="365" y="80" width="66" height="7" rx="4" fill="#2563eb" opacity="0.5"/>
      <!-- Windshield -->
      <rect x="372" y="86" width="44" height="26" rx="4" fill="url(#winsh)" stroke="#38bdf8" stroke-width="0.8"/>
      <!-- Windshield glare -->
      <line x1="376" y1="88" x2="388" y2="108" stroke="white" stroke-width="1" opacity="0.15"/>
      <!-- Door line -->
      <line x1="388" y1="86" x2="388" y2="130" stroke="#1e3a8a" stroke-width="0.8"/>
      <!-- Door handle -->
      <rect x="380" y="108" width="7" height="3" rx="1.5" fill="#60a5fa" opacity="0.8"/>
      <!-- Exhaust pipe -->
      <rect x="425" y="72" width="5" height="14" rx="2" fill="#334155"/>
      <!-- Headlight -->
      <rect x="428" y="90" width="5" height="8" rx="2" fill="#fef08a" opacity="0.9">
        <animate attributeName="opacity" values="0.4;0.9;0.4" dur="0.8s" repeatCount="indefinite" begin="truckdrive.begin"/>
      </rect>
      <!-- Step -->
      <rect x="425" y="118" width="14" height="6" rx="2" fill="#0f172a" stroke="#334155" stroke-width="0.5"/>

      <!-- WHEELS -->
      <!-- Rear wheel -->
      <circle cx="248" cy="131" r="15" fill="url(#whl)" stroke="#475569" stroke-width="1.5"/>
      <circle cx="248" cy="131" r="7"  fill="#334155"/>
      <circle cx="248" cy="131" r="3"  fill="#64748b"/>
      <!-- Lug nuts -->
      <circle cx="248" cy="121" r="1.5" fill="#94a3b8"/>
      <circle cx="248" cy="141" r="1.5" fill="#94a3b8"/>
      <circle cx="238" cy="131" r="1.5" fill="#94a3b8"/>
      <circle cx="258" cy="131" r="1.5" fill="#94a3b8"/>
      <!-- Rear wheel spin -->
      <g>
        <animateTransform attributeName="transform" type="rotate"
          values="0,248,131; 360,248,131" dur="0.6s" repeatCount="indefinite" begin="truckdrive.begin"/>
        <line x1="248" y1="118" x2="248" y2="144" stroke="#475569" stroke-width="1.2"/>
        <line x1="235" y1="131" x2="261" y2="131" stroke="#475569" stroke-width="1.2"/>
      </g>
      <!-- Front wheel -->
      <circle cx="398" cy="131" r="15" fill="url(#whl)" stroke="#475569" stroke-width="1.5"/>
      <circle cx="398" cy="131" r="7"  fill="#334155"/>
      <circle cx="398" cy="131" r="3"  fill="#64748b"/>
      <circle cx="398" cy="121" r="1.5" fill="#94a3b8"/>
      <circle cx="398" cy="141" r="1.5" fill="#94a3b8"/>
      <circle cx="388" cy="131" r="1.5" fill="#94a3b8"/>
      <circle cx="408" cy="131" r="1.5" fill="#94a3b8"/>
      <g>
        <animateTransform attributeName="transform" type="rotate"
          values="0,398,131; 360,398,131" dur="0.6s" repeatCount="indefinite" begin="truckdrive.begin"/>
        <line x1="398" y1="118" x2="398" y2="144" stroke="#475569" stroke-width="1.2"/>
        <line x1="385" y1="131" x2="411" y2="131" stroke="#475569" stroke-width="1.2"/>
      </g>
    </g>
  </g>

  <!-- ══════════════════════════════════════════
       EXHAUST PUFFS  (phase 0.46–0.65)
  ══════════════════════════════════════════ -->
  <g opacity="0" clip-path="url(#sceneClip)">
    <animate attributeName="opacity" values="0;0;1;1;0;0;0" keyTimes="0;0.45;0.48;0.60;0.65;0.97;1" dur="10s" repeatCount="indefinite"/>
    <circle cx="194" cy="80" r="5" fill="#94a3b8" opacity="0.35">
      <animate attributeName="r"       values="4;10;16"  dur="1s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.4;0.2;0" dur="1s" repeatCount="indefinite"/>
      <animate attributeName="cy"      values="80;68;55"  dur="1s" repeatCount="indefinite"/>
    </circle>
    <circle cx="188" cy="76" r="4" fill="#94a3b8" opacity="0.25">
      <animate attributeName="r"       values="3;8;14"   dur="1.2s" repeatCount="indefinite" begin="0.2s"/>
      <animate attributeName="opacity" values="0.3;0.15;0" dur="1.2s" repeatCount="indefinite" begin="0.2s"/>
      <animate attributeName="cy"      values="76;62;48"  dur="1.2s" repeatCount="indefinite" begin="0.2s"/>
    </circle>
  </g>

  <!-- ══════════════════════════════════════════
       DELIVERY PERSON  (green vest, phase 0.65–0.90)
       Walks from right edge (x=490) toward customer door (x=450)
  ══════════════════════════════════════════ -->
  <g id="delivperson" opacity="0">
    <animate attributeName="opacity" values="0;0;0;0;1;1;1;0;0" keyTimes="0;0.43;0.63;0.66;0.68;0.78;0.88;0.92;1" dur="10s" repeatCount="indefinite"/>
    <animateTransform attributeName="transform" type="translate"
      values="60,0; 60,0; 60,0; 60,0; 60,0; 0,0; -20,0; -20,0; 60,0"
      keyTimes="0; 0.43; 0.63; 0.66; 0.68; 0.80; 0.88; 0.97; 1"
      dur="10s" repeatCount="indefinite"/>
    <!-- Body (green vest) -->
    <rect x="410" y="98" width="12" height="20" rx="3" fill="#10b981"/>
    <rect x="410" y="103" width="12" height="3" fill="#6ee7b7" opacity="0.8"/>
    <!-- Head -->
    <circle cx="416" cy="94" r="6.5" fill="#fdba74"/>
    <rect x="410" y="89" width="12" height="4" rx="2" fill="#1f2937"/>
    <circle cx="413" cy="93" r="1" fill="#1e293b"/>
    <circle cx="419" cy="93" r="1" fill="#1e293b"/>
    <path d="M413,97 Q416,100 419,97" fill="none" stroke="#1e293b" stroke-width="0.8"/>
    <!-- Cap -->
    <rect x="409" y="87" width="14" height="4" rx="2" fill="#065f46"/>
    <rect x="406" y="89" width="6"  height="2" rx="1" fill="#065f46"/>
    <!-- Arms - left free, right holding parcel -->
    <rect x="402" y="100" width="8" height="4" rx="2" fill="#10b981">
      <animateTransform attributeName="transform" type="rotate"
        values="0,406,102; 20,406,102; -20,406,102; 0,406,102"
        keyTimes="0; 0.25; 0.75; 1" dur="0.6s" repeatCount="indefinite"/>
    </rect>
    <rect x="422" y="98" width="8" height="4" rx="2" fill="#10b981"/>
    <!-- Delivery parcel in hand -->
    <rect x="420" y="90" width="12" height="10" rx="2" fill="url(#boxY)" stroke="#d97706" stroke-width="0.8"/>
    <rect x="420" y="90" width="12" height="3"  rx="1" fill="#fde68a" opacity="0.6"/>
    <!-- Tape cross -->
    <line x1="426" y1="90" x2="426" y2="100" stroke="#d97706" stroke-width="0.6" opacity="0.7"/>
    <line x1="420" y1="95" x2="432" y2="95"  stroke="#d97706" stroke-width="0.6" opacity="0.7"/>
    <!-- Legs -->
    <rect x="411" y="117" width="5" height="13" rx="2" fill="#0f172a">
      <animateTransform attributeName="transform" type="rotate"
        values="0,413,117; 15,413,117; -15,413,117; 0,413,117"
        keyTimes="0; 0.25; 0.75; 1" dur="0.6s" repeatCount="indefinite"/>
    </rect>
    <rect x="418" y="117" width="5" height="13" rx="2" fill="#0f172a">
      <animateTransform attributeName="transform" type="rotate"
        values="0,420,117; -15,420,117; 15,420,117; 0,420,117"
        keyTimes="0; 0.25; 0.75; 1" dur="0.6s" repeatCount="indefinite"/>
    </rect>
  </g>

  <!-- ══════════════════════════════════════════
       CUSTOMER  (blue shirt, appears at door phase 0.80)
  ══════════════════════════════════════════ -->
  <g id="customer" opacity="0">
    <animate attributeName="opacity" values="0;0;0;0;0;0;1;1;0" keyTimes="0;0.43;0.63;0.70;0.75;0.79;0.81;0.96;1" dur="10s" repeatCount="indefinite"/>
    <!-- Body -->
    <rect x="476" y="100" width="12" height="20" rx="3" fill="#3b82f6"/>
    <!-- Shirt stripe -->
    <rect x="476" y="105" width="12" height="3" fill="#93c5fd" opacity="0.7"/>
    <!-- Head -->
    <circle cx="482" cy="96" r="6.5" fill="#fcd34d"/>
    <rect x="477" y="91" width="10" height="4" rx="2" fill="#92400e"/>
    <circle cx="479" cy="95" r="1"   fill="#1e293b"/>
    <circle cx="485" cy="95" r="1"   fill="#1e293b"/>
    <!-- Big happy smile on delivery -->
    <path d="M479,99 Q482,103 485,99" fill="none" stroke="#1e293b" stroke-width="1"/>
    <!-- Arms reaching out -->
    <rect x="466" y="100" width="10" height="4" rx="2" fill="#3b82f6">
      <!-- Raise arm on delivery -->
      <animateTransform attributeName="transform" type="rotate"
        values="0,468,102; -40,468,102; -40,468,102; 0,468,102"
        keyTimes="0; 0.84; 0.94; 1" dur="10s" repeatCount="indefinite"/>
    </rect>
    <rect x="488" y="100" width="10" height="4" rx="2" fill="#3b82f6"/>
    <!-- Legs -->
    <rect x="477" y="119" width="5" height="11" rx="2" fill="#1e3a8a"/>
    <rect x="484" y="119" width="5" height="11" rx="2" fill="#1e3a8a"/>
  </g>

  <!-- ══════════════════════════════════════════
       HANDOFF SPARKLE  (phase 0.84–0.92)
  ══════════════════════════════════════════ -->
  <g opacity="0">
    <animate attributeName="opacity" values="0;0;0;0;0;0;1;0;0;0" keyTimes="0;0.43;0.63;0.70;0.78;0.83;0.86;0.90;0.97;1" dur="10s" repeatCount="indefinite"/>
    <circle cx="448" cy="96" r="6" fill="none" stroke="#fef08a" stroke-width="1.5">
      <animate attributeName="r"       values="4;10;4"   dur="0.5s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.9;0.3;0.9" dur="0.5s" repeatCount="indefinite"/>
    </circle>
    <line x1="448" y1="82" x2="448" y2="88" stroke="#fef08a" stroke-width="1.5" stroke-linecap="round"/>
    <line x1="448" y1="104" x2="448" y2="110" stroke="#fef08a" stroke-width="1.5" stroke-linecap="round"/>
    <line x1="434" y1="96" x2="440" y2="96" stroke="#fef08a" stroke-width="1.5" stroke-linecap="round"/>
    <line x1="456" y1="96" x2="462" y2="96" stroke="#fef08a" stroke-width="1.5" stroke-linecap="round"/>
    <text x="448" y="80" text-anchor="middle" font-family="Arial" font-size="7" fill="#fef08a" font-weight="700">YAY!</text>
  </g>

</svg>
"""

with gr.Blocks(title="LOGX Supply Chain", theme=gr.themes.Soft(), css=css) as app:

    gr.HTML(f"""
    <link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@700;900&family=Exo+2:wght@300;400;600;700&display=swap" rel="stylesheet">
    <div style="background:linear-gradient(135deg,#020817 0%,#0a1628 35%,#0f2257 70%,#1a3480 100%);border-radius:24px;padding:36px 48px 28px 48px;margin:12px 0 32px 0;border:1px solid rgba(59,130,246,0.25);">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:24px;margin-bottom:24px;">
        <div style="flex-shrink:0;">
          <div style="font-family:'Orbitron',monospace;font-weight:900;font-size:52px;letter-spacing:6px;line-height:1;background:linear-gradient(90deg,#ffffff 0%,#93c5fd 55%,#60a5fa 100%);-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;margin-bottom:8px;">LOGX</div>
          <div style="font-family:'Exo 2',sans-serif;font-weight:300;font-size:12px;letter-spacing:4px;color:#93c5fd;text-transform:uppercase;margin-bottom:4px;">Logistics Supply Chain Optimisation</div>
          <div style="font-family:'Exo 2',sans-serif;font-weight:600;font-size:10px;letter-spacing:2px;color:#3b82f6;text-transform:uppercase;">AI-Powered Enterprise Decision Platform</div>
          <div style="margin-top:12px;display:inline-block;background:rgba(37,99,235,0.15);border:1px solid rgba(59,130,246,0.3);border-radius:8px;padding:5px 14px;">
            <span style="font-family:'Orbitron',monospace;color:#60a5fa;font-size:10px;letter-spacing:2px;">v 2.0 &nbsp;ENTERPRISE</span>
          </div>
        </div>
        <div style="flex:1;min-width:0;max-width:560px;">
          {STORY_SVG}
        </div>
      </div>
      <div style="display:flex;gap:28px;flex-wrap:wrap;padding-top:18px;border-top:1px solid rgba(59,130,246,0.12);">
        <span style="font-family:'Exo 2',sans-serif;font-size:13px;color:#bfdbfe;opacity:0.85;">🤖 AI Demand Forecasting</span>
        <span style="font-family:'Exo 2',sans-serif;font-size:13px;color:#bfdbfe;opacity:0.85;">⚡ Real-Time Intelligence</span>
        <span style="font-family:'Exo 2',sans-serif;font-size:13px;color:#bfdbfe;opacity:0.85;">🚛 Route Optimisation</span>
        <span style="font-family:'Exo 2',sans-serif;font-size:13px;color:#bfdbfe;opacity:0.85;">📊 Enterprise Decisions</span>
      </div>
    </div>
    """)

    gr.HTML("""
    <div style="display:flex;align-items:center;gap:12px;margin-bottom:16px;">
      <div style="background:#1e3a8a;border-radius:8px;padding:4px 14px;"><span style="color:#93c5fd;font-size:11px;font-weight:700;letter-spacing:2px;">STEP 1</span></div>
      <span style="color:#475569;font-size:13px;font-weight:600;">Enter your credentials and supply chain parameters</span>
    </div>
    """)

    with gr.Row(equal_height=False):
        with gr.Column(scale=1, min_width=260):
            gr.HTML("""<div style="background:#0f172a;border:1px solid #1e3a8a;border-radius:18px;padding:28px 24px;">
              <div style="color:#60a5fa;font-size:11px;font-weight:700;letter-spacing:2px;margin-bottom:20px;display:flex;align-items:center;gap:8px;"><span style="font-size:18px;">👤</span> EMPLOYEE AUTH</div>""")
            employee_name = gr.Dropdown(choices=list(valid_employees.keys()), label="Employee Name", value="harsha")
            gr.HTML("<div style='height:14px'></div>")
            employee_code = gr.Textbox(label="Employee Code", type="password", placeholder="Enter secure code")
            gr.HTML("</div>")

        with gr.Column(scale=3):
            gr.HTML("""<div style="background:#0f172a;border:1px solid #1e3a8a;border-radius:18px;padding:28px 28px;">
              <div style="color:#60a5fa;font-size:11px;font-weight:700;letter-spacing:2px;margin-bottom:22px;display:flex;align-items:center;gap:8px;"><span style="font-size:18px;">📦</span> SUPPLY CHAIN PARAMETERS</div>""")
            with gr.Row():
                product  = gr.Dropdown(choices=product_list,  label="Product Category", value="Electronics & Gadgets")
                supplier = gr.Dropdown(choices=supplier_list, label="Logistics Partner", value="Delhivery")
                region   = gr.Dropdown(choices=region_list,   label="Delivery Region",  value="Andhra Pradesh")
            gr.HTML("<div style='height:18px'></div>")
            with gr.Row():
                warehouse      = gr.Dropdown(choices=warehouse_list, label="Warehouse Hub",            value="Gajuwaka Distribution Hub")
                inventory      = gr.Number(value=650,  label="Current Inventory (units)", precision=0)
                transport_cost = gr.Number(value=200,  label="Transport Cost (₹ / Trip)", precision=0)
            gr.HTML("</div>")

    gr.HTML("<div style='height:28px'></div>")
    gr.HTML("""
    <div style="display:flex;align-items:center;gap:12px;margin-bottom:16px;">
      <div style="background:#1e3a8a;border-radius:8px;padding:4px 14px;"><span style="color:#93c5fd;font-size:11px;font-weight:700;letter-spacing:2px;">STEP 2</span></div>
      <span style="color:#475569;font-size:13px;font-weight:600;">Click to generate AI-powered supply chain analysis</span>
    </div>
    """)

    predict_btn = gr.Button("🚀   Generate AI Enterprise Report", variant="primary", size="large")

    gr.HTML("<div style='height:36px'></div>")
    gr.HTML("""
    <div style="display:flex;align-items:center;gap:12px;margin-bottom:20px;">
      <div style="background:#1e3a8a;border-radius:8px;padding:4px 14px;"><span style="color:#93c5fd;font-size:11px;font-weight:700;letter-spacing:2px;">STEP 3</span></div>
      <span style="color:#475569;font-size:13px;font-weight:600;">Real-time AI prediction results with full supply chain analysis</span>
    </div>
    """)

    output_panel = gr.HTML(
        value="""<div style="font-family:'Segoe UI',Arial,sans-serif;background:#0f172a;border:1px dashed #1e3a8a;border-radius:20px;padding:60px 40px;text-align:center;">
      <div style="font-size:64px;margin-bottom:16px;opacity:0.4;">📊</div>
      <div style="color:#334155;font-size:18px;font-weight:600;margin-bottom:8px;">Results will appear here</div>
      <div style="color:#1e3a8a;font-size:14px;">Fill in the parameters above and click Generate Report</div>
    </div>""",
        elem_classes="output-html"
    )

    gr.HTML("""
    <div style="text-align:center;margin-top:40px;padding:20px 0;border-top:1px solid #0f172a;">
      <span style="color:#1e3a8a;font-size:12px;">📦 LOGX Enterprise Command Center &nbsp;·&nbsp; 🤖 AI-Powered Supply Chain Intelligence &nbsp;·&nbsp; 🔒 Confidential — Internal Use Only</span>
    </div>
    """)

    predict_btn.click(
        fn=generate_report,
        inputs=[employee_name, employee_code, product, supplier, warehouse, region, inventory, transport_cost],
        outputs=[output_panel]
    )

print("🚀 LOGX Enterprise Command Center — Ready!")
app.launch(debug=False, show_error=True)


