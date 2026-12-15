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
    {"no": "12953", "name": "Mumbai Rajdhani", "from": "Mumbai", "to": "Delhi", "dep": "17:00", "arr": "08:35"},
    {"no": "12002", "name": "Bhopal Shatabdi", "from": "Delhi", "to": "Bhopal", "dep": "06:00", "arr": "14:00"},
    {"no": "12915", "name": "Ashram Express", "from": "Delhi", "to": "Ahmedabad", "dep": "15:20", "arr": "07:30"},
    {"no": "14708", "name": "Ranakpur Express", "from": "Bikaner", "to": "Jaipur", "dep": "07:00", "arr": "13:00"},
    {"no": "14707", "name": "Ranakpur Express", "from": "Jaipur", "to": "Bikaner", "dep": "15:00", "arr": "21:00"},
    {"no": "12015", "name": "Ajmer Shatabdi", "from": "Delhi", "to": "Ajmer", "dep": "06:05", "arr": "12:45"},
    {"no": "12413", "name": "Pooja Express", "from": "Ajmer", "to": "Jammu", "dep": "06:15", "arr": "05:00"},
    {"no": "12414", "name": "Pooja Express", "from": "Jammu", "to": "Ajmer", "dep": "07:00", "arr": "05:30"},
    {"no": "12921", "name": "Flying Ranee", "from": "Mumbai", "to": "Surat", "dep": "18:05", "arr": "22:15"},
    {"no": "12465", "name": "Ranthambore Express", "from": "Jaipur", "to": "Sawai Madhopur", "dep": "06:00", "arr": "07:30"},
    {"no": "14864", "name": "Marudhar Express", "from": "Jodhpur", "to": "Jaipur", "dep": "07:30", "arr": "12:30"},
    {"no": "14863", "name": "Marudhar Express", "from": "Jaipur", "to": "Jodhpur", "dep": "14:30", "arr": "19:30"},
    {"no": "22471", "name": "Bikaner - Delhi Superfast", "from": "Bikaner", "to": "Delhi", "dep": "22:30", "arr": "06:30"},
    {"no": "22472", "name": "Delhi - Bikaner Superfast", "from": "Delhi", "to": "Bikaner", "dep": "22:00", "arr": "06:00"},
    {"no": "12925", "name": "Paschim Express", "from": "Mumbai", "to": "Amritsar", "dep": "11:35", "arr": "16:30"},
    {"no": "12926", "name": "Paschim Express", "from": "Amritsar", "to": "Mumbai", "dep": "08:30", "arr": "13:35"},
    {"no": "12155", "name": "Bhopal Express", "from": "Bhopal", "to": "Delhi", "dep": "21:30", "arr": "05:30"},
    {"no": "12156", "name": "Bhopal Express", "from": "Delhi", "to": "Bhopal", "dep": "21:15", "arr": "05:30"},
    {"no": "12909", "name": "Bandara Terminus Garib Rath", "from": "Mumbai", "to": "Delhi", "dep": "12:15", "arr": "06:15"},
    {"no": "12462", "name": "Manduadih Superfast", "from": "Jodhpur", "to": "Delhi", "dep": "18:00", "arr": "05:00"},
]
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
                return "KHUL GAYA! Jaldi Book Karo!"
            return f"{s//3600} ghante {(s%3600)//60} min {s%60} sec bacha"
        ps = load_p()
        p_cards = ""
        copy_text = ""
        for i, p in enumerate(ps):
            copy_text += f"{p['name']}, {p['age']}, {p['gender']}, {p['berth']}\\n"
            p_cards += f'<div style="background:white;padding:12px;border-radius:12px;margin-bottom:10px;display:flex;justify-content:space-between;align-items:center;"><div><b>{p["name"]}</b><br><span style="font-size:13px;color:grey;">{p["age"]} saal | {p["gender"]} | {p["berth"]}</span></div><a href="/del?id={i}" style="background:red;color:white;padding:6px 12px;border-radius:8px;text-decoration:none;">Delete</a></div>'
        if p_cards == "":
            p_cards = "<p>Abhi koi passenger nahi hai. Neeche se add karo.</p>"
        t_cards = ""
        show = [t for t in TRAINS if frm.lower() in t["from"].lower() and to.lower() in t["to"].lower()] if (frm or to) else TRAINS
        for t in show:
            t_cards += f'<div style="background:white;padding:12px;border-radius:12px;margin-bottom:10px;"><b>{t["no"]} - {t["name"]}</b><br><span style="font-size:13px;">{t["from"]} ({t["dep"]}) ➡️ {t["to"]} ({t["arr"]})</span><br><span style="font-size:13px;color:green;">AC Tatkal: 10:00 | Sleeper: 11:00</span><br><a href="https://www.irctc.co.in" target="_blank" style="background:#1a73e8;color:white;padding:8px 14px;border-radius:8px;text-decoration:none;display:inline-block;margin-top:8px;">IRCTC pe Book Karo ➡️</a></div>'
        if t_cards == "":
            t_cards = f"<p>{frm} se {to} ke liye train list me nahi mili. IRCTC pe search karo.</p>"
        # PNR logic
        pnr_box = ""
        if pnr:
            if re.match(r'^[0-9]{10}$', pnr):
                pnr_box = f'<div style="background:#e8f5e9;padding:12px;border-radius:12px;margin-top:10px;"><b>PNR {pnr} sahi hai ✅</b><br><span style="font-size:13px;">IRCTC pe live status dekhne ke liye neeche button dabao. PNR ka live data sirf IRCTC / NTES pe milta hai.</span><br><a href="https://www.indianrail.gov.in/enquiry/PNR/PnrEnquiry.html" target="_blank" style="background:#34A853;color:white;padding:10px 16px;border-radius:8px;text-decoration:none;display:inline-block;margin-top:8px;">PNR Status Dekho ➡️</a> <a href="https://www.irctc.co.in/nget/train-search" target="_blank" style="background:#1a73e8;color:white;padding:10px 16px;border-radius:8px;text-decoration:none;display:inline-block;margin-top:8px;">IRCTC pe Check Karo</a></div>'
            else:
                pnr_box = '<div style="background:#ffebee;padding:12px;border-radius:12px;margin-top:10px;color:red;"><b>Galat PNR! PNR 10 ank ka hota hai. Dobara check karo.</b></div>'
        h = f'''<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Tatkal Helper - RD</title>
        <style>body{{font-family:sans-serif;background:#f1f3f4;margin:0;padding:0;}} .wrap{{max-width:600px;margin:auto;padding:15px;}} .card{{background:white;padding:15px;border-radius:12px;margin-bottom:12px;}} input,select{{padding:10px;width:95%;border-radius:8px;border:1px solid #ddd;margin-bottom:8px;}} button{{background:#1a73e8;color:white;border:none;padding:10px 20px;border-radius:8px;}}</style>
        <script>function copyP(){{var t=document.getElementById("copyTxt").innerText; navigator.clipboard.writeText(t); alert("Copy ho gaya! IRCTC me paste karo");}} setTimeout(function(){{location.reload();}}, 30000);</script>
        </head><body><div style="background:#1a73e8;color:white;padding:20px;text-align:center;"><h1 style="margin:0;">🚄 Tatkal Helper</h1><p style="margin:5px;">Darshan - Fast Tatkal Booking Helper</p></div>
        <div class="wrap">
        <div style="background:#fff3cd;padding:15px;border-radius:12px;text-align:center;margin-bottom:12px;"><h2 style="margin:0;">⏰ Tatkal Countdown</h2><p><b>AC Tatkal (10:00):</b> {fmt(ac_time)}</p><p><b>Sleeper Tatkal (11:00):</b> {fmt(sl_time)}</p><p style="font-size:12px;color:grey;">Page har 30 sec me auto refresh hoga</p></div>
        <div class="card"><h3>🎫 PNR Status Check Karo</h3><form method="GET"><input name="pnr" placeholder="10 ank ka PNR - Ex: 1234567890" value="{pnr}" maxlength="10"><button style="background:#FF9800;">PNR Check Karo</button></form>{pnr_box}<p style="font-size:12px;color:grey;">PNR ticket pe likha hota hai. Live status IRCTC / NTES se milega.</p></div>
        <div class="card"><h3>🚆 Train Search - 20 Trains</h3><form method="GET"><input name="from" placeholder="Kaha se? Ex: Delhi" value="{frm}"><input name="to" placeholder="Kaha tak? Ex: Jaipur" value="{to}"><button>Search Karo</button></form></div>
        <div>{t_cards}</div>
        <div class="card"><h3>👤 Passenger Add Karo</h3><form method="POST" action="/add"><input name="name" placeholder="Pura Naam - Jaise ID me hai" required><input name="age" placeholder="Age" type="number" required><select name="gender"><option>Male</option><option>Female</option><option>Other</option></select><select name="berth"><option>Lower</option><option>Middle</option><option>Upper</option><option>Side Lower</option><option>Side Upper</option><option>No Preference</option></select><button>Add Passenger</button></form></div>
        <div class="card"><h3>📋 Saved Passengers ({len(ps)})</h3><div id="copyTxt" style="display:none;">{copy_text}</div>{p_cards}<button onclick="copyP()" style="background:#34A853;">📋 Sab Copy Karo</button></div>
        <div class="card"><h3>✅ Tatkal Checklist</h3><p>☑️ IRCTC me 9:55 pe Login karke rakho</p><p>☑️ Payment ke liye UPI / Card ready rakho</p><p>☑️ Passenger details upar save kar lo</p><p>☑️ Captcha khud bharna hai</p><p>☑️ 10:00 AC, 11:00 Sleeper khulta hai</p></div>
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
print("Tatkal Helper chal raha hai")
HTTPServer(('0.0.0.0', PORT), Tatkal).serve_forever()
