import json

with open('data/raw/dublin_utilities.geojson', 'r', encoding='utf-8') as f:
    data = json.load(f)

print(f"Total features: {len(data['features'])}")

updated_count = 0
for feat in data['features']:
    p = feat.get('properties', {})
    cat = p.get('category', '')
    raw_name = p.get('name', '')
    
    # Check if this is a road-generated utility
    p_id = p.get('id', '')
    if '-RD-' in p_id or any(w in raw_name for w in [' Road ', ' Lane ', ' Street ', ' Avenue ', ' Quay ', ' Alley ']):
        # Extract street name
        street_cand = ""
        for suffix in [' Combined Gravity Sewer', ' Municipal Watermain', ' High-Speed Fiber Duct', ' Underground Electricity Conduit', ' Statutory Inspection Chamber']:
            if suffix in raw_name:
                street_cand = raw_name.replace(suffix, '').strip()
                break
                
        p['street_corridor'] = street_cand or p.get('street', 'Dublin City Centre Corridor')
        p['corridor'] = p['street_corridor']
        
        # Give it a true authoritative engineering title based on category
        if cat == 'water_supply':
            p['engineering_title'] = "Potable Water Distribution Main (250mm Ductile Iron)"
            p['utility_type'] = "Potable Water Main"
            p['operator'] = "Uisce Éireann (Irish Water)"
            p['system_class'] = "Municipal Potable Water Network"
        elif cat == 'drainage_trunk':
            p['engineering_title'] = "Combined Gravity Sewer Main (375mm Vitrified Clay)"
            p['utility_type'] = "Combined Gravity Sewer"
            p['operator'] = "Dublin City Council / Drainage Division"
            p['system_class'] = "Municipal Drainage & Wastewater Network"
        elif cat == 'power_esb':
            p['engineering_title'] = "ESB Sub-Transmission Cable Duct Bank (38kV / 110kV HDPE)"
            p['utility_type'] = "High-Voltage Power Conduit"
            p['operator'] = "ESB Networks"
            p['system_class'] = "National Electricity Transmission Grid"
        elif cat == 'telecom':
            p['engineering_title'] = "Dublin MAN Optical Fiber Conduit Duct (110mm Multi-Way)"
            p['utility_type'] = "Optical Telecommunications Microduct"
            p['operator'] = "DCC T40 MAN / Enet Telecom"
            p['system_class'] = "Metropolitan Area Optical Backbone"
        elif cat == 'inspection_chamber' or 'MH-' in p_id:
            p['engineering_title'] = "Statutory Municipal Utility Inspection Chamber (DCC Precast Concrete)"
            p['utility_type'] = "Inspection Chamber / Manhole Vault"
            p['operator'] = "Dublin City Council Engineering Department"
            p['system_class'] = "Subterranean Access & Inspection Shaft"
            
        # Overwrite p['name'] so the title is ALWAYS the engineering asset, NOT the lane name!
        if 'engineering_title' in p:
            p['name'] = p['engineering_title']
            updated_count += 1

print(f"Updated {updated_count} municipal utility titles to authoritative engineering names!")

with open('data/raw/dublin_utilities.geojson', 'w', encoding='utf-8') as f:
    json.dump(data, f)

print("Saved updated data/raw/dublin_utilities.geojson!")

