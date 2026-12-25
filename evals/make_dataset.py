import json
import os

os.makedirs("evals", exist_ok=True)

cases = [
    # --- ENGLISH ---
    {"id": 1, "lang": "en", "text": "Room 304 Block A washroom tap leaking badly since morning pls send plumber", "expected": {"room_number": "304", "block": "A", "category": "Plumbing", "urgency": "High"}},
    {"id": 2, "lang": "en", "text": "wifi not working in B-210 from yesterday night cant attend online class", "expected": {"room_number": "210", "block": "B", "category": "Wi-Fi", "urgency": "Medium"}},
    {"id": 3, "lang": "en", "text": "ceiling fan making loud noise in room 105", "expected": {"room_number": "105", "block": None, "category": "Electrical", "urgency": "Medium"}},
    {"id": 4, "lang": "en", "text": "corridor near 2nd floor stairs very dirty garbage overflowing", "expected": {"room_number": None, "block": None, "category": "Housekeeping", "urgency": "Low"}},
    {"id": 5, "lang": "en", "text": "switch board sparking in room 412 block c urgent!!", "expected": {"room_number": "412", "block": "C", "category": "Electrical", "urgency": "High"}},
    {"id": 6, "lang": "en", "text": "no water in washroom pls fix fast", "expected": {"room_number": None, "block": None, "category": "Plumbing", "urgency": "High"}},
    {"id": 7, "lang": "en", "text": "tubelight fused in a-102", "expected": {"room_number": "102", "block": "A", "category": "Electrical", "urgency": "Low"}},
    {"id": 8, "lang": "en", "text": "ac water dripping on bed room 501 block b", "expected": {"room_number": "501", "block": "B", "category": "Plumbing", "urgency": "Medium"}},
    {"id": 9, "lang": "en", "text": "router red light blinking 3rd floor b block", "expected": {"room_number": None, "block": "B", "category": "Wi-Fi", "urgency": "Medium"}},
    {"id": 10, "lang": "en", "text": "pls clean room 208 today afternoon", "expected": {"room_number": "208", "block": None, "category": "Housekeeping", "urgency": "Low"}},
    {"id": 11, "lang": "en", "text": "flush tank broken in 114 c block", "expected": {"room_number": "114", "block": "C", "category": "Plumbing", "urgency": "Medium"}},
    {"id": 12, "lang": "en", "text": "power socket burnt smell coming room 309", "expected": {"room_number": "309", "block": None, "category": "Electrical", "urgency": "High"}},
    {"id": 13, "lang": "en", "text": "internet speed 0.2 mbps in room 220 block a", "expected": {"room_number": "220", "block": "A", "category": "Wi-Fi", "urgency": "Low"}},
    {"id": 14, "lang": "en", "text": "washbasin pipe burst water everywhere 101", "expected": {"room_number": "101", "block": None, "category": "Plumbing", "urgency": "High"}},
    {"id": 15, "lang": "en", "text": "dustbin not cleared for 3 days block b 4th floor", "expected": {"room_number": None, "block": "B", "category": "Housekeeping", "urgency": "Low"}},
    {"id": 16, "lang": "en", "text": "geyser not heating water room 315 a block", "expected": {"room_number": "315", "block": "A", "category": "Electrical", "urgency": "Medium"}},

    # --- TELUGU + TENGLISH ---
    {"id": 17, "lang": "te", "text": "304 room lo washroom tap leak avuthundi anna pls send plumber", "expected": {"room_number": "304", "block": None, "category": "Plumbing", "urgency": "High"}},
    {"id": 18, "lang": "te", "text": "block b 205 lo fan tiragatledu current undi kani", "expected": {"room_number": "205", "block": "B", "category": "Electrical", "urgency": "Medium"}},
    {"id": 19, "lang": "te", "text": "wifi assalu work avvatledu 3rd floor a block lo", "expected": {"room_number": None, "block": "A", "category": "Wi-Fi", "urgency": "Medium"}},
    {"id": 20, "lang": "te", "text": "anna ma room 112 clean cheyandi 2 days nundi raledu", "expected": {"room_number": "112", "block": None, "category": "Housekeeping", "urgency": "Low"}},
    {"id": 21, "lang": "te", "text": "switch board lo sparks vastunnayi 408 c block urgent ga randi", "expected": {"room_number": "408", "block": "C", "category": "Electrical", "urgency": "High"}},
    {"id": 22, "lang": "te", "text": "washroom lo water ravatledu morning nundi", "expected": {"room_number": None, "block": None, "category": "Plumbing", "urgency": "High"}},
    {"id": 23, "lang": "te", "text": "room 203 tubelight blink avuthundi change cheyandi", "expected": {"room_number": "203", "block": None, "category": "Electrical", "urgency": "Low"}},
    {"id": 24, "lang": "te", "text": "b block 310 sink block ayyindi water potledu", "expected": {"room_number": "310", "block": "B", "category": "Plumbing", "urgency": "Medium"}},
    {"id": 25, "lang": "te", "text": "net chala slow ga undi 109 room lo", "expected": {"room_number": "109", "block": None, "category": "Wi-Fi", "urgency": "Low"}},
    {"id": 26, "lang": "te", "text": "corridor lo chetta ekkuva undi 2nd floor c block", "expected": {"room_number": None, "block": "C", "category": "Housekeeping", "urgency": "Low"}},
    {"id": 27, "lang": "te", "text": "geyser on chesthe trip avuthundi 401 a block", "expected": {"room_number": "401", "block": "A", "category": "Electrical", "urgency": "High"}},
    {"id": 28, "lang": "te", "text": "toilet flush pani cheyatledu room 218", "expected": {"room_number": "218", "block": None, "category": "Plumbing", "urgency": "Medium"}},
    {"id": 29, "lang": "te", "text": "router disconnected ani chupistundi 502 block b", "expected": {"room_number": "502", "block": "B", "category": "Wi-Fi", "urgency": "Medium"}},
    {"id": 30, "lang": "te", "text": "304 గదిలో బాత్రూమ్ ట్యాప్ లీక్ అవుతోంది ప్లంబర్ ని పంపండి", "expected": {"room_number": "304", "block": None, "category": "Plumbing", "urgency": "High"}},
    {"id": 31, "lang": "te", "text": "బ్యాడ్ స్మెల్ వస్తోంది రూమ్ 115 క్లీన్ చేయండి", "expected": {"room_number": "115", "block": None, "category": "Housekeeping", "urgency": "Low"}},
    {"id": 32, "lang": "te", "text": "కరెంట్ పోయింది 2nd floor A block మొత్తం", "expected": {"room_number": None, "block": "A", "category": "Electrical", "urgency": "High"}},
    {"id": 33, "lang": "te", "text": "ac remote work avvatledu 319 c block", "expected": {"room_number": "319", "block": "C", "category": "Electrical", "urgency": "Low"}},

    # --- HINDI + HINGLISH ---
    {"id": 34, "lang": "hi", "text": "bhai 304 washroom ka tap leak ho raha hai subah se plumber bhejo", "expected": {"room_number": "304", "block": None, "category": "Plumbing", "urgency": "High"}},
    {"id": 35, "lang": "hi", "text": "block b room 211 me wifi bilkul nahi chal raha kal raat se", "expected": {"room_number": "211", "block": "B", "category": "Wi-Fi", "urgency": "Medium"}},
    {"id": 36, "lang": "hi", "text": "fan bohot awaaz kar raha hai room 106 a block", "expected": {"room_number": "106", "block": "A", "category": "Electrical", "urgency": "Medium"}},
    {"id": 37, "lang": "hi", "text": "bhaiya safai wale ko bhejo room 302 me kachra jama hai", "expected": {"room_number": "302", "block": None, "category": "Housekeeping", "urgency": "Low"}},
    {"id": 38, "lang": "hi", "text": "switch board se spark aa raha hai 410 c block jaldi dekho", "expected": {"room_number": "410", "block": "C", "category": "Electrical", "urgency": "High"}},
    {"id": 39, "lang": "hi", "text": "bathroom me paani nahi aa raha hai", "expected": {"room_number": None, "block": None, "category": "Plumbing", "urgency": "High"}},
    {"id": 40, "lang": "hi", "text": "tubelight kharab ho gayi hai b-108 me", "expected": {"room_number": "108", "block": "B", "category": "Electrical", "urgency": "Low"}},
    {"id": 41, "lang": "hi", "text": "washbasin jaam ho gaya hai paani bhar raha hai 214", "expected": {"room_number": "214", "block": None, "category": "Plumbing", "urgency": "Medium"}},
    {"id": 42, "lang": "hi", "text": "3rd floor a block ka wifi router band pada hai", "expected": {"room_number": None, "block": "A", "category": "Wi-Fi", "urgency": "Medium"}},
    {"id": 43, "lang": "hi", "text": "corridor me jhadu pocha nahi hua 2 din se block c", "expected": {"room_number": None, "block": "C", "category": "Housekeeping", "urgency": "Low"}},
    {"id": 44, "lang": "hi", "text": "geyser garam nahi kar raha room 504 block a", "expected": {"room_number": "504", "block": "A", "category": "Electrical", "urgency": "Medium"}},
    {"id": 45, "lang": "hi", "text": "flush kaam nahi kar raha 119 b block", "expected": {"room_number": "119", "block": "B", "category": "Plumbing", "urgency": "Medium"}},
    {"id": 46, "lang": "hi", "text": "कमरा नंबर 207 में पंखा नहीं चल रहा है", "expected": {"room_number": "207", "block": None, "category": "Electrical", "urgency": "Medium"}},
    {"id": 47, "lang": "hi", "text": "बाथरूम का नल टूट गया है पानी बह रहा है 311", "expected": {"room_number": "311", "block": None, "category": "Plumbing", "urgency": "High"}},
    {"id": 48, "lang": "hi", "text": "internet nahi chal raha bhai exam hai aaj 405 c block", "expected": {"room_number": "405", "block": "C", "category": "Wi-Fi", "urgency": "High"}},
    {"id": 49, "lang": "hi", "text": "room 103 ka door lock toot gaya hai", "expected": {"room_number": "103", "block": None, "category": "Other", "urgency": "High"}},
    {"id": 50, "lang": "hi", "text": "pls check wifi and light both gone in 216 a block", "expected": {"room_number": "216", "block": "A", "category": "Electrical", "urgency": "High"}}
]

with open("evals/dataset_v1.jsonl", "w", encoding="utf-8") as f:
    for item in cases:
        f.write(json.dumps(item, ensure_ascii=False) + "\n")

print("Generated 50 trilingual test cases in evals/dataset_v1.jsonl")
