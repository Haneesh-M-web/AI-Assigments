# Automotive Diagnostic Expert System
import re
import os
import requests
from google import genai
from google.genai import types
# Comprehensive list of automotive symptoms and diagnostic responses for local fallback
DIAGNOSTIC_RULES = {
    "brake_squeaking": {
        "symptoms": ["squeak", "squealing", "brake noise", "screeching brake", "brake squeak"],
        "title": "Squeaking or Squealing Brakes",
        "diagnosis": "Worn Brake Pads or Brake Dust Accumulation",
        "explanation": "Brake pads are designed with metal wear indicators that touch the rotor and emit a squealing sound when the pad material is worn thin (usually below 3mm). Alternatively, dirt, dust, or glazed brake pads can cause minor squeaks.",
        "alternatives": ["Glazed brake rotors", "Missing anti-squeal shims", "Brake dust buildup"],
        "severity": "Medium (Service within 100-200 miles to avoid rotor damage)",
        "cost_range": "$150 - $300 (per axle for pads only)",
        "diy_difficulty": "Medium (Requires socket set, jack, and C-clamp)",
        "tools_needed": ["Hydraulic Jack", "Jack Stands", "Socket Set", "C-Clamp or Brake Caliper Press", "Brake Cleaner", "Anti-Seize Lubricant"],
        "diy_steps": [
            "Safely jack up the vehicle and secure it on jack stands.",
            "Remove the wheel to expose the brake caliper assembly.",
            "Unbolt the lower caliper slide bolt and pivot the caliper upward, or remove both bolts and suspend the caliper safely with a bungee cord (never let it hang by the rubber hose).",
            "Slide out the old brake pads and inspect the wear indicator clip.",
            "Check the brake rotor surface for deep grooves or lips. If grooved, the rotor must be resurfaced or replaced.",
            "Apply brake grease (lubricant) to the *metal backing* of the new brake pads where they contact the caliper (NEVER apply grease to the friction side or the rotor).",
            "Use the C-clamp and an old pad to press the caliper piston back into its housing.",
            "Install new pads, slide the caliper back over them, and torque the slide bolts to spec.",
            "Pump the brake pedal several times before driving to seat the pads against the rotor."
        ]
    },
    "brake_grinding": {
        "symptoms": ["grinding brake", "metal on metal", "scrape", "scraping", "grind brake"],
        "title": "Grinding Brakes (Metal-on-Metal)",
        "diagnosis": "Completely Worn Brake Pads (Backing Plate Metal Rubbing Rotor)",
        "explanation": "Your brake pad friction material is 100% depleted, and the steel backing plate of the pad is now clamping directly against the cast-iron rotor. This causes extreme heat, severely reduces stopping power, and damages the rotors instantly.",
        "alternatives": ["Caliper slide pin stuck", "Pebble or debris caught in brake dust shield"],
        "severity": "High (DO NOT DRIVE! Severe safety hazard and immediate rotor destruction)",
        "cost_range": "$300 - $600 (Pads and rotors replacement per axle)",
        "diy_difficulty": "Medium-Hard (Requires replacing both rotors and pads)",
        "tools_needed": ["Jack & Stands", "Socket Set & Torque Wrench", "Rotor Removal Tool/Mallet", "Brake Caliper Tool", "New Pads & Rotors"],
        "diy_steps": [
            "Follow standard pad removal steps.",
            "Remove the caliper bracket (two large bolts, usually tight - may need breaker bar).",
            "Remove the brake rotor. If rusted on, hit the center hat section gently with a rubber mallet or use a bolt in the rotor's extraction holes to push it off.",
            "Clean the new brake rotor with brake cleaner to remove the protective shipping oil.",
            "Clean the hub surface with a wire brush to ensure the new rotor sits perfectly flat.",
            "Mount the new rotor and reinstall the caliper bracket using thread locker on bolts.",
            "Install new pads into the bracket with new hardware clips.",
            "Compress the caliper piston and reassemble the system. Pump brakes before test driving."
        ]
    },
    "engine_overheating": {
        "symptoms": ["overheating", "hot engine", "temp gauge high", "steam from hood", "anti-freeze smell", "temperature light"],
        "title": "Engine Overheating",
        "diagnosis": "Coolant Leak, Stuck Thermostat, or Failing Water Pump",
        "explanation": "Your engine is operating beyond its safe thermal limit. Common causes include a ruptured coolant hose, a thermostat stuck closed (blocking coolant flow to the radiator), a water pump failure, or a cooling fan malfunction.",
        "alternatives": ["Blown Head Gasket", "Radiator blockage", "Low coolant level due to minor leak"],
        "severity": "High (STOP DRIVING IMMEDIATELY! Let engine cool down. Continued driving can warp engine heads, blow gaskets, or crack the block, costing thousands).",
        "cost_range": "$100 - $350 (Thermostat/Hose) | $400 - $900 (Water Pump) | $1500+ (Head Gasket)",
        "diy_difficulty": "Medium to Hard (Depends on the failure point)",
        "tools_needed": ["Coolant Funnel", "Pliers/Hose Clamp Tool", "New Coolant", "Catch Pan", "Basic Hand Tools"],
        "diy_steps": [
            "If driving, safely pull over, shut off the engine, and let it cool for at least 30-45 minutes. NEVER open the radiator cap while the engine is hot—it is under pressure and will spray boiling steam/coolant!",
            "Once fully cool, inspect the coolant overflow reservoir level and check the ground beneath the engine for wet green, pink, or orange fluid.",
            "Squeeze the upper radiator hose (when cool) to feel if it is empty/light, indicating low coolant.",
            "If coolant is very low, look for white residue (crusted dried coolant) around hose clamps, the radiator radiator seams, or the water pump pulley.",
            "If the system has coolant but is still overheating, feel the upper and lower radiator hoses while the engine warms up. If one is hot and the other is stone cold, your thermostat is likely stuck closed.",
            "Check if the radiator cooling fans turn on when the car gets warm. If not, it could be a blown fan fuse, relay, or bad fan motor."
        ]
    },
    "engine_misfire": {
        "symptoms": ["misfire", "rough idle", "shaking", "sputtering", "check engine light flashing", "sluggish acceleration", "chugging"],
        "title": "Engine Misfire (Rough Run / Flashing CEL)",
        "diagnosis": "Failed Spark Plug, Bad Ignition Coil, or Vacuum Leak",
        "explanation": "A misfire occurs when one or more cylinders fail to ignite the air-fuel mixture properly. If your Check Engine Light is *flashing*, it indicates a severe misfire that can melt and destroy your catalytic converter due to unburned fuel entering the exhaust.",
        "alternatives": ["Clogged fuel injector", "Mass Air Flow (MAF) sensor fault", "Low engine compression"],
        "severity": "High (If flashing CEL, pull over and tow. If solid CEL, drive slowly to the nearest shop).",
        "cost_range": "$80 - $250 (Spark plugs/coil replacement) | $200 - $400 (Professional diagnosis)",
        "diy_difficulty": "Easy-Medium (Spark plugs and coils are highly DIY friendly on most inline engines)",
        "tools_needed": ["OBD2 Scanner", "Spark Plug Socket (usually 5/8 or 9/16)", "Extension Bars", "Ratchet", "Spark Plug Gap Tool"],
        "diy_steps": [
            "Plug an OBD2 scanner into the port beneath your steering wheel and read the codes. Codes like P0301, P0302, etc., tell you exactly which cylinder is misfiring (P0301 = Cylinder 1).",
            "Locate the ignition coil on the misfiring cylinder. Swap that ignition coil with the cylinder next to it (e.g., move Cylinder 1 coil to Cylinder 2).",
            "Clear the codes and test drive the vehicle. If the misfire code moves to P0302, your ignition coil is bad and must be replaced.",
            "If the misfire stays on the same cylinder, remove the ignition coil and use your spark plug socket to extract the spark plug.",
            "Inspect the plug tip: If it is covered in black carbon or oil, or the gap is extremely worn, replace the spark plugs.",
            "Always gap new spark plugs to your vehicle's specific specs (typically around 0.030 to 0.044 inches) before inserting them. Torque them to spec (approx. 13-15 ft-lbs) to avoid stripping cylinder head threads."
        ]
    },
    "starting_issue": {
        "symptoms": ["starting problem", "starting issue", "start problem", "start issue", "hard to start", "won't start", "wont start", "cannot start", "can't start", "starting trouble"],
        "title": "Starting Issue / No-Crank / Hard Start",
        "diagnosis": "Battery, starter motor, ignition system, or fuel delivery issue",
        "explanation": "Starting problems often come from weak battery voltage, failing starter motors, ignition faults, or fuel system problems. If the engine turns slowly or not at all, the starting system should be inspected before further diagnosis.",
        "alternatives": ["Corroded battery terminals", "Faulty starter solenoid", "Bad ignition switch", "Clogged fuel filter"],
        "severity": "Medium (Starting problems can leave you stranded; diagnose soon)",
        "cost_range": "$120 - $250 (battery/starter/ignition service) | $50 - $120 (fuel delivery check)",
        "diy_difficulty": "Easy-Medium (Battery and terminal checks are easy; starter replacement is more advanced)",
        "tools_needed": ["Multimeter", "Battery Charger", "Socket Set", "Wrench", "Creeper"],
        "diy_steps": [
            "Check the battery voltage with a multimeter. A healthy battery should read 12.6 volts or higher when the car is off.",
            "Inspect battery terminals and cable connections for corrosion or looseness. Clean and tighten them if needed.",
            "Listen for a rapid clicking sound when turning the key. Clicking usually points to a weak battery or bad starter solenoid.",
            "If the engine turns over slowly, test the starter motor with a jump start or by measuring voltage under load.",
            "If the starter is confirmed good, inspect ignition switch/fuse/relay and fuel pump operation during crank." 
        ]
    },
    "power_loss": {
        "symptoms": ["power loss", "weak power", "low torque", "torque is not good", "not good torque", "lack of torque", "heavy throttle", "engine feels weak"],
        "title": "Torque / Power Loss",
        "diagnosis": "Engine tune issue, fuel delivery problem, turbo/supercharger issue, or drivetrain drag",
        "explanation": "When the engine feels weak and torque is low, the problem can be fuel delivery, ignition timing, boost system faults, or drivetrain resistance. These symptoms are often separate from pure acceleration delay and point toward power delivery problems.",
        "alternatives": ["Dirty fuel injectors", "Weak turbo boost", "Bad spark plugs", "Drivetrain binding"],
        "severity": "Medium (Can worsen with load and reduce safe passing ability)",
        "cost_range": "$150 - $400 (tune/fuel/ignition service) | $400+ (turbo/drivetrain repair)",
        "diy_difficulty": "Medium (Requires basic engine inspection and test gear)",
        "tools_needed": ["OBD2 Scanner", "Socket Set", "Fuel Injector Cleaner", "Boost Leak Tester"],
        "diy_steps": [
            "Inspect the ignition system and spark plugs for wear or fouling.",
            "Check for boost or vacuum leaks if the engine is turbocharged or supercharged.",
            "Verify fuel pressure and inspect fuel injectors for clogging.",
            "Inspect the drivetrain for binding, dragging brakes, or seized wheel bearings."
        ]
    },
    "low_acceleration": {
        "symptoms": ["slow acceleration", "poor acceleration", "takes too long to accelerate", "takes too long to pick up speed", "too much time to accelerate", "hard to accelerate", "acceleration is slow", "car takes too long to pick up speed", "slow to pick up speed", "slow to accelerate"],
        "title": "Low Acceleration / Power Loss",
        "diagnosis": "Fuel delivery issue, spark or ignition fault, clogged air intake, or turbo/supercharger problem",
        "explanation": "When a vehicle struggles to accelerate, the engine may not be getting the right amount of fuel, air, or spark. This can come from a clogged air filter, weak spark plugs, failing ignition coils, dirty fuel injectors, or a faulty boost system.",
        "alternatives": ["Clogged catalytic converter", "Dirty throttle body", "Bad mass air flow sensor", "Weak fuel pump"],
        "severity": "Medium (Can become high if the engine stumbles under load and emits smoke or smells strongly)",
        "cost_range": "$120 - $350 (spark plugs, air filter, fuel injector clean) | $400+ (turbo or fuel pump repairs)",
        "diy_difficulty": "Easy-Medium (Most checks can be done with basic tools and inspection)",
        "tools_needed": ["OBD2 Scanner", "Socket Set", "Air Filter", "Throttle Body Cleaner", "Fuel Injector Cleaner"],
        "diy_steps": [
            "Check the air filter and replace it if it is dirty or clogged.",
            "Inspect the spark plugs for fouling, oil, or wear, and replace them if needed.",
            "Use an OBD2 scanner to read stored engine codes. Note any P0300-series or fuel trim codes.",
            "Clean the throttle body and intake path if there is carbon buildup or a sticky throttle plate.",
            "If your vehicle has a turbocharger or supercharger, inspect the boost hoses and intercooler piping for leaks or cracks.",
            "If the vehicle has fuel injector cleaner service available, use it to remove deposits from injectors and improve fuel spray quality."
        ]
    },
    "ride_height_low": {
        "symptoms": ["ground clearance", "low ride height", "sits low", "scraping", "hitting speed bumps", "bumps bottom", "too low"],
        "title": "Low Ground Clearance / Suspension Issue",
        "diagnosis": "Suspension wear, sagging springs, or incorrect ride height",
        "explanation": "If the car feels too low, scrapes on bumps, or the ground clearance is less than expected, the suspension or spring setup may be worn or incorrect.",
        "alternatives": ["Sagging coil springs", "Worn shocks/struts", "Incorrect lowering kit setup", "Heavy load in the rear"],
        "severity": "Medium (May damage underbody parts or suspension components)",
        "cost_range": "$150 - $600 (suspension adjustment/repair)",
        "diy_difficulty": "Medium (Inspection is easy; repairs may require tools)",
        "tools_needed": ["Jack & Stands", "Socket Set", "Spring Compressor"],
        "diy_steps": [
            "Inspect the ride height at all four corners and compare to factory specs.",
            "Check for visibly sagging springs or leaking shocks.",
            "Look for any aftermarket lowering components that may be too low or damaged."
        ]
    },
    "dead_battery": {
        "symptoms": ["clicking on start", "car wont start", "dead battery", "clicking noise starting", "no crank", "dim lights", "battery light"],
        "title": "Dead Battery or Failing Starter Motor",
        "diagnosis": "Low Battery Voltage, corroded terminals, or failing Alternator/Starter",
        "explanation": "A rapid clicking sound when turning the key or pushing the start button indicates that the starter solenoid is engaging, but there is not enough electrical amperage in the battery to spin the starter motor. A solid silent turn key indicates a dead starter or completely discharged battery.",
        "alternatives": ["Bad Starter Solenoid", "Alternator failing to charge battery", "Loose battery terminal clamp"],
        "severity": "Medium (Vehicle will not start, requires a jump start or battery replacement)",
        "cost_range": "$120 - $220 (Battery replacement) | $250 - $500 (Starter or Alternator)",
        "diy_difficulty": "Easy (Battery replacement takes 10-15 minutes and basic wrenches)",
        "tools_needed": ["10mm Wrench", "Wire Brush (Terminal cleaner)", "Battery Charger or Jumper Cables", "Multimeter"],
        "diy_steps": [
            "Use a digital multimeter to measure the battery voltage across the terminals with the car off. A healthy battery should read 12.6V or higher. If it reads below 12.0V, it is heavily discharged.",
            "Inspect the battery terminals. If covered in powdery white/green corrosion, clean them using a mixture of baking soda and water and scrub with a wire brush.",
            "Ensure the terminal clamps are absolutely tight and cannot be twisted by hand. Loose connections block power delivery.",
            "Attempt to jump-start the vehicle. Connect Red to positive (+), Black to negative (-) of the booster battery, and the other Black to clean unpainted metal on the dead car's chassis.",
            "Once started, measure the voltage across the battery. If the alternator is working properly, the multimeter should read between 13.8V and 14.4V. If it stays at 12V or drops, your alternator is failing.",
            "If the battery is fully charged (12.6V+) and you hear a single loud click when attempting to start, but the engine does not rotate, your starter motor is likely dead."
        ]
    },
    "oil_leak": {
        "symptoms": ["oil leak", "oil puddle", "dripping oil", "burning oil smell", "low oil light", "black fluid on ground", "brown spot ground"],
        "title": "Engine Oil Leak",
        "diagnosis": "Leaking Valve Cover Gasket, Oil Pan Gasket, or Oil Filter",
        "explanation": "Oil leaks are common as rubber gaskets dry out and harden over time due to engine heat cycles. Puddles of dark brown or black oily fluid under the engine bay, or a harsh burning oil smell when the engine is warm, are typical indicators.",
        "alternatives": ["Oil drain plug washer missing/loose", "Oil filter double gasketed", "Rear main seal leak (more costly)"],
        "severity": "Medium-High (Check oil level frequently. If oil drops below safe line, catastrophic engine damage can occur).",
        "cost_range": "$150 - $400 (Valve cover gasket) | $30 - $80 (Oil filter or drain plug seal repair)",
        "diy_difficulty": "Easy (Drain plug/Filter check) to Medium (Valve cover gasket)",
        "tools_needed": ["Oil Drain Pan", "Oil Filter Wrench", "Socket Set", "Replacement Gasket", "Degreaser / Brake Cleaner"],
        "diy_steps": [
            "Pull the dipstick, wipe it, reinsert it fully, and pull it out to inspect the oil level. Ensure it falls between the min/max lines. Top off immediately if low.",
            "Safely support the car and slide underneath. Look at the oil filter. If it is wet with oil, ensure it is tight. Sometimes the old filter's rubber gasket gets stuck to the engine block during an oil change, creating a double-gasket that leaks severely.",
            "Check the oil drain plug. If oil is seeping from it, the copper/crush washer was likely not replaced during the last oil change. Torque it to spec.",
            "Look at the very top of the engine around the valve cover seam. If oil is pooling in spark plug wells or running down the side of the engine block, your valve cover gasket is hardened and leaking. Replacing it requires removing the ignition coils/spark plug wires and unbolting the valve cover.",
            "Clean the leaked area with engine degreaser so you can monitor and confirm the exact source of the active leak."
        ]
    },
    "suspension_pulling": {
        "symptoms": ["pulling", "car drifts", "steering shakes", "steering pull", "clunking bumps", "wheel vibration", "uneven tire wear"],
        "title": "Suspension Pulling / Steering Vibration",
        "diagnosis": "Wheel Misalignment, Worn Control Arm Bushings, or Bad Tie Rod Ends",
        "explanation": "If your car drifts to one side when you let go of the steering wheel, or if you feel vibrations and hear clunking noises over bumps, the steering linkage or suspension bushings are worn out or out of alignment.",
        "alternatives": ["Uneven tire pressure", "Slipped tire belt", "Stuck brake caliper (dragging)"],
        "severity": "Medium (Accelerates tire wear, causes unstable handling at highway speeds)",
        "cost_range": "$100 - $150 (Alignment) | $200 - $500 (Control arms / Tie rods replacement)",
        "diy_difficulty": "Hard (Suspension requires specialized press tools and professional alignment afterwards)",
        "tools_needed": ["Jack & Jack Stands", "Pry Bar", "Wrenches & Sockets", "Ball Joint Separator"],
        "diy_steps": [
            "First, check and adjust the tire pressure on all four tires to ensure they are equal. Low pressure on one side is the most common cause of drifting/pulling.",
            "Raise the front end of the vehicle and secure it on jack stands.",
            "Grasp the front tire at the 9 and 3 o'clock positions and wiggle it back and forth. If you feel play or click-clacking, your inner or outer tie rods are worn and must be replaced.",
            "Grasp the tire at the 12 and 6 o'clock positions and wiggle. If there is play, your ball joint or wheel bearing is failing.",
            "Use a pry bar to gently pry against the rubber bushings on the lower control arms. If the rubber is torn, cracked, or the arm moves excessively, the control arm or bushings need replacement.",
            "Note: Anytime you replace steering or suspension components, you MUST take the vehicle to an automotive shop for a professional computer alignment to set toe, camber, and caster angles."
        ]
    }
}

INTENT_REFERENCE = {
    "ride_height_low": [
        "sits low", "scraping", "ground clearance", "bumps bottom", "too low", "hitting speed bumps", "rides rough", "low clearance"
    ],
    "starting_issue": [
        "won't start", "wont start", "takes long to start", "takes forever to start", "hard to start", "cranks but wont fire", "clicking when starting", "won't fire up", "doesnt start", "doesn't start", "starting problem", "starting issue"
    ],
    "power_loss": [
        "sluggish", "no pickup", "weak acceleration", "low torque", "feels slow", "no power", "loss of power", "torque is not good", "loosing power", "losing power"
    ],
    "low_acceleration": [
        "slow acceleration", "poor acceleration", "takes too long to accelerate", "slow to pick up speed", "acceleration is slow", "hard to accelerate", "takes forever to accelerate"
    ],
    "oil_leak": [
        "dripping under my car", "fluid under", "oil puddle", "oil leaking", "leaking oil", "smells burnt", "smells funny"
    ],
    "brake_squeaking": [
        "squeak when braking", "brake noise", "squealing brakes", "brakes squeal"
    ],
    "brake_grinding": [
        "grinding brakes", "metal on metal", "brake grind", "scraping when braking"
    ],
    "suspension_pulling": [
        "pulls to one side", "steering shakes", "wheel vibration", "drifts", "clunking bumps", "rides rough"
    ]
}

FALLBACK_QUESTIONS = {
    "starting_issue": "Does this happen while starting, or only after the engine is already running?",
    "power_loss": "Does the car feel weak when you press the gas or when carrying a load?",
    "low_acceleration": "Does it feel sluggish when accelerating or only when climbing hills?",
    "ride_height_low": "Does it scrape over bumps or feel unusually low when driving?",
    "oil_leak": "Do you see fluid under the vehicle or smell burning fluid?",
    "brake_squeaking": "Is the noise only present when braking or during normal driving too?",
    "brake_grinding": "Is the grinding noise happening under braking, and is it metal-on-metal?",
    "suspension_pulling": "Does the car pull or vibrate at speed or over bumps?"
}

def parse_vehicle_from_query(query):
    """
    Extracts brand and model from user's input query.
    Looks for keywords that match our vehicle database.
    """
    from vehicles import VEHICLE_DATABASE
    query_lower = query.lower()
    
    detected_brand = None
    detected_model = None
    detected_year = None
    
    # 1. Search for Brand
    for brand in VEHICLE_DATABASE:
        if brand in query_lower:
            detected_brand = brand
            # 2. Search for Model of that brand
            for model in VEHICLE_DATABASE[brand]:
                if model in query_lower:
                    detected_model = model
                    break
            break
            
    # If no brand detected, try finding model directly
    if not detected_brand:
        for brand in VEHICLE_DATABASE:
            for model in VEHICLE_DATABASE[brand]:
                if model in query_lower:
                    detected_brand = brand
                    detected_model = model
                    break
            if detected_brand:
                break
                
    # 3. Search for 4-digit year
    year_match = re.search(r'\b(20\d{2}|19\d{2})\b', query)
    if year_match:
        detected_year = year_match.group(1)
        
    return {
        "brand": detected_brand.capitalize() if detected_brand else None,
        "model": detected_model.capitalize() if detected_model else None,
        "year": detected_year
    }

COMMON_REPLACEMENTS = {
    "probelm": "problem",
    "wont": "won't",
    "doesnt": "doesn't",
    "doesnt": "doesn't",
    "cant": "can't",
    "loosing": "losing",
    "whip": "car",
    "rideheight": "ride height"
}

CONFIDENCE_THRESHOLD = 14

def normalize_query_text(text):
    """Normalize user input for robust matching."""
    if not text:
        return ""
    normalized = text.lower()
    for wrong, right in COMMON_REPLACEMENTS.items():
        normalized = normalized.replace(wrong, right)
    normalized = re.sub(r"[^a-z0-9\s]", " ", normalized)
    normalized = re.sub(r"\s+", " ", normalized).strip()
    return normalized

def diagnose_symptom(query):
    """
    Parses the query for matching symptom intents and returns the local diagnostic details.
    """
    query_norm = normalize_query_text(query)
    query_tokens = set(query_norm.split())
    best_match = None
    best_intent = None
    best_score = 0

    for intent, phrases in INTENT_REFERENCE.items():
        score = 0
        intent_tokens = set()

        for phrase in phrases:
            phrase_norm = normalize_query_text(phrase)
            if phrase_norm in query_norm:
                score += 18 + len(phrase_norm.split())
            else:
                phrase_tokens = set(phrase_norm.split())
                intent_tokens |= phrase_tokens
                overlap = phrase_tokens & query_tokens
                if overlap == phrase_tokens and overlap:
                    score += 14 + len(overlap)
                else:
                    score += len(overlap) * 2

        if intent == "starting_issue" and any(term in query_tokens for term in ["starting", "start", "crank", "fire up", "won't", "can't"]):
            score += 6
        if intent in {"power_loss", "low_acceleration"} and "torque" in query_tokens and any(term in query_tokens for term in ["not", "poor", "bad", "weak", "slow"]):
            score += 6
        if intent == "ride_height_low" and any(term in query_tokens for term in ["lamborghini", "lambo"]):
            score += 4
        if intent == "oil_leak" and any(term in query_tokens for term in ["smell", "smells", "burning", "drip", "leak"]):
            score += 5

        if score > best_score:
            best_score = score
            best_intent = intent

    diagnosis = None
    if best_intent and best_score >= CONFIDENCE_THRESHOLD:
        diagnosis = DIAGNOSTIC_RULES.get(best_intent)
        if best_intent == "starting_issue" and not diagnosis:
            diagnosis = DIAGNOSTIC_RULES.get("dead_battery")
    return {
        "rule": diagnosis,
        "score": best_score,
        "intent": best_intent
    }
def generate_groq_response(user_query, vehicle_info):
    """
    Queries Groq via OpenAI-compatible API endpoint using GROQ_API_KEY.
    """
    api_key = os.environ.get("GROQ_API_KEY", "").strip()
    if not api_key:
        return None

    endpoint = "https://api.groq.com/openai/v1/responses"
    specs_context = ""
    if vehicle_info["brand"] and vehicle_info["model"]:
        specs_context = f"\nThe user's vehicle is a: {vehicle_info['year'] if vehicle_info['year'] else ''} {vehicle_info['brand']} {vehicle_info['model']}"

    prompt = user_query + specs_context
    payload = {
        "model": "openai/gpt-oss-20b",
        "input": prompt,
        "temperature": 0.7,
        "max_output_tokens": 800
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    try:
        resp = requests.post(endpoint, json=payload, headers=headers, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        if "output_text" in data:
            return data["output_text"]
        if "output" in data and isinstance(data["output"], list):
            outputs = []
            for entry in data["output"]:
                if isinstance(entry, dict) and "content" in entry:
                    for chunk in entry["content"]:
                        if chunk.get("type") == "output_text":
                            outputs.append(chunk.get("text", ""))
            if outputs:
                return "".join(outputs)
        return None
    except Exception as e:
        print(f"ERROR calling Groq API: {e}")
        return None

def generate_gemini_response(user_query, vehicle_info):
    """
    Directly queries the latest Google GenAI SDK using gemini-2.5-flash.
    """
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None
    # Construct context specs if brand/model was parsed
    specs_context = ""
    if vehicle_info["brand"] and vehicle_info["model"]:
        specs_context = f"\nThe user's vehicle is a: {vehicle_info['year'] if vehicle_info['year'] else ''} {vehicle_info['brand']} {vehicle_info['model']}"
    # System instruction ensuring output fits our HTML markdown parser perfectly
    system_instruction = """You are Mac, a professional virtual ASE Master Certified Automotive Technician.
Your job is to provide exceptionally accurate, helpful vehicle advice, symptom diagnostics, service instructions, and tools details.
Speak like a friendly, encouraging, expert shop mechanic.
CRITICAL FORMATTING INSTRUCTIONS FOR CHAT DISPLAY RENDERING:
- Respond in a compact, human-friendly format with no markdown headers.
- Use this exact structure only:
  🔍 Diagnosis: [one clear sentence]
  ⚠️ Likely Cause:
  - [brief bullet]
  - [brief bullet]
  🔧 Quick Fix:
  - [actionable step]
  - [actionable step]
  💰 Est. Cost: [single range]
  🚨 Severity: [Low / Medium / High]
- Keep the full reply under 120 words.
- Do not use long paragraphs, disclaimers, or wall-of-text markdown.
- Use simple plain English.
- NEVER output HTML tags like <h1> or <div>.
- NEVER break character. You are Mac, the ASE Master Shop assistant. Keep it highly relevant to automobiles!
"""
    try:
        # Initialize GenAI Client using official google-genai SDK
        client = genai.Client(api_key=api_key)
        
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=user_query + specs_context,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.7,
            )
        )
        return response.text
    except Exception as e:
        print(f"ERROR calling Google GenAI SDK: {e}")
        return None
def generate_chatbot_response(user_query):
    """
    Primary orchestrator: Tries to query Gemini 2.5, falling back gracefully to the expert rules engine if offline.
    """
    vehicle_info = parse_vehicle_from_query(user_query)
    
    # 1. Prefer Groq when configured, else fall back to Gemini
    groq_reply = generate_groq_response(user_query, vehicle_info)
    if groq_reply:
        return {
            "vehicle": vehicle_info,
            "diagnosis": None,
            "reply_text": groq_reply
        }

    gemini_reply = generate_gemini_response(user_query, vehicle_info)
    if gemini_reply:
        return {
            "vehicle": vehicle_info,
            "diagnosis": None,
            "reply_text": gemini_reply
        }
        
    # 2. Local fallback diagnostics if model API is not configured or not available
    diagnosis_info = diagnose_symptom(user_query)
    diagnosis = diagnosis_info["rule"]
    fallback_intent = diagnosis_info["intent"]
    response = {
        "vehicle": vehicle_info,
        "diagnosis": diagnosis,
        "reply_text": ""
    }

    lower_query = normalize_query_text(user_query)
    greeting_terms = ["hi", "hello", "hey", "good morning", "good afternoon", "good evening"]
    if len(lower_query.split()) <= 2 and any(term in lower_query for term in greeting_terms):
        response["reply_text"] = "Hi there! Tell me what symptom you are seeing or when it happens."
        return response

    if diagnosis:
        severity = "Low"
        if "High" in diagnosis["severity"]:
            severity = "High"
        elif "Medium" in diagnosis["severity"]:
            severity = "Medium"

        causes = [diagnosis["diagnosis"]] + diagnosis["alternatives"][:1]
        fixes = diagnosis["diy_steps"][:2]
        response["reply_text"] = (
            f"🔍 Diagnosis: {diagnosis['title']}.\n"
            f"⚠️ Likely Cause:\n- {causes[0]}\n- {causes[1]}\n"
            f"🔧 Quick Fix:\n- {fixes[0]}\n- {fixes[1]}\n"
            f"💰 Est. Cost: {diagnosis['cost_range']}\n"
            f"🚨 Severity: {severity}"
        )
    else:
        question = FALLBACK_QUESTIONS.get(fallback_intent, "Can you describe when this happens — while driving, starting, or idling?")
        response["reply_text"] = question

    return response
