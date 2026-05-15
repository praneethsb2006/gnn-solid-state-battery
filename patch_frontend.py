import os

# 1. Patch DashboardPage.jsx
dashboard_path = r"d:\GNN\frontend\src\pages\DashboardPage.jsx"
with open(dashboard_path, "r", encoding="utf-8") as f:
    content = f.read()

target_jsx = """                </div>
              </div>
            )}
          </section>

          <section className="card battery-card animate-in d4">"""

replacement_jsx = """                </div>
                {prediction.batteryFeasibility && (
                  <div className={`battery-feasibility-banner ${prediction.batteryFeasibility.possible ? 'feasible' : 'infeasible'}`}>
                    <div className="bf-header">
                      <span className="bf-icon">{prediction.batteryFeasibility.possible ? '✓' : '⚠'}</span>
                      <span className="bf-title">{prediction.batteryFeasibility.label}</span>
                    </div>
                    <div className="bf-summary">{prediction.batteryFeasibility.summary}</div>
                  </div>
                )}
              </div>
            )}
          </section>

          <section className="card battery-card animate-in d4">"""

if target_jsx in content and "battery-feasibility-banner" not in content:
    content = content.replace(target_jsx, replacement_jsx)
    with open(dashboard_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("Patched DashboardPage.jsx successfully.")
else:
    print("Could not find target JSX or already patched in DashboardPage.jsx")


# 2. Patch index.css
css_path = r"d:\GNN\frontend\src\index.css"
with open(css_path, "r", encoding="utf-8") as f:
    css_content = f.read()

css_append = """
/* Battery Feasibility Banner */
.battery-feasibility-banner {
  margin-top: 1.5rem;
  padding: 1.25rem;
  border-radius: 16px;
  background: rgba(10, 4, 20, 0.4);
  border: 1px solid rgba(255, 255, 255, 0.05);
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  transition: all 0.3s ease;
}

.battery-feasibility-banner.feasible {
  background: rgba(16, 185, 129, 0.08);
  border-color: rgba(16, 185, 129, 0.3);
  box-shadow: 0 4px 20px rgba(16, 185, 129, 0.05);
}

.battery-feasibility-banner.infeasible {
  background: rgba(245, 158, 11, 0.08);
  border-color: rgba(245, 158, 11, 0.3);
  box-shadow: 0 4px 20px rgba(245, 158, 11, 0.05);
}

.bf-header {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.bf-icon {
  font-size: 1.25rem;
}

.feasible .bf-icon, .feasible .bf-title {
  color: #34d399;
}

.infeasible .bf-icon, .infeasible .bf-title {
  color: #fbbf24;
}

.bf-title {
  font-weight: 600;
  font-size: 1.1rem;
  letter-spacing: 0.02em;
}

.bf-summary {
  color: #94a3b8;
  font-size: 0.95rem;
  line-height: 1.4;
}
"""

if ".battery-feasibility-banner" not in css_content:
    with open(css_path, "a", encoding="utf-8") as f:
        f.write(css_append)
    print("Patched index.css successfully.")
else:
    print("index.css already patched.")
