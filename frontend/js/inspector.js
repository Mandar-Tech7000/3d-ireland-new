// Dublin 3D Cadastre - Property Inspector & Three.js BIM Exploder

let bimScene, bimCamera, bimRenderer, bimControls;
let bimFloorMeshes = [];
let currentBuildingData = null;

function initThreeBIM() {
    if (typeof THREE === 'undefined') return;
    const canvas = document.getElementById('bim-canvas');
    if (!canvas) return;

    const width = canvas.clientWidth || 350;
    const height = canvas.clientHeight || 220;

    bimScene = new THREE.Scene();
    bimScene.background = new THREE.Color(0x070b13);

    bimCamera = new THREE.PerspectiveCamera(45, width / height, 0.1, 1000);
    bimCamera.position.set(25, 20, 30);

    bimRenderer = new THREE.WebGLRenderer({ canvas: canvas, antialias: true });
    bimRenderer.setSize(width, height);
    bimRenderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

    if (THREE.OrbitControls) {
        bimControls = new THREE.OrbitControls(bimCamera, bimRenderer.domElement);
        bimControls.enableDamping = true;
        bimControls.dampingFactor = 0.05;
        bimControls.maxPolarAngle = Math.PI / 2 - 0.05;
    }

    const ambientLight = new THREE.AmbientLight(0xffffff, 0.6);
    bimScene.add(ambientLight);

    const dirLight = new THREE.DirectionalLight(0x38bdf8, 1.2);
    dirLight.position.set(20, 40, 20);
    bimScene.add(dirLight);

    const warmLight = new THREE.DirectionalLight(0xf59e0b, 0.6);
    warmLight.position.set(-20, -10, -20);
    bimScene.add(warmLight);

    const grid = new THREE.GridHelper(30, 15, 0x1e293b, 0x0f172a);
    grid.position.y = -0.1;
    bimScene.add(grid);

    const explodeSlider = document.getElementById('bim-explode-slider');
    if (explodeSlider) {
        explodeSlider.addEventListener('input', (e) => {
            updateBIMExplosion(parseFloat(e.target.value) / 100);
        });
    }

    animateBIM();
}

function animateBIM() {
    requestAnimationFrame(animateBIM);
    if (bimControls) bimControls.update();
    if (bimRenderer && bimScene && bimCamera) {
        bimRenderer.render(bimScene, bimCamera);
    }
}

function updateBIMExplosion(factor) {
    if (!bimFloorMeshes || bimFloorMeshes.length === 0) return;
    bimFloorMeshes.forEach((mesh) => {
        const baseHeight = mesh.userData.baseY;
        const floorIdx = mesh.userData.floorIndex;
        mesh.position.y = baseHeight + (floorIdx * factor * 2.8);
    });
}

function render3DBIMStack(levels, basements, buildingType) {
    if (!bimScene) initThreeBIM();

    bimFloorMeshes.forEach(m => bimScene.remove(m));
    bimFloorMeshes = [];

    document.getElementById('bim-levels-tag').innerText = `${levels} Floors + ${basements} BSM`;

    const slabWidth = 14;
    const slabDepth = 10;
    const floorH = 1.4;

    const slabGeom = new THREE.BoxGeometry(slabWidth, 0.35, slabDepth);
    const glassGeom = new THREE.BoxGeometry(slabWidth * 0.96, floorH * 0.75, slabDepth * 0.96);

    const slabMat = new THREE.MeshStandardMaterial({
        color: 0x1e293b,
        metalness: 0.8,
        roughness: 0.2
    });

    const glassMat = new THREE.MeshPhysicalMaterial({
        color: 0x38bdf8,
        transparent: true,
        opacity: 0.45,
        transmission: 0.6,
        roughness: 0.1,
        metalness: 0.1
    });

    const basementMat = new THREE.MeshStandardMaterial({
        color: 0x581c87,
        metalness: 0.6,
        roughness: 0.5
    });

    let currentY = 0;

    for (let b = basements; b >= 1; b--) {
        const floorGroup = new THREE.Group();
        const slab = new THREE.Mesh(slabGeom, basementMat);
        floorGroup.add(slab);

        floorGroup.userData = {
            baseY: currentY,
            floorIndex: -b,
            floorLabel: `Basement B${b}`
        };
        floorGroup.position.y = currentY;

        bimScene.add(floorGroup);
        bimFloorMeshes.push(floorGroup);
        currentY += floorH;
    }

    for (let f = 1; f <= levels; f++) {
        const floorGroup = new THREE.Group();
        const slab = new THREE.Mesh(slabGeom, slabMat);
        floorGroup.add(slab);

        const isPenthouse = (f === levels && levels >= 6);
        const thisGlassMat = isPenthouse ? 
            new THREE.MeshPhysicalMaterial({ color: 0xf59e0b, transparent: true, opacity: 0.7, roughness: 0.1 }) : 
            glassMat;

        const glass = new THREE.Mesh(glassGeom, thisGlassMat);
        glass.position.y = floorH * 0.45;
        floorGroup.add(glass);

        floorGroup.userData = {
            baseY: currentY,
            floorIndex: f,
            floorLabel: isPenthouse ? `Penthouse Level ${f}` : `Floor Level ${f}`
        };
        floorGroup.position.y = currentY;

        bimScene.add(floorGroup);
        bimFloorMeshes.push(floorGroup);
        currentY += floorH * 1.05;
    }

    bimCamera.position.set(24, currentY * 0.6, 26);
    if (bimControls) bimControls.target.set(0, currentY * 0.4, 0);

    const slider = document.getElementById('bim-explode-slider');
    if (slider) updateBIMExplosion(parseFloat(slider.value) / 100);
}

async function renderPropertyInspector(props) {
    currentBuildingData = props;
    const infoDiv = document.getElementById('property-info');

    const bldId = props.building_id || props.osm_id || "IE-D02-BLD-001";
    const levels = parseInt(props.levels) || 4;
    const basements = parseInt(props.subsurface_levels) || 0;
    const height = parseFloat(props.height_m || 15.0).toFixed(1);
    const plinth = parseFloat(props.plinth_elevation_m || 4.2).toFixed(1);
    const eircode = props.eircode || "D02 X000";
    const folio = props.folio_id || "DN000000F";
    const bldType = props.building_type || "commercial";
    const prov = props.provenance || "TAILTE_EIREANN_OFFICIAL_SURVEY";

    const routingKey = eircode.split(' ')[0] || "D02";
    const sampleVPID = `IE-${routingKey}-7B49A8F1C2-A-${String(levels).padStart(4, '0')}-U${String(levels).padStart(2, '0')}01`;

    infoDiv.innerHTML = `
        <div class="prop-card">
            <div class="prop-title">${props.name || "Dublin Docklands Parcel"}</div>
            <div class="prop-subtitle">${eircode} • Land Registry Folio: <strong>${folio}</strong></div>

            <div class="vpid-box">
                <span class="vpid-label">ISO 19152 Irish 3D Volumetric Property Identifier (3D-VPID)</span>
                <span class="vpid-code" id="active-vpid">${sampleVPID}</span>
            </div>

            <div class="prop-grid">
                <div class="prop-stat">
                    <span class="stat-label">Vertical Strata</span>
                    <span class="stat-val">${levels} Fl + ${basements} BSM</span>
                </div>
                <div class="prop-stat">
                    <span class="stat-label">Total Height AMSL</span>
                    <span class="stat-val">${height} m OD Malin</span>
                </div>
                <div class="prop-stat">
                    <span class="stat-label">Plinth Elevation</span>
                    <span class="stat-val">${plinth} m OD Malin</span>
                </div>
                <div class="prop-stat">
                    <span class="stat-label">Tenure Status</span>
                    <span class="stat-val" style="font-size:11px;">Freehold Folio</span>
                </div>
            </div>

            <div style="margin-top:12px; display:flex; justify-content:space-between; align-items:center;">
                <span style="font-size:11px; color:var(--text-muted);">Legal Provenance:</span>
                <span class="badge" style="font-size:9px; background:rgba(5, 150, 105, 0.2); color:#34d399; border-color:#059669;">
                    ${prov}
                </span>
            </div>
        </div>
    `;

    render3DBIMStack(levels, basements, bldType);

    try {
        const resp = await fetch(`/api/v1/cadastre/buildings/${bldId}/units`);
        if (resp.ok) {
            const data = await resp.json();
            renderStrataUnitsList(data.units);
        } else {
            renderSyntheticStrataList(levels, basements, routingKey, folio);
        }
    } catch (e) {
        renderSyntheticStrataList(levels, basements, routingKey, folio);
    }
}

function renderStrataUnitsList(units) {
    const listDiv = document.getElementById('strata-list');
    listDiv.innerHTML = '';

    units.slice().reverse().forEach(u => {
        const item = document.createElement('div');
        item.className = 'strata-item';
        const isUnderground = u.tier === 'U';
        const badgeColor = isUnderground ? '#c084fc' : (u.floor_number >= 15 ? '#f59e0b' : '#38bdf8');

        item.innerHTML = `
            <div>
                <span class="strata-level" style="color:${badgeColor};">${u.floor_number < 0 ? `BSM ${Math.abs(u.floor_number)}` : `L${u.floor_number}`}</span>
                <span style="margin-left:6px; color:#fff;">${u.unit_id}</span>
                <span style="display:block; font-size:9px; color:var(--text-muted);">${u.use_type}</span>
            </div>
            <div style="text-align:right;">
                <span style="font-weight:600; font-size:10px; color:${badgeColor};">${u.floor_area_sqm} m²</span>
                <span style="display:block; font-size:9px; color:var(--text-muted);">${u.z_min_od_malin}m to ${u.z_max_od_malin}m</span>
            </div>
        `;

        item.onclick = () => {
            document.querySelectorAll('.strata-item').forEach(el => el.classList.remove('active'));
            item.classList.add('active');
            const vpidEl = document.getElementById('active-vpid');
            if (vpidEl) vpidEl.innerText = u.vpid_3d;
        };

        listDiv.appendChild(item);
    });
}

function renderSyntheticStrataList(levels, basements, routingKey, folio) {
    const listDiv = document.getElementById('strata-list');
    listDiv.innerHTML = '';
    for (let f = levels; f >= 1; f--) {
        const item = document.createElement('div');
        item.className = 'strata-item';
        item.innerHTML = `
            <div>
                <span class="strata-level" style="color:#38bdf8;">Floor ${f}</span>
                <span style="margin-left:6px; color:#fff;">U${f}01</span>
                <span style="display:block; font-size:9px; color:var(--text-muted);">Commercial Grade A Office</span>
            </div>
            <div style="text-align:right;">
                <span style="font-weight:600; font-size:10px; color:#38bdf8;">450 m²</span>
                <span style="display:block; font-size:9px; color:var(--text-muted);">${(4.2 + (f-1)*3.4).toFixed(1)}m OD</span>
            </div>
        `;
        listDiv.appendChild(item);
    }
}
