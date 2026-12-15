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
    {"no": "12953", "name": "Mumbai Rajdhani", "from": "Mumbai", "to": "Delhi", "dep": "17:00", "arr": "08:35", "dist": 1384},
    {"no": "12002", "name": "Bhopal Shatabdi", "from": "Delhi", "to": "Bhopal", "dep": "06:00", "arr": "14:00", "dist": 707},
    {"no": "12915", "name": "Ashram Express", "from": "Delhi", "to": "Ahmedabad", "dep": "15:20", "arr": "07:30", "dist": 934},
    {"no": "14708", "name": "Ranakpur Express", "from": "Bikaner", "to": "Jaipur", "dep": "07:00", "arr": "13:00", "dist": 340},
    {"no": "14707", "name": "Ranakpur Express", "from": "Jaipur", "to": "Bikaner", "dep": "15:00", "arr": "21:00", "dist": 340},
    {"no": "12015", "name": "Ajmer Shatabdi", "from": "Delhi", "to": "Ajmer", "dep": "06:05", "arr": "12:45", "dist": 444},
    {"no": "12413", "name": "Pooja Express", "from": "Ajmer", "to": "Jammu", "dep": "06:15", "arr": "05:00", "dist": 1018},
    {"no": "14864", "name": "Marudhar Express", "from": "Jodhpur", "to": "Jaipur", "dep": "07:30", "arr": "12:30", "dist": 310},
    {"no": "14863", "name": "Marudhar Express", "from": "Jaipur", "to": "Jodhpur", "dep": "14:30", "arr": "19:30", "dist": 310},
    {"no": "22471", "name": "Bikaner - Delhi SF", "from": "Bikaner", "to": "Delhi", "dep": "22:30", "arr": "06:30", "dist": 471},
    {"no": "22472", "name": "Delhi - Bikaner SF", "from": "Delhi", "to": "Bikaner", "dep": "22:00", "arr": "06:00", "dist": 471},
    {"no": "12925", "name": "Paschim Express", "from": "Mumbai", "to": "Amritsar", "dep": "11:35", "arr": "16:30", "dist": 1821},
    {"no": "12155", "name": "Bhopal Express", "from": "Bhopal", "to": "Delhi", "dep": "21:30", "arr": "05:30", "dist": 707},
    {"no": "12909", "name": "Garib Rath", "from": "Mumbai", "to": "Delhi", "dep": "12:15", "arr": "06:15", "dist": 1384},
    {"no": "12462", "name": "Manduadih SF", "from": "Jodhpur", "to": "Delhi", "dep": "18:00", "arr": "05:00", "dist": 620},
    {"no": "12465", "name": "Ranthambore Exp", "from": "Jaipur", "to": "Sawai Madhopur", "dep": "06:00", "arr": "07:30", "dist": 132},
    {"no": "12921", "name": "Flying Ranee", "from": "Mumbai", "to": "Surat", "dep": "18:05", "arr": "22:15", "dist": 263},
    {"no": "19708", "name": "Amrapur Aravali", "from": "Jaipur", "to": "Mumbai", "dep": "21:00", "arr": "12:00", "dist": 1140},
    {"no": "14662", "name": "Malani Express", "from": "Barmer", "to": "Delhi", "dep": "18:30", "arr": "08:00", "dist": 800},
    {"no": "15609", "name": "Avadh Assam Exp", "from": "Lalgarh", "to": "Guwahati", "dep": "20:00", "arr": "12:00", "dist": 2200},
]
FARE = {"SL": 170, "3A": 450, "2A": 650, "1A": 950, "CC": 400, "EC": 800}
class Tatkal(BaseHTTPRequestHandler):
    def do_GET(self):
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
        dark = 'dark=1' in self.path
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        now = datetime.datetime.now()
        tomorrow = now + datetime.timedelta(days=1)
        ac_time = tomorrow.replace(hour=10, minute=0, second=0, microsecond=0)
        sl_time = tomorrow.replace(hour=11, minute=0, second=0, microsecond=0)
        if now.hour < 10:
            ac_time = now.replace(hour=10, minute=0, second=0, microsecond=0)
            sl_time = now.replace(hour=11, minute=0, second=0, microsecond=0)
        def fmt(target):
            d = target - now
            s = int(d.total_seconds())
            if s < 0:
                return "KHUL GAYA! 🔥 Jaldi Book Karo!"
            return f"{s//3600}h {(s%3600)//60}m {s%60}s bacha"
        # Fare calc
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
            p_cards += f'<div style="background:{"#2a2a2a" if dark else "white"};padding:12px;border-radius:14px;margin-bottom:10px;display:flex;justify-content:space-between;align-items:center;box-shadow:0 2px 8px rgba(0,0,0,0.08);"><div><b>👤 {p["name"]}</b><br><span style="font-size:13px;color:grey;">{p["age"]} saal | {p["gender"]} | 🛏️ {p["berth"]}</span></div><a href="/del?id={i}" style="background:#ff4757;color:white;padding:6px 12px;border-radius:8px;text-decoration:none;">✖</a></div>'
        if p_cards == "":
            p_cards = "<p>Abhi koi passenger nahi hai.</p>"
        t_cards = ""
        show = [t for t in TRAINS if frm.lower() in t["from"].lower() and to.lower() in t["to"].lower()] if (frm or to) else TRAINS[:8]
        for t in show:
            t_cards += f'<div style="background:{"#2a2a2a" if dark else "white"};padding:14px;border-radius:14px;margin-bottom:10px;box-shadow:0 2px 8px rgba(0,0,0,0.08);"><div style="display:flex;justify-content:space-between;"><b>🚆 {t["no"]} - {t["name"]}</b><span style="background:#e8f5e9;color:#2e7d32;padding:4px 8px;border-radius:20px;font-size:11px;">● LIVE</span></div><div style="font-size:13px;margin-top:6px;">{t["from"]} <b>{t["dep"]}</b> ➡️ {t["to"]} <b>{t["arr"]}</b> | 📍 {t["dist"]} KM</div><div style="font-size:12px;color:grey;margin-top:4px;">AC Tatkal: 10:00 | Sleeper: 11:00</div><a href="https://www.irctc.co.in" target="_blank" style="background:linear-gradient(90deg,#1a73e8,#6a11cb);color:white;padding:9px 16px;border-radius:10px;text-decoration:none;display:inline-block;margin-top:10px;font-size:13px;">Book on IRCTC ➡️</a> <a href="https://runningstatus.in/train/{t["no"]}" target="_blank" style="background:#FF9800;color:white;padding:9px 14px;border-radius:10px;text-decoration:none;display:inline-block;margin-top:10px;font-size:13px;">Live Status</a></div>'
        if t_cards == "":
            t_cards = f"<p>{frm} se {to} ke liye train nahi mili.</p>"
        pnr_box = ""
        if pnr:
            if re.match(r'^[0-9]{10}$', pnr):
                pnr_box = f'<div style="background:#e8f5e9;padding:14px;border-radius:12px;margin-top:10px;color:#2e7d32;"><b>✅ PNR {pnr} sahi hai</b><br><span style="font-size:13px;">Live status ke liye neeche dabao</span><br><a href="https://www.indianrail.gov.in/enquiry/PNR/PnrEnquiry.html" target="_blank" style="background:#34A853;color:white;padding:10px 16px;border-radius:10px;text-decoration:none;display:inline-block;margin-top:8px;">PNR Live Dekho ➡️</a></div>'
            else:
                pnr_box = '<div style="background:#ffebee;padding:12px;border-radius:12px;margin-top:10px;color:red;"><b>❌ Galat PNR! 10 ank ka hota hai.</b></div>'
        run_box = ""
        if run_no:
            run_box = f'<div style="background:#e3f2fd;padding:12px;border-radius:12px;margin-top:10px;"><b>🚆 Train {run_no} Live Status</b><br><a href="https://runningstatus.in/train/{run_no}" target="_blank" style="background:#1a73e8;color:white;padding:9px 14px;border-radius:8px;text-decoration:none;display:inline-block;margin-top:6px;">Running Status Dekho ➡️</a> <a href="https://enquiry.indianrail.gov.in/ntes/" target="_blank" style="background:#FF9800;color:white;padding:9px 14px;border-radius:8px;text-decoration:none;display:inline-block;margin-top:6px;">NTES pe Dekho</a></div>'
        bg = "#121212" if dark else "#f1f3f4"
        card_bg = "#1e1e1e" if dark else "white"
        tc = "white" if dark else "black"
        dark_link = "/" if dark else "/?dark=1"
        dark_txt = "☀️ Light Mode" if dark else "🌙 Dark Mode"
        h = f'''<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Tatkal Helper PRO - RD</title>
        <style>body{{font-family:sans-serif;background:{bg};color:{tc};margin:0;padding:0;}} .wrap{{max-width:620px;margin:auto;padding:14px;}} .card{{background:{card_bg};padding:16px;border-radius:16px;margin-bottom:12px;box-shadow:0 4px 15px rgba(0,0,0,0.08);}} input,select{{padding:11px;width:95%;border-radius:10px;border:1px solid #ddd;margin-bottom:8px;font-size:14px;}} button{{background:linear-gradient(90deg,#1a73e8,#6a11cb);color:white;border:none;padding:11px 20px;border-radius:10px;font-weight:bold;}} .tab{{display:inline-block;padding:8px 14px;border-radius:20px;background:{card_bg};margin:3px;font-size:13px;}}</style>
        <script>function copyP(){{var t=document.getElementById("copyTxt").innerText; navigator.clipboard.writeText(t); alert("✅ Copy ho gaya! IRCTC me paste karo");}} setTimeout(function(){{location.reload();}}, 30000); function show(id){{document.querySelectorAll('.sec').forEach(e=>e.style.display='none'); document.getElementById(id).style.display='block';}}</script>
        </head><body><div style="background:linear-gradient(90deg,#1a73e8,#6a11cb,#ff4081);color:white;padding:22px 15px;text-align:center;"><div style="display:flex;justify-content:space-between;max-width:620px;margin:auto;"><b>🚄 Tatkal PRO</b><a href="{dark_link}" style="color:white;text-decoration:none;">{dark_txt}</a></div><h1 style="margin:10px 0 5px;">Tatkal Helper PRO</h1><p style="margin:0;opacity:0.9;">by RD • Fast • Smart • Advance</p></div>
        <div class="wrap">
        <div style="text-align:center;margin-bottom:10px;"><span class="tab" onclick="show('home')">🏠 Home</span><span class="tab" onclick="show('pnrsec')">🎫 PNR</span><span class="tab" onclick="show('faresec')">💰 Fare</span><span class="tab" onclick="show('runsec')">🚆 Live</span></div>
        <div id="home" class="sec">
        <div style="background:linear-gradient(90deg,#fff3cd,#ffe0b2);color:black;padding:16px;border-radius:16px;text-align:center;margin-bottom:12px;"><h2 style="margin:0;">⏰ Tatkal Countdown</h2><p><b>🔵 AC Tatkal (10:00):</b> {fmt(ac_time)}</p><p><b>🟢 Sleeper Tatkal (11:00):</b> {fmt(sl_time)}</p><p style="font-size:12px;">⚡ 10 baje se pehle IRCTC Login karke rakho!</p></div>
        <div class="card"><h3>🚆 Train Search - 20+ Trains</h3><form method="GET"><input name="from" placeholder="Kaha se? Ex: Bikaner" value="{frm}"><input name="to" placeholder="Kaha tak? Ex: Jaipur" value="{to}"><button>🔍 Search Karo</button></form></div>
        <div>{t_cards}</div>
        <div class="card"><h3>👤 Passenger Add Karo</h3><form method="POST" action="/add"><input name="name" placeholder="Pura Naam - Jaise ID me hai" required><input name="age" placeholder="Age" type="number" required><select name="gender"><option>Male</option><option>Female</option><option>Other</option></select><select name="berth"><option>Lower</option><option>Middle</option><option>Upper</option><option>Side Lower</option><option>Side Upper</option><option>No Preference</option></select><button>➕ Add Passenger</button></form></div>
        <div class="card"><h3>📋 Saved Passengers ({len(ps)})</h3><div id="copyTxt" style="display:none;">{copy_text}</div>{p_cards}<button onclick="copyP()" style="background:linear-gradient(90deg,#34A853,#00b894);">📋 Sab Copy Karo - IRCTC me Paste Karne Ke Liye</button></div>
        </div>
        <div id="pnrsec" class="sec" style="display:none;"><div class="card"><h3>🎫 PNR Status Check Karo</h3><form method="GET"><input name="pnr" placeholder="10 ank ka PNR - Ex: 1234567890" value="{pnr}" maxlength="10"><button style="background:#FF9800;">PNR Check Karo</button></form>{pnr_box}<p style="font-size:12px;color:grey;">PNR ticket pe hota hai. Live data IRCTC / NTES se milega.</p><h4>PNR ka matlab:</h4><p style="font-size:13px;">✅ <b>CNF</b> = Confirm ho gaya<br>⏳ <b>RAC</b> = Aadhi seat mili, confirm ho sakta hai<br>❌ <b>WL</b> = Waiting, confirm hone ke chance kam</p></div></div>
        <div id="faresec" class="sec" style="display:none;"><div class="card"><h3>💰 Tatkal Fare Calculator</h3><form method="GET"><input name="dist" placeholder="Distance KM - Ex: 340" value="{dist}"><select name="cls"><option value="SL" {"selected" if cls=="SL" else ""}>Sleeper (SL)</option><option value="3A" {"selected" if cls=="3A" else ""}>3AC (3A)</option><option value="2A" {"selected" if cls=="2A" else ""}>2AC (2A)</option><option value="1A" {"selected" if cls=="1A" else ""}>1AC (1A)</option><option value="CC" {"selected" if cls=="CC" else ""}>Chair Car (CC)</option><option value="EC" {"selected" if cls=="EC" else ""}>Executive (EC)</option></select><button>💰 Fare Nikalo</button></form><div style="background:#e8f5e9;padding:14px;border-radius:12px;margin-top:10px;color:#2e7d32;"><b>Distance:</b> {d_int} KM | <b>Class:</b> {cls}<br><b>Base Fare:</b> ₹{base}<br><b>Tatkal Charge:</b> ₹{tatkal_charge}<br><b>GST + Charges:</b> ₹40<br><h3 style="margin:5px 0 0;">Total: ₹{total_fare} (Approx)</h3><p style="font-size:12px;">Ye approx hai, exact IRCTC pe dikhega.</p></div></div></div>
        <div id="runsec" class="sec" style="display:none;"><div class="card"><h3>🚆 Live Running Status</h3><form method="GET"><input name="run" placeholder="Train No - Ex: 14708" value="{run_no}"><button style="background:#FF9800;">Live Dekho</button></form>{run_box}<p style="font-size:13px;">Train kaha pahuchi, kitni late hai — sab live dikhega.</p></div></div>
        <div class="card"><h3>✅ Tatkal PRO Checklist</h3><p>☑️ 9:55 pe IRCTC Login ☑️ UPI Ready ☑️ Passenger Save ☑️ Captcha Khud Bharo ☑️ 10:00 AC / 11:00 Sleeper</p></div>
        <p style="text-align:center;font-size:12px;color:grey;">Tatkal Helper PRO by RD • Ye helper hai, auto-bot nahi.</p>
        </div></body></html>'''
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
