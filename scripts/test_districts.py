def get_dublin_location_meta(lon: float, lat: float):
    # Fingal / Northwest
    if lat >= 53.40:
        if lon >= -6.23:
            return "Malahide / Portmarnock", "Fingal County Council", "K36"
        elif lon >= -6.30:
            return "Swords", "Fingal County Council", "K67"
        else:
            return "Fingal / North Dublin", "Fingal County Council", "K67"
    elif lat >= 53.365 and lon <= -6.32:
        return "Blanchardstown / Dublin 15", "Fingal County Council", "D15"
    elif lat >= 53.38 and lon >= -6.16:
        return "Howth / Sutton", "Fingal County Council", "D13"
    elif lat >= 53.36 and lon >= -6.22:
        return "Clontarf / Raheny", "Dublin City Council", "D03"
    elif lat >= 53.36 and -6.29 <= lon <= -6.23:
        return "Glasnevin / Drumcondra", "Dublin City Council", "D09"
    elif lat >= 53.36 and lon < -6.29:
        return "Finglas / Cabra", "Dublin City Council", "D11"
    elif 53.335 <= lat <= 53.36:
        if lon >= -6.25:
            return "Grand Canal Dock / North Wall (Docklands)", "Dublin City Council", "D01 / D02"
        elif -6.28 <= lon < -6.25:
            return "Dublin City Centre", "Dublin City Council", "D01 / D08"
        else:
            return "Kilmainham / Inchicore", "Dublin City Council", "D08"
    elif 53.28 <= lat < 53.335:
        if lon <= -6.32:
            return "Tallaght / Clondalkin", "South Dublin County Council", "D24"
        elif -6.32 < lon <= -6.24:
            return "Rathmines / Terenure / Dundrum", "Dublin City Council", "D06"
        elif lon > -6.24:
            return "Ballsbridge / Donnybrook", "Dublin City Council", "D04"
    elif lat < 53.28:
        if lon >= -6.20:
            return "Dún Laoghaire / Dalkey", "Dún Laoghaire-Rathdown County Council", "A96"
        else:
            return "Sandyford / Carrickmines", "Dún Laoghaire-Rathdown County Council", "D18"
    return "Dublin Metropolitan Area", "Dublin Local Authority", "D02"

for name, (lon, lat) in [
    ("Blanchardstown", (-6.39, 53.385)),
    ("Swords", (-6.22, 53.46)),
    ("Docklands", (-6.24, 53.345)),
    ("Tallaght", (-6.37, 53.29)),
    ("Dún Laoghaire", (-6.13, 53.295)),
    ("City Centre", (-6.26, 53.349))
]:
    dist, council, eir = get_dublin_location_meta(lon, lat)
    print(f"{name:16}: {dist:35} | {council:35} | {eir}")
