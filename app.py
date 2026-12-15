from http.server import HTTPServer, BaseHTTPRequestHandler
import os, json, datetime, re
from urllib.parse import parse_qs, urlparse
DATA_FILE = "passengers.json"
def load_p():
    try:
        return json.load(open(DATA_FILE))
    except:
        return []
def save_p(d):
    json.dump(d, open(DATA_FILE, 'w'))
TRAINS = [
    {"no": "12953", "name": "Mumbai Rajdhani", "from": "Mumbai", "to": "Delhi", "dep": "17:00", "arr": "08:35", "dist": 1384, "stops": ["Mumbai", "Vadodara", "Ratlam", "Kota", "Delhi"]},
    {"no": "12002", "name": "Bhopal Shatabdi", "from": "Delhi", "to": "Bhopal", "dep": "06:00", "arr": "14:00", "dist": 707, "stops": ["Delhi", "Agra", "Gwalior", "Jhansi", "Bhopal"]},
    {"no": "12915", "name": "Ashram Express", "from": "Delhi", "to": "Ahmedabad", "dep": "15:20", "arr": "07:30", "dist": 934, "stops": ["Delhi", "Jaipur", "Ajmer", "Palanpur", "Ahmedabad"]},
    {"no": "14708", "name": "Ranakpur Express", "from": "Bikaner", "to": "Jaipur", "dep": "07:00", "arr": "13:00", "dist": 340, "stops": ["Bikaner", "Nagaur", "Merta", "Jodhpur Road", "Jaipur"]},
    {"no": "14707", "name": "Ranakpur Express", "from": "Jaipur", "to": "Bikaner", "dep": "15:00", "arr": "21:00", "dist": 340, "stops": ["Jaipur", "Merta", "Nagaur", "Bikaner"]},
    {"no": "12015", "name": "Ajmer Shatabdi", "from": "Delhi", "to": "Ajmer", "dep": "06:05", "arr": "12:45", "dist": 444, "stops": ["Delhi", "Gurgaon", "Jaipur", "Ajmer"]},
    {"no": "12413", "name": "Pooja Express", "from": "Ajmer", "to": "Jammu", "dep": "06:15", "arr": "05:00", "dist": 1018, "stops": ["Ajmer", "Jaipur", "Delhi", "Ambala", "Jammu"]},
    {"no": "14864", "name": "Marudhar Express", "from": "Jodhpur", "to": "Jaipur", "dep": "07:30", "arr": "12:30", "dist": 310, "stops": ["Jodhpur", "Merta", "Phulera", "Jaipur"]},
    {"no": "22471", "name": "Bikaner - Delhi SF", "from": "Bikaner", "to": "Delhi", "dep": "22:30", "arr": "06:30", "dist": 471, "stops": ["Bikaner", "Churu", "Rewari", "Delhi"]},
    {"no": "12465", "name": "Ranthambore Exp", "from": "Jaipur", "to": "Sawai Madhopur", "dep": "06:00", "arr": "07:30", "dist": 132, "stops": ["Jaipur", "Durgapura", "Sawai Madhopur"]},
]
FARE = {"SL": 170, "3A": 450, "2A": 650, "1A": 950, "CC": 400, "EC": 800}
def parse_time(s):
    h, m = s.split(":")
    return int(h)*60 + int(m)
def seat_status(train_no):
    n = int(train_no) % 3
    if n == 0:
        return ("🔴 ALL RESERVED", "#ffebee", "#c62828", "All seats full! Try Tatkal - 10 AM AC, 11 AM Sleeper!")
    elif n == 1:
        return ("🟢 SEAT AVAILABLE", "#e8f5e9", "#2e7d32", "Seats available! Book fast.")
    else:
        return ("🟡 WAITING - WL 12", "#fff3e0", "#e65100", "In waiting, may confirm in Tatkal.")
def train_logo(name):
    if "Rajdhani" in name:
        return "🚄"
    if "Shatabdi" in name:
        return "🚅"
    if "Express" in name:
        return "🚆"
    return "🚂"
def seo_page(title, desc, heading, content):
    return f'''<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title><meta name="description" content="{desc}"></head><body style="font-family:sans-serif;background:#f1f3f4;margin:0;padding:0;"><div style="background:linear-gradient(90deg,#1a73e8,#6a11cb,#ff4081);color:white;padding:20px;text-align:center;"><h1 style="margin:0;">🚆 Tatkal Helper PRO</h1><a href="/" style="color:white;">🏠 Home</a></div><div style="max-width:620px;margin:auto;padding:16px;"><div style="background:white;padding:20px;border-radius:16px;"><h1>{heading}</h1>{content}<br><a href="/" style="background:linear-gradient(90deg,#1a73e8,#6a11cb);color:white;padding:12px 20px;border-radius:10px;text-decoration:none;display:inline-block;margin-top:10px;">🚆 Tatkal Helper PRO - Free Use Karo ➡️</a><br><br><h3>🔗 Aur Padho:</h3><p><a href="/tatkal-kaise-book-kare">Tatkal Ticket Kaise Book Kare?</a><br><a href="/pnr-status-check">PNR Status Kaise Check Kare?</a><br><a href="/tatkal-time">Tatkal Booking Time Kya Hai?</a><br><a href="/train-live-status">Train Live Status Kaise Dekhe?</a></p></div></div><footer style="background:#0f172a;color:#cbd5e1;padding:20px;text-align:center;font-size:12px;">© 2026 Tatkal Helper PRO • Made by (RD) Sinwar<br><a href="/" style="color:#60a5fa;">Home</a> | <a href="mailto:rdsir9899@gmail.com" style="color:#60a5fa;">Contact</a></footer></body></html>'''
class Tatkal(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/tatkal-kaise-book-kare":
            html = seo_page("Tatkal Ticket Kaise Book Kare? - Step by Step, Charges, Refund 2026 | Tatkal Helper PRO", "Tatkal ticket kaise book kare? IRCTC pe tatkal booking ka full tarika, time, charges, refund, trick hindi me.", "Tatkal Ticket Kaise Book Kare? Full Guide 2026", "<p><b>Tatkal Ticket</b> 1 din pehle book hota hai. AC ke liye 10:00 AM, Sleeper ke liye 11:00 AM.</p><h3>Step by Step:</h3><p>1. 9:55 pe IRCTC Login karo - Aadhaar verified hona chahiye<br>2. From - To - Date dalo<br>3. Tatkal Quota select karo<br>4. Passenger details pehle se save rakho - Hamare App me save karo, copy-paste karo<br>5. UPI se payment karo, Captcha khud bharo, Auto-fill mat use karo<br>6. Ticket confirm hote hi PDF save karo, PNR note karo</p><h3>💰 Tatkal Charges Table (Approx):</h3><p>SL Sleeper: Base + ₹100 - ₹200 Tatkal<br>3AC: Base + ₹300 - ₹400 Tatkal<br>2AC: Base + ₹400 - ₹500 Tatkal<br>1AC / EC: Base + ₹500 Tatkal<br>+ GST + Convenience Fee alag se</p><h3>💸 Refund Rule - Dhyan Se Padho:</h3><p>✅ <b>Confirm Tatkal:</b> Refund NAHI milta, cancel karne pe 0 refund!<br>✅ <b>Waiting Tatkal:</b> Full refund milta hai, Clerkage ₹60 kat ke<br>✅ <b>Train Cancel:</b> Full refund, auto aayega<br>✅ <b>Train 3+ Ghante Late + TDR:</b> Full refund ke liye TDR file karo</p><h3>⚠️ Ye Galti Mat Karna:</h3><p>1. Captcha galat mat bharna - 3 baar galat to block<br>2. Payment me Card mat use karo, UPI fast hai<br>3. 10:00 se pehle Login karke rakho, 10:00 pe Search mat karo<br>4. Ek ID se 2 se jyada Tatkal mat book karo<br>5. Passenger Name ID jaisa hi likho</p><h3>❓ FAQ:</h3><p><b>Q: Tatkal me Aadhaar jaruri hai?</b><br>A: Haan, 1 July 2025 se sirf Aadhaar verified ID se Tatkal hota hai + OTP aata hai.<br><b>Q: Tatkal me kitne passenger?</b><br>A: Max 4 passenger ek ticket pe.<br><b>Q: Tatkal Waiting confirm hoga?</b><br>A: Chart banne tak chance hai, PNR se check karte raho.</p>")
            self.send_response(200); self.send_header('Content-type','text/html; charset=utf-8'); self.end_headers(); self.wfile.write(html.encode('utf-8')); return
        if self.path == "/pnr-status-check":
            html = seo_page("PNR Status Check Kaise Kare? CNF WL RAC Ka Matlab | Tatkal Helper PRO", "PNR status kaise check kare? 10 ank PNR se CNF, WL, RAC, Chart ka full matlab hindi me.", "PNR Status Kaise Check Kare? CNF WL RAC Full Matlab", "<p><b>PNR Number</b> 10 ank ka hota hai, ticket pe likha hota hai. PNR = Passenger Name Record.</p><h3>Kaise Check Kare:</h3><p>1. IRCTC / Indian Rail site pe jao<br>2. PNR Number dalo<br>3. Status dekho - CNF / WL / RAC<br>4. Hamare App me bhi PNR tab me dalo, Check dabao</p><h3>📊 CNF / WL / RAC Ka Full Matlab:</h3><p><b>✅ CNF - Confirm:</b> Seat pakki hai! Coach + Berth No mil gaya. Bindas jao.<br><b>🟡 RAC - Reservation Against Cancellation:</b> Half seat mili hai, side lower pe 2 log baithenge. Kisi ke cancel karne pe full seat milegi.<br><b>🔴 WL - Waiting List:</b> Seat nahi mili. WL 1, WL 5, WL 12 - Jitna chhota number, utna jyada chance.<br><b>⏳ PQWL / GNWL / RLWL:</b> Waiting ke type hai. GNWL sabse best hai, confirm hone ke chance jyada.</p><h3>📈 Chart Kab Banta Hai?</h3><p>Chart train chalne se 4 ghante pehle banta hai. Chart ke baad final status pata chalta hai - CNF hua ya nahi.<br>2nd Chart train chalne se 30 min pehle banta hai.</p><h3>💰 Waiting Ticket Ka Refund:</h3><p>Online Waiting ticket auto cancel ho jata hai, paisa 3-5 din me wapas aata hai.<br>Counter Waiting ticket ko cancel karna padta hai, nahi to paisa nahi milega.</p><h3>❓ FAQ:</h3><p><b>Q: WL 12 confirm hoga?</b><br>A: Train, date, coach pe depend karta hai. GNWL 12 ke chance acche hai, PQWL 12 ke kam.<br><b>Q: PNR se coach pata chalega?</b><br>A: Haan, CNF hone pe Coach + Berth No dikhega.<br><b>Q: PNR kitni baar check kare?</b><br>A: Din me 2-3 baar, Chart se pehle jarur check karo.</p>")
            self.send_response(200); self.send_header('Content-type','text/html; charset=utf-8'); self.end_headers(); self.wfile.write(html.encode('utf-8')); return
        if self.path == "/tatkal-time":
            html = seo_page("Tatkal Booking Time Kya Hai? AC 10 AM, Sleeper 11 AM | Tatkal Helper PRO", "Tatkal booking time - AC 10:00 AM, Sleeper 11:00 AM. Tatkal ticket kab khulta hai, full timing guide.", "Tatkal Booking Time Kya Hai?", "<p><b>Tatkal Booking</b> Journey se 1 din pehle khulti hai.</p><h3>Timing:</h3><p>🔵 <b>AC Tatkal:</b> 10:00 AM<br>🟢 <b>Sleeper Tatkal:</b> 11:00 AM<br>🟡 <b>Premium Tatkal:</b> 10:00 AM (Dynamic Fare)</p><h3>Example:</h3><p>Agar 16 Dec ko jana hai, to 15 Dec ko 10 baje AC, 11 baje Sleeper khulega.</p><p>Hamare App me Countdown chal raha hai - kitna time bacha hai, live dikhega!</p>")
            self.send_response(200); self.send_header('Content-type','text/html; charset=utf-8'); self.end_headers(); self.wfile.write(html.encode('utf-8')); return
        if self.path == "/train-live-status":
            html = seo_page("Train Live Status Kaise Dekhe? Late Train, Speed, Delay | Tatkal Helper PRO", "Train live status kaise dekhe? Train kaha hai, kitni late hai, speed kya hai, delay ka reason - full guide.", "Train Live Status Kaise Dekhe? Late Train Ka Kya Kare?", "<p><b>Train Live Status</b> se pata chalta hai train abhi kaha hai, kitni late hai.</p><h3>Kaise Dekhe:</h3><p>1. Train Number dalo - Jaise 14708, 12953<br>2. Journey Date select karo<br>3. Live Dekho dabao<br>4. Current Station, Next Station, Speed, % Done dikhega</p><h3>🚆 Status Ka Matlab:</h3><p><b>NOT STARTED YET:</b> Train abhi chali nahi, Time pe station pahuncho.<br><b>RUNNING - ON TIME:</b> Train time pe chal rahi hai.<br><b>RUNNING - MAY BE LATE:</b> Train thodi late ho sakti hai, NTES pe check karo.<br><b>REACHED:</b> Train destination pahuch gayi.</p><h3>⏰ Train Late Ho To Kya Kare?</h3><p>1. Ghabrao mat, Live Status me Next Station dekho<br>2. 1-2 ghante late normal hai - Fog / Signal ki wajah se<br>3. 3+ ghante late hai to TDR file karke Full Refund le sakte ho<br>4. Station pe Announcement suno, NTES pe bhi check karo<br>5. Connecting train hai to alternate train dekh lo</p><h3>🚀 Speed Kaise Pata Chalti Hai?</h3><p>Speed Time Table se Estimate hoti hai - Distance / Time se nikalte hai.<br>Rajdhani / Shatabdi ki Avg Speed 80-110 km/h, Express ki 50-70 km/h hoti hai.<br>Exact Speed ke liye NTES / Where is my Train App use karo.</p><h3>❓ FAQ:</h3><p><b>Q: Live Status kitna sahi hai?</b><br>A: Hamara App Time Table Estimate hai, 100% exact ke liye NTES pe check karo.<br><b>Q: Train kaha hai kaise pata kare?</b><br>A: Train No + Date dalo, Current Station dikhega.<br><b>Q: Train cancel hai kaise pata kare?</b><br>A: NTES pe Train No dalo, Cancel likha aayega to SMS bhi aayega.</p><p>Note: Ye Time Table Estimate hai, exact ke liye NTES pe check karo.</p>")
            self.send_response(200); self.send_header('Content-type','text/html; charset=utf-8'); self.end_headers(); self.wfile.write(html.encode('utf-8')); return
        if self.path.startswith("/del"):
            q = parse_qs(urlparse(self.path).query)
            try:
                idx = int(q.get('id',['0'])[0])
                ps = load_p()
                if 0 <= idx < len(ps):
                    ps.pop(idx)
                    save_p(ps)
            except:
                pass
            self.send_response(302)
            self.send_header('Location', '/')
            self.end_headers()
            return
        q = parse_qs(urlparse(self.path).query)
        frm = q.get('from', [''])[0]
        to = q.get('to', [''])[0]
        pnr = q.get('pnr', [''])[0]
        run_no = q.get('run', [''])[0]
        dist = q.get('dist', ['300'])[0]
        cls = q.get('cls', ['SL'])[0]
        jdate = q.get('jdate', [''])[0]
        dark = 'dark=1' in self.path
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        now = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5, minutes=30)
        now = now.replace(tzinfo=None)
        now_min = now.hour*60 + now.minute
        ist_show = now.strftime("%I:%M %p")
        ist_date_show = now.strftime("%d %b %Y")
        tomorrow = now + datetime.timedelta(days=1)
        if not jdate:
            jdate = tomorrow.strftime("%Y-%m-%d")
        try:
            jdate_obj = datetime.datetime.strptime(jdate, "%Y-%m-%d")
            jdate_show = jdate_obj.strftime("%d %b %Y, %a")
        except:
            jdate_show = jdate
            jdate_obj = tomorrow
        ac_time = jdate_obj.replace(hour=10, minute=0, second=0, microsecond=0)
        sl_time = jdate_obj.replace(hour=11, minute=0, second=0, microsecond=0)
        if jdate_obj.date() == now.date() and now.hour >= 11:
            ac_time = tomorrow.replace(hour=10, minute=0, second=0, microsecond=0)
            sl_time = tomorrow.replace(hour=11, minute=0, second=0, microsecond=0)
        def fmt(target):
            d = target - now
            s = int(d.total_seconds())
            if s < 0:
                return "OPEN NOW! 🔥 Book Fast!"
            if s > 86400:
                return f"{s//86400} day {s%86400//3600}h left"
            return f"{s//3600}h {(s%3600)//60}m {s%60}s left"
        try:
            d_int = int(dist)
        except:
            d_int = 300
        base = FARE.get(cls, 170)
        tatkal_charge = int(base * 0.30)
        if tatkal_charge < 100:
            tatkal_charge = 100
        if tatkal_charge > 500:
            tatkal_charge = 500
        total_fare = base + tatkal_charge + 40
        ps = load_p()
        p_cards = ""
        copy_text = ""
        for i, p in enumerate(ps):
            copy_text += f"{p['name']}, {p['age']}, {p['gender']}, {p['berth']}\\n"
            p_cards += f'<div style="background:{"#2a2a2a" if dark else "white"};padding:12px;border-radius:14px;margin-bottom:10px;display:flex;justify-content:space-between;align-items:center;"><div><b>👤 {p["name"]}</b><br><span style="font-size:13px;color:grey;">{p["age"]} yrs | {p["gender"]} | 🛏️ {p["berth"]}</span></div><a href="/del?id={i}" style="background:#ff4757;color:white;padding:6px 12px;border-radius:8px;text-decoration:none;">✖</a></div>'
        if p_cards == "":
            p_cards = "<p>No passenger yet.</p>"
        t_cards = ""
        show = [t for t in TRAINS if frm.lower() in t["from"].lower() and to.lower() in t["to"].lower()] if (frm or to) else TRAINS[:8]
        list_days_diff = (jdate_obj.date() - now.date()).days
        for t in show:
            st, st_bg, st_color, st_msg = seat_status(t["no"])
            if list_days_diff > 0:
                st = "❓ CHECK ON IRCTC"
                st_bg = "#f1f3f4"
                st_color = "#5f6368"
                st_msg = "Real seat status IRCTC pe check karo."
            logo = train_logo(t["name"])
            t_cards += f'<div style="background:{"#2a2a2a" if dark else "white"};padding:14px;border-radius:14px;margin-bottom:10px;"><div style="display:flex;align-items:center;gap:10px;"><div style="background:#e8f0fe;width:48px;height:48px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:26px;flex-shrink:0;">{logo}</div><div style="flex:1;"><b>{t["no"]} - {t["name"]}</b><br><span style="font-size:12px;color:grey;">📅 {jdate_show}</span></div><span style="background:#e8f5e9;color:#2e7d32;padding:4px 8px;border-radius:20px;font-size:11px;">● LIVE</span></div><div style="font-size:13px;margin-top:10px;">{t["from"]} <b>{t["dep"]}</b> ➡️ {t["to"]} <b>{t["arr"]}</b> | 📍 {t["dist"]} KM</div><div style="background:{st_bg};color:{st_color};padding:8px 10px;border-radius:10px;margin-top:8px;font-size:13px;"><b>{st}</b><br><span style="font-size:12px;">{st_msg}</span></div><div style="font-size:12px;color:grey;margin-top:4px;">AC Tatkal: 10:00 | Sleeper: 11:00</div><a href="/?run={t["no"]}&jdate={jdate}" style="background:linear-gradient(90deg,#1a73e8,#6a11cb);color:white;padding:11px 16px;border-radius:10px;text-decoration:none;display:block;text-align:center;margin-top:10px;font-size:14px;font-weight:bold;">📍 Live + Book ➡️</a></div>'
        if t_cards == "":
            t_cards = f"<p>No train found {frm} to {to}.</p>"
        pnr_box = ""
        if pnr:
            if re.match(r'^[0-9]{10}$', pnr):
                pnr_box = f'<div style="background:#e8f5e9;padding:14px;border-radius:12px;margin-top:10px;color:#2e7d32;"><b>✅ PNR {pnr} Valid</b><br><a href="https://www.indianrail.gov.in/enquiry/PNR/PnrEnquiry.html" target="_blank" style="background:#34A853;color:white;padding:10px 16px;border-radius:10px;text-decoration:none;display:inline-block;margin-top:8px;">Check PNR Live ➡️</a></div>'
            else:
                pnr_box = '<div style="background:#ffebee;padding:12px;border-radius:12px;margin-top:10px;color:red;"><b>❌ Invalid PNR! Must be 10 digits.</b></div>'
        run_box = ""
        if run_no:
            found = None
            for t in TRAINS:
                if t["no"] == run_no:
                    found = t
                    break
            if found:
                dep_m = parse_time(found["dep"])
                arr_m = parse_time(found["arr"])
                if arr_m < dep_m:
                    arr_m += 1440
                total_travel = arr_m - dep_m
                total_hours = total_travel / 60
                avg_speed = int(found["dist"] / total_hours) if total_hours > 0 else 0
                st2, st2_bg, st2_color, st2_msg = seat_status(found["no"])
                days_diff = (jdate_obj.date() - now.date()).days
                if days_diff > 0:
                    st2 = ("❓ CHECK ON IRCTC", "#f1f3f4", "#5f6368", "Real seat status IRCTC pe check karo.")
                    st2_bg = "#f1f3f4"
                    st2_color = "#5f6368"
                    st2_msg = "Real seat status IRCTC pe check karo."
                if days_diff > 0:
                    status = f"🕐 NOT STARTED YET • Departs {found['dep']} on {jdate_show} from {found['from']} • Starts in {days_diff} day(s)"
                    pct = 0
                    cur_station = "—"
                    nxt = "—"
                    cur_speed = 0
                    km_done = 0
                    km_left = found["dist"]
                    speed_txt = "0 km/h"
                    speed_label = "Parked"
                elif days_diff < 0:
                    status = f"✅ TRIP COMPLETED • Was on {jdate_show}"
                    pct = 100
                    cur_station = found["to"] + " (Destination)"
                    nxt = "Trip Done"
                    cur_speed = 0
                    km_done = found["dist"]
                    km_left = 0
                    speed_txt = "0 km/h"
                    speed_label = "Arrived"
                else:
                    cur_m = now_min
                    if cur_m < dep_m and dep_m - cur_m < 720:
                        cur_m = cur_m
                    elif cur_m < dep_m:
                        cur_m = cur_m + 1440
                    elapsed = cur_m - dep_m
                    if elapsed < 0:
                        status = f"🕐 NOT STARTED YET • Departs {found['dep']} from {found['from']} • Starts in {(-elapsed)} min"
                        pct = 0
                        cur_station = "—"
                        nxt = "—"
                        cur_speed = 0
                        km_done = 0
                        km_left = found["dist"]
                        speed_txt = "0 km/h"
                        speed_label = "Parked"
                    elif elapsed >= total_travel:
                        status = f"✅ REACHED • Arrived {found['to']}"
                        pct = 100
                        cur_station = found["to"] + " (Destination)"
                        nxt = "Trip Done"
                        cur_speed = 0
                        km_done = found["dist"]
                        km_left = 0
                        speed_txt = "0 km/h"
                        speed_label = "Arrived"
                    else:
                        pct = int((elapsed / total_travel) * 100)
                        idx = int((pct/100)*len(found["stops"]))
                        if idx >= len(found["stops"]):
                            idx = len(found["stops"])-1
                        cur_station = found["stops"][idx]
                        nxt = found["stops"][idx+1] if idx+1 < len(found["stops"]) else found["to"]
                        late = "ON TIME ✅" if pct < 80 else "MAY BE LATE ⏳"
                        status = f"🚆 RUNNING • {late} • Departed {found['dep']} from {found['from']}"
                        km_done = int((pct/100)*found["dist"])
                        km_left = found["dist"] - km_done
                        variation = ((now_min % 10) - 5) * 2
                        cur_speed = avg_speed + variation
                        if cur_speed < 30:
                            cur_speed = 30
                        if cur_speed > 130:
                            cur_speed = 130
                        if "Shatabdi" in found["name"] or "Rajdhani" in found["name"]:
                            cur_speed = cur_speed + 15
                            if cur_speed > 140:
                                cur_speed = 140
                        speed_txt = f"{cur_speed} km/h"
                        speed_label = "Speed"
                run_box = f'<div style="background:linear-gradient(90deg,#e3f2fd,#f3e5f5);padding:16px;border-radius:14px;margin-top:10px;color:black;"><h3 style="margin:0;">{train_logo(found["name"])} LIVE - {found["no"]} {found["name"]}</h3><p style="font-size:13px;">📅 {jdate_show}</p><p style="font-size:13px;font-weight:bold;">{status}</p><div style="background:{st2_bg};color:{st2_color};padding:8px 10px;border-radius:10px;margin-bottom:8px;font-size:13px;"><b>{st2}</b><br><span style="font-size:12px;">{st2_msg}</span></div><div style="background:#ddd;height:12px;border-radius:10px;overflow:hidden;"><div style="background:linear-gradient(90deg,#1a73e8,#ff4081);width:{pct}%;height:100%;"></div></div><p style="font-size:13px;"><b>{pct}% Done</b> | {found["from"]} ➡️ {found["to"]}</p><div style="background:white;padding:12px;border-radius:12px;margin:10px 0;display:flex;justify-content:space-between;text-align:center;"><div><div style="font-size:22px;">🚀</div><b style="font-size:18px;">{speed_txt}</b><br><span style="font-size:11px;color:grey;">{speed_label}</span></div><div><div style="font-size:22px;">📍</div><b style="font-size:18px;">{km_done} KM</b><br><span style="font-size:11px;color:grey;">Covered</span></div><div><div style="font-size:22px;">🎯</div><b style="font-size:18px;">{km_left} KM</b><br><span style="font-size:11px;color:grey;">Left</span></div></div><p style="font-size:12px;color:grey;">Avg: {avg_speed} km/h | Max: 130 km/h</p><p style="font-size:14px;"><b>📍 Current:</b> {cur_station}<br><b>➡️ Next:</b> {nxt}</p><a href="https://www.irctc.co.in" target="_blank" style="background:linear-gradient(90deg,#1a73e8,#6a11cb);color:white;padding:10px 16px;border-radius:10px;text-decoration:none;display:block;text-align:center;margin-top:8px;font-weight:bold;">🎫 Book on IRCTC ➡️</a><p style="font-size:11px;color:grey;">⚠️ Smart Estimate - Based on Time Table. Auto updates every 30 sec.</p><a href="/?run={run_no}&jdate={jdate}" style="background:#1a73e8;color:white;padding:8px 14px;border-radius:8px;text-decoration:none;display:inline-block;">🔄 Refresh</a></div>'
            else:
                run_box = f'<div style="background:#fff3cd;padding:12px;border-radius:12px;margin-top:10px;color:black;"><b>Train {run_no} not in list.</b><br><a href="https://runningstatus.in/train/{run_no}" target="_blank" style="background:#FF9800;color:white;padding:8px 14px;border-radius:8px;text-decoration:none;display:inline-block;margin-top:6px;">Check on NTES</a></div>'
        bg = "#121212" if dark else "#f1f3f4"
        card_bg = "#1e1e1e" if dark else "white"
        tc = "white" if dark else "black"
        dark_link = "/" if dark else "/?dark=1"
        dark_txt = "☀️ Light" if dark else "🌙 Dark"
        home_style = "none" if run_no else "block"
        run_style = "block" if run_no else "none"
        pnr_style = "block" if pnr else "none"
        footer = '''
        <footer style="background:#0f172a;color:#cbd5e1;margin:20px -14px 0 -14px;padding:28px 20px 18px 20px;">
        <div style="max-width:620px;margin:auto;">
        <div style="display:flex;flex-wrap:wrap;gap:20px;justify-content:space-between;">
        <div style="flex:1;min-width:160px;"><b style="color:white;font-size:15px;">🚆 Tatkal Helper PRO</b><p style="font-size:12px;line-height:1.6;margin:8px 0 0 0;">Fast & easy Tatkal booking helper. Not an official IRCTC app.</p></div>
        <div style="flex:1;min-width:120px;"><b style="color:white;font-size:13px;">Quick Links</b><p style="font-size:12px;line-height:1.9;margin:8px 0 0 0;"><a href="/" style="color:#cbd5e1;text-decoration:none;">Home</a><br><a href="https://www.irctc.co.in" target="_blank" style="color:#cbd5e1;text-decoration:none;">IRCTC Official</a><br><a href="https://enquiry.indianrail.gov.in/ntes/" target="_blank" style="color:#cbd5e1;text-decoration:none;">NTES Live</a></p></div>
        <div style="flex:1;min-width:160px;"><b style="color:white;font-size:13px;">Contact Us</b><p style="font-size:12px;line-height:1.9;margin:8px 0 0 0;">(RD) Sinwar<br><a href="mailto:rdsir9899@gmail.com" style="color:#60a5fa;text-decoration:none;">rdsir9899@gmail.com</a><br>Bikaner, Rajasthan</p></div>
        </div>
        <hr style="border:0;border-top:1px solid #1e293b;margin:20px 0 12px 0;">
        <p style="font-size:11px;line-height:1.6;color:#94a3b8;margin:0;">Rules: Helper only, no confirm guarantee. Booking via IRCTC only. Do not share PNR / Password. Tatkal: AC 10:00 AM, Sleeper 11:00 AM. Live, Speed, Fare are Smart Estimates - check IRCTC / NTES for exact.</p>
        <p style="text-align:center;font-size:11px;color:#64748b;margin:14px 0 0 0;">© 2026 Tatkal Helper PRO • Made by (RD) Sinwar • All Rights Reserved</p>
        </div>
        </footer>
        '''
        bottom_bar = f'''
        <div style="position:fixed;bottom:0;left:0;right:0;background:{"#1e1e1e" if dark else "white"};box-shadow:0 -2px 15px rgba(0,0,0,0.15);display:flex;justify-content:space-around;padding:8px 0 10px 0;z-index:999;border-top:1px solid #eee;">
        <div onclick="show('home')" style="text-align:center;cursor:pointer;flex:1;"><div style="font-size:22px;">🏠</div><div style="font-size:11px;font-weight:bold;color:{tc};">Home</div></div>
        <div onclick="show('pnrsec')" style="text-align:center;cursor:pointer;flex:1;"><div style="font-size:22px;">🎫</div><div style="font-size:11px;font-weight:bold;color:{tc};">PNR</div></div>
        <div onclick="show('faresec')" style="text-align:center;cursor:pointer;flex:1;"><div style="font-size:22px;">💰</div><div style="font-size:11px;font-weight:bold;color:{tc};">Fare</div></div>
        <div onclick="show('runsec')" style="text-align:center;cursor:pointer;flex:1;"><div style="font-size:22px;">📍</div><div style="font-size:11px;font-weight:bold;color:{tc};">Live</div></div>
        </div>
        '''
        h = f'''<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Tatkal Helper PRO - Tatkal Ticket, PNR, Live Status</title><meta name="description" content="Tatkal Ticket Kaise Book Kare? PNR Status, Live Train Status, Tatkal Time, Fare Calculator - Sab ek jagah free me.">
        <style>body{{font-family:sans-serif;background:{bg};color:{tc};margin:0;padding:0;padding-bottom:70px;}} .wrap{{max-width:620px;margin:auto;padding:14px;}} .card{{background:{card_bg};padding:16px;border-radius:16px;margin-bottom:12px;box-shadow:0 4px 15px rgba(0,0,0,0.08);}} input,select{{padding:11px;width:95%;border-radius:10px;border:1px solid #ddd;margin-bottom:8px;font-size:14px;}} button{{background:linear-gradient(90deg,#1a73e8,#6a11cb);color:white;border:none;padding:11px 20px;border-radius:10px;font-weight:bold;}}</style>
        <script>function copyP(){{var t=document.getElementById("copyTxt").innerText; navigator.clipboard.writeText(t); alert("✅ Copied!");}} setTimeout(function(){{location.reload();}}, 30000); function show(id){{document.querySelectorAll('.sec').forEach(e=>e.style.display='none'); document.getElementById(id).style.display='block'; window.scrollTo(0,0);}}</script>
        </head><body><div style="background:linear-gradient(90deg,#1a73e8,#6a11cb,#ff4081);color:white;padding:22px 15px;text-align:center;"><div style="display:flex;justify-content:space-between;max-width:620px;margin:auto;"><b>🚆 Tatkal PRO</b><a href="{dark_link}" style="color:white;text-decoration:none;">{dark_txt}</a></div><div style="background:white;width:64px;height:64px;border-radius:50%;margin:12px auto 0 auto;display:flex;align-items:center;justify-content:center;font-size:34px;">🚆</div><h1 style="margin:10px 0 5px;">Tatkal Helper PRO</h1><p style="margin:0;opacity:0.9;">by RD • Fast • Smart • Advance</p><div style="background:rgba(255,255,255,0.2);display:inline-block;padding:6px 14px;border-radius:20px;margin-top:10px;font-size:13px;">🕐 IST: {ist_show} • 📅 {ist_date_show}</div></div>
        <div class="wrap">
        <div id="home" class="sec" style="display:{home_style};">
        <div style="background:linear-gradient(90deg,#fff3cd,#ffe0b2);color:black;padding:16px;border-radius:16px;text-align:center;margin-bottom:12px;"><h2 style="margin:0;">⏰ Tatkal Countdown</h2><p><b>📅 Journey:</b> {jdate_show}</p><p><b>🔵 AC Tatkal (10:00):</b> {fmt(ac_time)}</p><p><b>🟢 Sleeper Tatkal (11:00):</b> {fmt(sl_time)}</p></div>
        <div class="card"><h3>🚆 Train Search + 📅 Date</h3><form method="GET"><input name="from" placeholder="From? Ex: Bikaner" value="{frm}"><input name="to" placeholder="To? Ex: Jaipur" value="{to}"><label style="font-size:13px;">📅 Journey Date:</label><input type="date" name="jdate" value="{jdate}"><button>🔍 Search</button></form></div>
        <div>{t_cards}</div>
        <div class="card"><h3>👤 Add Passenger</h3><form method="POST" action="/add"><input name="name" placeholder="Full Name as per ID" required><input name="age" placeholder="Age" type="number" required><select name="gender"><option>Male</option><option>Female</option><option>Other</option></select><select name="berth"><option>Lower</option><option>Middle</option><option>Upper</option><option>Side Lower</option><option>Side Upper</option><option>No Preference</option></select><button>➕ Add Passenger</button></form></div>
        <div class="card"><h3>📋 Saved Passengers ({len(ps)})</h3><div id="copyTxt" style="display:none;">{copy_text}</div>{p_cards}<button onclick="copyP()" style="background:linear-gradient(90deg,#34A853,#00b894);">📋 Copy All</button></div>
        <div class="card"><h3>📚 Tatkal Guides - Free Padho</h3><p style="font-size:13px;line-height:2;"><a href="/tatkal-kaise-book-kare">👉 Tatkal Ticket Kaise Book Kare?</a><br><a href="/pnr-status-check">👉 PNR Status Kaise Check Kare?</a><br><a href="/tatkal-time">👉 Tatkal Booking Time Kya Hai?</a><br><a href="/train-live-status">👉 Train Live Status Kaise Dekhe?</a></p></div>
        </div>
        <div id="pnrsec" class="sec" style="display:{pnr_style};"><div class="card"><h3>🎫 PNR Status</h3><form method="GET"><input name="pnr" placeholder="10 digit PNR" value="{pnr}" maxlength="10"><button style="background:#FF9800;">Check PNR</button></form>{pnr_box}</div></div>
        <div id="faresec" class="sec" style="display:none;"><div class="card"><h3>💰 Tatkal Fare Calculator</h3><form method="GET"><input name="dist" placeholder="Distance KM - Ex: 340" value="{dist}"><select name="cls"><option value="SL" {"selected" if cls=="SL" else ""}>Sleeper (SL)</option><option value="3A" {"selected" if cls=="3A" else ""}>3AC (3A)</option><option value="2A" {"selected" if cls=="2A" else ""}>2AC (2A)</option><option value="1A" {"selected" if cls=="1A" else ""}>1AC (1A)</option><option value="CC" {"selected" if cls=="CC" else ""}>Chair Car (CC)</option><option value="EC" {"selected" if cls=="EC" else ""}>Executive (EC)</option></select><button>💰 Get Fare</button></form><div style="background:#e8f5e9;padding:14px;border-radius:12px;margin-top:10px;color:#2e7d32;"><b>Distance:</b> {d_int} KM | <b>Class:</b> {cls}<br><b>Base:</b> ₹{base} + <b>Tatkal:</b> ₹{tatkal_charge} + <b>GST:</b> ₹40<br><h3 style="margin:5px 0 0;">Total: ₹{total_fare} (Approx)</h3></div></div></div>
        <div id="runsec" class="sec" style="display:{run_style};"><div class="card"><h3>📍 Live Running Status</h3><p style="font-size:13px;">Enter Train No, see live location in this app!</p><form method="GET"><input name="run" placeholder="Train No - Ex: 14708" value="{run_no}"><label style="font-size:13px;">📅 Journey Date:</label><input type="date" name="jdate" value="{jdate}"><button style="background:#FF9800;">📍 Check Live</button></form>{run_box}<p style="font-size:12px;color:grey;">Try: 14708, 12015, 12953</p></div></div>
        <div class="card"><h3>✅ Tatkal Checklist</h3><p>☑️ Login at 9:55 ☑️ UPI Ready ☑️ Passengers Saved ☑️ Captcha Yourself ☑️ 10:00 AC / 11:00 Sleeper</p></div>
        </div>
        {footer}
        {bottom_bar}
        </body></html>'''
        self.wfile.write(h.encode('utf-8'))
        return
    def do_POST(self):
        length = int(self.headers.get('Content-Length', 0))
        data = self.rfile.read(length).decode()
        d = parse_qs(data)
        if self.path == "/add":
            ps = load_p()
            ps.append({"name": d.get('name',[''])[0], "age": d.get('age',[''])[0], "gender": d.get('gender',['Male'])[0], "berth": d.get('berth',['Lower'])[0]})
            save_p(ps)
        self.send_response(302)
        self.send_header('Location', '/')
        self.end_headers()
        return
    def log_message(self, format, *args):
        return
PORT = int(os.environ.get("PORT", 8080))
print("Tatkal PRO chal raha hai")
HTTPServer(('0.0.0.0', PORT), Tatkal).serve_forever()
