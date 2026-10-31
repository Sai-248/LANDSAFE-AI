import os
import random
import requests
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# Famous Hills / Mountains Mapping List
FAMOUS_HILLS_MAP = {
    # Andhra Pradesh
    "nellore": ["Penumaka Hill", "Udayagiri Fort Hills", "Veligonda Range"],
    "vijayawada": ["Indrakeeladri Hill", "Mogalarajapuram Hills", "Gunadala Hill"],
    "visakhapatnam": ["Kailasagiri", "Dolphin's Nose", "Simhachalam Hills", "Araku Valley Hills"],
    "vizag": ["Kailasagiri", "Dolphin's Nose", "Simhachalam Hills"],
    "tirupati": ["Tirumala Seven Hills", "Seshachalam Hills", "Chandragiri Hill", "Venkatadri"],
    "kurnool": ["Erramala Hills", "Orvakal Rock Formations", "Ahobilam Hills"],
    "kadapa": ["Palakonda Hills", "Gandikota Canyons", "Lankamala Hills"],
    "rajahmundry": ["Papi Hills (Papikondalu)", "Bison Hill"],
    "rajamahendravaram": ["Papi Hills (Papikondalu)", "Bison Hill"],
    "chittoor": ["Horsley Hills", "Nagari Rocks"],
    "anantapur": ["Penukonda Hill", "Gooty Fort Hill"],
    "srikakulam": ["Mahendragiri Hills", "Salihundam Hills"],

    # Telangana
    "hyderabad": ["Banjara Hills", "Jubilee Hills", "Golconda Hilltop", "Maula Ali Hill", "Naubath Pahad"],
    "warangal": ["Ekashila Hill (Fort Rock)", "Padmakshi Hill"],
    "bhadrachalam": ["Bhadrachalam Ridge / Papi Range"],
    "khammam": ["Khammam Fort Rock", "Jammi Banda"],
    "karimnagar": ["Elgandal Fort Hill", "Rakisa Hill"],
    "mahabubnagar": ["Manyamkonda Hill", "Koilkonda"],
    "nizamabad": ["Mallaram Forest Ridge", "Nizamabad Fort Ridge"],

    # Tamil Nadu
    "chennai": ["St. Thomas Mount", "Pallavaram Ridges", "Little Mount"],
    "coimbatore": ["Marudhamalai Hill", "Velliangiri Hills", "Anaimalai Range"],
    "madurai": ["Pasumalai", "Annamalai Hill", "Yanaimalai (Elephant Hill)", "Nagamalai"],
    "ooty": ["Doddabetta Peak", "Nilgiri Mountain Range", "Avalanche Hill", "Elk Hill"],
    "kodaikanal": ["Pillar Rocks", "Vattakanal Ridge", "Palani Hills", "Dolphin's Nose Hill"],
    "vellore": ["Javadi Hills", "Yelagiri Hills"],
    "tiruvannamalai": ["Annamalaiyar Hill (Arunachala)"],
    "salem": ["Yercaud Shevaroy Hills", "Kanjamalai"],
    "kanyakumari": ["Velliangiri Hills End", "Marunthuvazh Malai"],

    # Kerala
    "wayanad": ["Chembra Peak", "Banasura Hill", "Vellarimala", "Neelimala"],
    "munnar": ["Anamudi Peak", "Mattupetty Ridge", "Kannan Devan Hills", "Lockhart Gap"],
    "idukki": ["Idukki Arch Dam Ridges", "Painavu Hill", "Ramakkalmedu"],
    "thiruvananthapuram": ["Agasthyarkoodam Peak", "Ponmudi Hills"],
    "palakkad": ["Nelliampathy Hills", "Silent Valley Ridges"],
    "kozhikode": ["Tusharagiri Ridge", "Kakkadampoyil Hills"],

    # Karnataka
    "bengaluru": ["Nandi Hills", "Skandagiri", "Savandurga Monolith", "Turahalli Ridge"],
    "bangalore": ["Nandi Hills", "Skandagiri", "Savandurga Monolith"],
    "chikmagalur": ["Mullayanagiri Peak", "Baba Budangiri", "Kudremukh Peak"],
    "coorg": ["Thadiyandamol Peak", "Brahmagiri Hills", "Pushpagiri"],
    "kodagu": ["Thadiyandamol Peak", "Brahmagiri Hills"],
    "mysuru": ["Chamundi Hill"],
    "mysore": ["Chamundi Hill"],
    "mangalore": ["Jamalabad Fort Hill", "Mudibidri Ridges"],

    # North India & Hill Stations
    "shimla": ["Jakhoo Hill", "Prospect Hill", "Summer Hill", "Elysiun Hill"],
    "manali": ["Solang Ridge", "Rohtang Pass Ridge", "Hampta Pass Ridge"],
    "kedarnath": ["Kedar Dome", "Bhairavnath Ridge", "Garhwal Himalayas"],
    "badrinath": ["Neelkanth Peak", "Nar & Narayan Mountains"],
    "darjeeling": ["Tiger Hill", "Observatory Hill", "Sinchal Ridge"],
    "gangtok": ["Tashi Viewpoint Ridge", "Ganesh Tok Hill"],
    "nainital": ["Naina Peak (China Peak)", "Snow View Ridge", "Tiffin Top"],
    "mussoorie": ["Gun Hill", "Lal Tibba", "Camel's Back Ridge"],
    "srinagar": ["Shankaracharya Hill", "Hari Parbat Hill", "Zabarwan Range"],
    "leh": ["Namgyal Tsemo Hill", "Khardung La Ridge", "Zanskar Range"],
    "dehradun": ["Malsi Ridge", "Mussoorie Foothills"],
    "shillong": ["Shillong Peak", "Laitlum Canyons"],

    # Maharashtra & West India
    "mumbai": ["Malabar Hill", "Pali Hill", "Gilbert Hill", "Kanheri Caves Hill"],
    "pune": ["Vetal Hill", "Parvati Hill", "Sinhagad Fort Ridge", "Lonavala Rajmachi"],
    "mahabaleshwar": ["Wilson Point", "Arthur's Seat Ridge", "Kate's Point"],
    "nashik": ["Anjaneri Hill", "Saptashrungi Hill", "Ramshej Fort Hill"],
    "lonavala": ["Tiger's Leap Point", "Duke's Nose (Nagphani)", "Lohagad Ridge"]
}

# Famous Rivers Mapping List
FAMOUS_RIVERS_MAP = {
    # Andhra Pradesh
    "nellore": ["Penna River (Pennar)", "Buckingham Canal", "Swarnamukhi River"],
    "vijayawada": ["Krishna River", "Eluru Canal", "Ryves Canal", "Bandar Canal"],
    "guntur": ["Krishna River", "Guntur Channel"],
    "rajahmundry": ["Godavari River", "Gautami Godavari"],
    "rajamahendravaram": ["Godavari River", "Gautami Godavari"],
    "visakhapatnam": ["Gosthani River", "Mehadri River", "Narava Gedda"],
    "vizag": ["Gosthani River", "Mehadri River"],
    "tirupati": ["Swarnamukhi River", "Kalyani Reservoir Feeder"],
    "kurnool": ["Tungabhadra River", "Handri River", "Krishna River"],
    "kadapa": ["Penna River", "Buggavanka Stream", "Papagni River"],
    "srikakulam": ["Vamsadhara River", "Nagavali River"],
    "vizianagaram": ["Champavathi River", "Gosthani River"],
    "ongole": ["Gundlakamma River"],

    # Telangana
    "hyderabad": ["Musi River", "Esa River", "Hussain Sagar Outlet Canal"],
    "warangal": ["Bhadrakali Lake Outlet", "Akeru River"],
    "bhadrachalam": ["Godavari River"],
    "khammam": ["Muneru River"],
    "karimnagar": ["Godavari River", "Manair River"],
    "nizamabad": ["Godavari River", "Manjira River"],
    "mahabubnagar": ["Krishna River", "Bhima River"],

    # Tamil Nadu
    "chennai": ["Adyar River", "Cooum River", "Kosasthalaiyar River", "Buckingham Canal"],
    "coimbatore": ["Noyyal River", "Bhavani River"],
    "madurai": ["Vaigai River"],
    "tiruchirappalli": ["Kaveri River (Cauvery)", "Kollidam River (Coleroon)"],
    "trichy": ["Kaveri River", "Kollidam River"],
    "thanjavur": ["Kaveri River Delta Network", "Vennar River"],
    "tirunelveli": ["Thamirabarani River"],
    "erode": ["Kaveri River", "Bhavani River"],
    "kanyakumari": ["Pazhayar River"],

    # Kerala
    "wayanad": ["Kabini River", "Chaliyar River", "Panamaram River"],
    "munnar": ["Muthirapuzha River", "Chandanavarai River", "Nallathanni River"],
    "idukki": ["Periyar River", "Cheruthoni River"],
    "kochi": ["Periyar River", "Muvattupuzha River"],
    "cochin": ["Periyar River"],
    "thiruvananthapuram": ["Karamana River", "Neyyar River"],
    "alappuzha": ["Pamba River", "Achenkovil River", "Vembanad Backwaters"],
    "kottayam": ["Meenachil River"],

    # Karnataka
    "bengaluru": ["Vrishabhavathi River", "Arkavathi River", "Pinakini River"],
    "bangalore": ["Vrishabhavathi River", "Arkavathi River"],
    "mysuru": ["Kaveri River", "Kabini River"],
    "mysore": ["Kaveri River", "Kabini River"],
    "mangalore": ["Netravathi River", "Gurupura River"],
    "shimoga": ["Tunga River", "Bhadra River", "Sharavathi River"],
    "shivamogga": ["Tunga River", "Bhadra River"],
    "hampi": ["Tungabhadra River"],

    # North India
    "varanasi": ["Ganga River", "Varuna River", "Assi River"],
    "allahabad": ["Triveni Sangam (Ganga, Yamuna, Saraswati)"],
    "prayagraj": ["Triveni Sangam (Ganga, Yamuna)"],
    "haridwar": ["Ganga River"],
    "rishikesh": ["Ganga River", "Chandrabhaga River"],
    "kedarnath": ["Mandakini River", "Saraswati Stream"],
    "badrinath": ["Alaknanda River"],
    "delhi": ["Yamuna River"],
    "agra": ["Yamuna River"],
    "patna": ["Ganga River", "Punpun River", "Gandak River"],
    "guwahati": ["Brahmaputra River"],
    "srinagar": ["Jhelum River"],

    # Maharashtra & West India
    "mumbai": ["Mithi River", "Dahisar River", "Poisar River", "Oshiwara River"],
    "pune": ["Mula River", "Mutha River", "Pavana River", "Indrayani River"],
    "nashik": ["Godavari River", "Nandini River"],
    "surat": ["Tapi River (Tapti)"],
    "ahmedabad": ["Sabarmati River"],
    "vadodara": ["Vishwamitri River"],
    "goa": ["Mandovi River", "Zuari River"]
}

def get_nearby_hills(lat, lng, place_name, slope_deg):
    place_clean = place_name.lower().strip()

    # 1. Direct Static Mapping Check
    hills_found = []
    for key, hills in FAMOUS_HILLS_MAP.items():
        if key in place_clean:
            hills_found = hills
            break

    # 2. OSM Live Search Fallback
    if not hills_found:
        try:
            overpass_url = "https://overpass-api.de/api/interpreter"
            query = f"""
            [out:json][timeout:5];
            (
              node["natural"="peak"](around:20000,{lat},{lng});
              way["natural"="ridge"](around:20000,{lat},{lng});
              way["natural"="cliff"](around:20000,{lat},{lng});
            );
            out tags;
            """
            resp = requests.post(overpass_url, data={'data': query}, timeout=4)
            data = resp.json()
            hills_set = set()
            for elem in data.get('elements', []):
                tags = elem.get('tags', {})
                name = tags.get('name') or tags.get('name:en')
                if name and name.strip():
                    hills_set.add(name.strip())
            hills_found = list(hills_set)[:3]
        except Exception as e:
            print("Hills API Error:", str(e))

    if not hills_found:
        hills_found = [f"{place_name.capitalize()} Elevation Ridges / Regional Slope"]

    # Slope Failure & Collapse Risk Logic
    if slope_deg > 35:
        hill_status = "CRITICAL: High Risk of Slope Disruption & Rockfalls!"
        is_safe = False
    elif slope_deg > 20:
        hill_status = "MODERATE: Potential Soil Creep & Loose Mudslides"
        is_safe = False
    else:
        hill_status = "SAFE: Stable Hill Structure & Low Disruption Risk"
        is_safe = True

    return {
        "hills_list": hills_found,
        "hill_status": hill_status,
        "is_safe": is_safe
    }

def get_nearby_rivers(lat, lng, place_name):
    place_clean = place_name.lower().strip()
    for key, rivers in FAMOUS_RIVERS_MAP.items():
        if key in place_clean:
            return rivers
    return ["Regional Coastal Waterway / Drainage Network"]

def get_water_flow_data(rain_mm, elevation_m):
    water_level_increase = round((rain_mm / 100.0) * 1.25, 2)
    flow_speed = round((rain_mm / 10.0) + (elevation_m / 200.0), 1)

    if rain_mm > 120 or water_level_increase > 2.0:
        alert_status = "CRITICAL: Flash Flood & High Water Surge Alert!"
    elif rain_mm > 50:
        alert_status = "MODERATE: Water Flow Increasing Rapidly"
    else:
        alert_status = "NORMAL: Safe Flow Rate"

    return {
        "water_level_increase_m": water_level_increase,
        "flow_speed_ms": flow_speed,
        "water_status": alert_status
    }

def trigger_emergency_sms(place_name, risk_level, rain_mm):
    sms_text = f"🚨 EMERGENCY ALERT [LANDSAFE-AI]: Hazard Warning in {place_name}! Rain: {rain_mm}mm, Risk Level: {risk_level}. Stay away from steep slopes & river banks!"
    print(f"\n==========================================")
    print(f"📱 BROADCASTING EMERGENCY SMS TO {place_name.upper()}:")
    print(f"MESSAGE: {sms_text}")
    print(f"==========================================\n")
    return {"sms_sent": True, "message": sms_text}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict_auto', methods=['POST'])
def predict_auto():
    try:
        data = request.get_json() or {}
        place_name = data.get('place_name', 'Target Region')
        lat = data.get('lat', 0.0)
        lng = data.get('lng', 0.0)
        mode = data.get('mode', 'manual')

        if mode == 'auto':
            is_hotspot = any(h in place_name.lower() for h in ['wayanad', 'kedarnath', 'ooty', 'shimla', 'munnar', 'manali', 'araku', 'tirumala', 'chittoor', 'chikmagalur', 'coorg', 'darjeeling'])
            rain_3day = random.randint(130, 280) if is_hotspot else random.randint(15, 85)
            slope = random.randint(30, 55) if is_hotspot else random.randint(8, 25)
            elevation = random.randint(600, 2400) if is_hotspot else random.randint(80, 500)
            past_incidents = random.randint(2, 6) if is_hotspot else random.randint(0, 1)
        else:
            rain_3day = int(data.get('rain_3day', 140))
            slope = int(data.get('slope', 32))
            elevation = int(data.get('elevation', 850))
            past_incidents = int(data.get('past_incidents', 2))

        risk_score = min(100, int((rain_3day / 300.0) * 45 + (slope / 55.0) * 35 + past_incidents * 4))

        if risk_score >= 55:
            risk_level = "High / Critical"
        elif risk_score >= 30:
            risk_level = "Moderate"
        else:
            risk_level = "Low"

        nearby_rivers = get_nearby_rivers(lat, lng, place_name)
        water_data = get_water_flow_data(rain_3day, elevation)
        hills_data = get_nearby_hills(lat, lng, place_name, slope)

        # Trigger SMS for Moderate, High Risk, or high rain/water surge
        sms_response = None
        if risk_score >= 30 or "High" in risk_level or "Moderate" in risk_level or rain_3day >= 100 or "CRITICAL" in water_data["water_status"]:
            sms_response = trigger_emergency_sms(place_name, risk_level, rain_3day)

        return jsonify({
            "status": "success",
            "place_name": place_name,
            "rain_3day": rain_3day,
            "slope": slope,
            "elevation": elevation,
            "past_incidents": past_incidents,
            "risk_score": risk_score,
            "risk_level": risk_level,
            "nearby_rivers": nearby_rivers,
            "water_data": water_data,
            "hills_data": hills_data,
            "sms_response": sms_response
        })
    except Exception as e:
        print("Backend Error:", str(e))
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)