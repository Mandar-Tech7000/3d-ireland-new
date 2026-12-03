// Dublin 3D Cadastre - Audit & Compliance Engine

async function runTopologyAudit() {
    const resDiv = document.getElementById('audit-result');
    resDiv.innerHTML = `
        <div style="background:#0f172a; padding:10px; border-radius:6px; border:1px solid #38bdf8; font-size:11px; text-align:center;">
            <span style="color:#38bdf8;">Auditing ISO 19152 3D volumetric topology...</span>
        </div>
    `;

    try {
        const resp = await fetch('/api/v1/audit/topology');
        const data = await resp.json();

        const isClean = data.anomalies_detected === 0;
        const color = isClean ? '#10b981' : '#f43f5e';
        const bg = isClean ? 'rgba(16, 185, 129, 0.15)' : 'rgba(244, 63, 94, 0.15)';

        resDiv.innerHTML = `
            <div style="background:${bg}; padding:10px; border-radius:6px; border:1px solid ${color}; font-size:11px; margin-top:8px;">
                <div style="display:flex; justify-content:space-between; font-weight:700; color:${color};">
                    <span>${isClean ? '✅ TOPOLOGY VERIFIED' : '⚠️ ANOMALIES DETECTED'}</span>
                    <span>${data.units_audited} Units</span>
                </div>
                <p style="margin-top:5px; color:#e2e8f0; font-size:10px;">
                    ${isClean ? 
                        'All vertical floor slabs & subterranean infrastructure satisfy ISO 19152 non-penetration topology constraints.' : 
                        `${data.anomalies_detected} volumetric anomalies identified.`}
                </p>
                <div style="font-size:9px; color:var(--text-muted); margin-top:4px;">
                    Standard: ISO 19152:2012 LADM
                </div>
            </div>
        `;
    } catch (e) {
        resDiv.innerHTML = `
            <div style="background:rgba(244,63,94,0.15); padding:8px; border-radius:6px; border:1px solid #f43f5e; font-size:11px; color:#f87171;">
                Audit execution failed. Verify engine connectivity.
            </div>
        `;
    }
}

async function runPlanningAudit() {
    const resDiv = document.getElementById('audit-result');
    resDiv.innerHTML = `
        <div style="background:#0f172a; padding:10px; border-radius:6px; border:1px solid #059669; font-size:11px; text-align:center;">
            <span style="color:#34d399;">Evaluating Dublin City Dev Plan 2022-2028 Height Caps...</span>
        </div>
    `;

    try {
        const resp = await fetch('/api/v1/audit/planning');
        const data = await resp.json();

        resDiv.innerHTML = `
            <div style="background:rgba(5, 150, 105, 0.15); padding:10px; border-radius:6px; border:1px solid #10b981; font-size:11px; margin-top:8px;">
                <div style="display:flex; justify-content:space-between; font-weight:700; color:#34d399;">
                    <span>📜 DCCDP COMPLIANCE</span>
                    <span>${data.compliance_rate_pct}% Pass</span>
                </div>
                <p style="margin-top:5px; color:#e2e8f0; font-size:10px;">
                    Evaluated <strong>${data.buildings_evaluated}</strong> structures against Dublin Docklands SDZ landmark height thresholds (Capital Dock 79m, Exo 73m within 88m statutory envelope).
                </p>
                <div style="font-size:9px; color:var(--text-muted); margin-top:4px;">
                    Framework: Dublin City Development Plan 2022-2028
                </div>
            </div>
        `;
    } catch (e) {
        resDiv.innerHTML = `
            <div style="background:rgba(244,63,94,0.15); padding:8px; border-radius:6px; border:1px solid #f43f5e; font-size:11px; color:#f87171;">
                Planning audit request failed.
            </div>
        `;
    }
}
