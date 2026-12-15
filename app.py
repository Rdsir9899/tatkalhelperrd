from http.server import HTTPServer, BaseHTTPRequestHandler
import os, json, datetime, re
from urllib.parse import parse_qs, urlparse
DATA_FILE = "passengers.json"
PAGES_FILE = "pages.json"
TRAINS_FILE = "trains.json"
SETTINGS_FILE = "settings.json"
ADMIN_KEY = "RD123"

def load_json(f, default):
    try:
        d = json.load(open(f))
        if not d:
            raise Exception("empty")
        return d
    except:
        json.dump(default, open(f,'w'), ensure_ascii=False)
        return default
def save_json(f, d):
    json.dump(d, open(f,'w'), ensure_ascii=False)

def default_settings():
    return {"site_name": "Tatkal Helper PRO", "tagline": "by RD • Fast • Smart • Advance", "email": "rdsir9899@gmail.com", "city": "Bikaner, Rajasthan", "owner": "(RD) Sinwar", "footer_text": "Rules: Helper only, no confirm guarantee. Booking via IRCTC only. Do not share PNR / Password. Tatkal: AC 10:00 AM, Sleeper 11:00 AM. Live, Speed, Fare are Smart Estimates - check IRCTC / NTES for exact.", "checklist": "☑️ Login at 9:55 ☑️ UPI Ready ☑️ Passengers Saved ☑️ Captcha Yourself ☑️ 10:00 AC / 11:00 Sleeper", "fare": {"SL": 170, "3A": 450, "2A": 650, "1A": 950, "CC": 400, "EC": 800}}
def default_trains():
    return [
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
def default_pages():
    return {
        "tatkal-kaise-book-kare": {"title": "Tatkal Ticket Kaise Book Kare? - Step by Step, Charges, Refund 2026 | Tatkal Helper PRO", "desc": "Tatkal ticket kaise book kare? IRCTC pe tatkal booking ka full tarika.", "heading": "Tatkal Ticket Kaise Book Kare? Full Guide 2026", "content": "<p><b>Tatkal Ticket</b> 1 din pehle book hota hai. AC 10:00 AM, Sleeper 11:00 AM.</p><h3>Step by Step:</h3><p>1. 9:55 pe IRCTC Login karo<br>2. From - To - Date dalo<br>3. Tatkal Quota select karo<br>4. Passenger details save rakho<br>5. UPI se payment karo<br>6. PDF save karo</p><h3>💰 Charges:</h3><p>SL: Rs.100-200, 3AC: Rs.300-400, 2AC: Rs.400-500</p><h3>💸 Refund:</h3><p>Confirm Tatkal: No Refund<br>Waiting Tatkal: Full Refund - Rs.60 kat ke</p>"},
        "pnr-status-check": {"title": "PNR Status Check Kaise Kare? CNF WL RAC | Tatkal Helper PRO", "desc": "PNR status kaise check kare? CNF WL RAC ka matlab.", "heading": "PNR Status Kaise Check Kare?", "content": "<p><b>PNR</b> 10 ank ka hota hai.</p><h3>CNF / WL / RAC:</h3><p>CNF: Seat pakki<br>RAC: Half seat<br>WL: Waiting, chhota number = jyada chance</p><h3>Chart:</h3><p>Chart 4 ghante pehle banta hai.</p>"},
        "tatkal-time": {"title": "Tatkal Booking Time Kya Hai? AC 10 AM, Sleeper 11 AM", "desc": "Tatkal booking time guide.", "heading": "Tatkal Booking Time Kya Hai?", "content": "<p>AC Tatkal: 10:00 AM<br>Sleeper Tatkal: 11:00 AM<br>Premium Tatkal: 10:00 AM</p>"},
        "train-live-status": {"title": "Train Live Status Kaise Dekhe? Late Train | Tatkal Helper PRO", "desc": "Train live status kaise dekhe?", "heading": "Train Live Status Kaise Dekhe?", "content": "<p>Train No dalo, Date select karo, Live dekho.</p><h3>Late Ho To:</h3><p>1-2 ghante late normal hai<br>3+ ghante late to TDR se Refund</p>"}
    }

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
def esc(s):
    if s is None:
        return ""
    return str(s).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace('"',"&quot;")
def seo_page(st, pages, slug):
    p = pages[slug]
    links = ""
    for s, d in pages.items():
        links += f'<a href="/{s}">{d["heading"]}</a><br>'
    return f'''<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{p["title"]}</title><meta name="description" content="{p["desc"]}"></head><body style="font-family:sans-serif;background:#f1f3f4;margin:0;padding:0;"><div style="background:linear-gradient(90deg,#1a73e8,#6a11cb,#ff4081);color:white;padding:20px;text-align:center;"><h1 style="margin:0;">🚆 {st["site_name"]}</h1><a href="/" style="color:white;">🏠 Home</a></div><div style="max-width:620px;margin:auto;padding:16px;"><div style="background:white;padding:20px;border-radius:16px;"><h1>{p["heading"]}</h1>{p["content"]}<br><a href="/" style="background:linear-gradient(90deg,#1a73e8,#6a11cb);color:white;padding:12px 20px;border-radius:10px;text-decoration:none;display:inline-block;margin-top:10px;">🚆 {st["site_name"]} - Free Use Karo ➡️</a><br><br><h3>🔗 Aur Padho:</h3><p>{links}</p></div></div><footer style="background:#0f172a;color:#cbd5e1;padding:20px;text-align:center;font-size:12px;">© 2026 {st["site_name"]} • Made by {st["owner"]}<br><a href="/" style="color:#60a5fa;">Home</a> | <a href="mailto:{st["email"]}" style="color:#60a5fa;">Contact</a></footer></body></html>'''

class Tatkal(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        q = parse_qs(parsed.query)
        st = load_json(SETTINGS_FILE, default_settings())
        pages = load_json(PAGES_FILE, default_pages())
        trains = load_json(TRAINS_FILE, default_trains())
        passengers = load_json(DATA_FILE, [])
        # ---- ADMIN ----
        if path == "/admin":
            key = q.get('key',[''])[0]
            if key != ADMIN_KEY:
                html = f'''<html><body style="font-family:sans-serif;text-align:center;padding:40px;"><h1>🔐 Admin Login</h1><form><input name="key" placeholder="Admin Password" type="password" style="padding:12px;width:80%;border-radius:10px;"><br><br><button style="background:#1a73e8;color:white;padding:12px 30px;border:none;border-radius:10px;">Login</button></form><p>Password: RD123</p></body></html>'''
                self.send_response(200); self.send_header('Content-type','text/html; charset=utf-8'); self.end_headers(); self.wfile.write(html.encode('utf-8')); return
            tab = q.get('tab',['dashboard'])[0]
            # NAV
            nav = f'''<div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:12px;"><a href="/admin?key={ADMIN_KEY}&tab=dashboard" style="background:{'#1a73e8' if tab=='dashboard' else '#eee'};color:{'white' if tab=='dashboard' else 'black'};padding:10px 14px;border-radius:10px;text-decoration:none;">🏠 Dashboard</a><a href="/admin?key={ADMIN_KEY}&tab=pages" style="background:{'#1a73e8' if tab=='pages' else '#eee'};color:{'white' if tab=='pages' else 'black'};padding:10px 14px;border-radius:10px;text-decoration:none;">📄 Pages</a><a href="/admin?key={ADMIN_KEY}&tab=trains" style="background:{'#1a73e8' if tab=='trains' else '#eee'};color:{'white' if tab=='trains' else 'black'};padding:10px 14px;border-radius:10px;text-decoration:none;">🚆 Trains</a><a href="/admin?key={ADMIN_KEY}&tab=settings" style="background:{'#1a73e8' if tab=='settings' else '#eee'};color:{'white' if tab=='settings' else 'black'};padding:10px 14px;border-radius:10px;text-decoration:none;">⚙️ Settings</a><a href="/admin?key={ADMIN_KEY}&tab=passengers" style="background:{'#1a73e8' if tab=='passengers' else '#eee'};color:{'white' if tab=='passengers' else 'black'};padding:10px 14px;border-radius:10px;text-decoration:none;">👤 Passengers</a></div>'''
            body = ""
            if tab == "dashboard":
                body = f'''<div style="background:linear-gradient(90deg,#1a73e8,#6a11cb);color:white;padding:20px;border-radius:16px;"><h2 style="margin:0;">Namaste RD! 👋</h2><p>Site: {st["site_name"]} | Pages: {len(pages)} | Trains: {len(trains)} | Passengers Saved: {len(passengers)}</p></div><br><div style="display:flex;gap:10px;flex-wrap:wrap;"><a href="/admin?key={ADMIN_KEY}&tab=pages" style="background:white;padding:16px;border-radius:14px;flex:1;min-width:140px;text-decoration:none;color:black;"><b>📄 Pages</b><br><span style="font-size:12px;">Guide Add / Edit / Delete</span></a><a href="/admin?key={ADMIN_KEY}&tab=trains" style="background:white;padding:16px;border-radius:14px;flex:1;min-width:140px;text-decoration:none;color:black;"><b>🚆 Trains</b><br><span style="font-size:12px;">Train Add / Edit / Delete</span></a><a href="/admin?key={ADMIN_KEY}&tab=settings" style="background:white;padding:16px;border-radius:14px;flex:1;min-width:140px;text-decoration:none;color:black;"><b>⚙️ Settings</b><br><span style="font-size:12px;">Name, Email, Fare, Footer</span></a></div><br><div style="background:white;padding:16px;border-radius:14px;"><h3>🚀 Quick Actions</h3><p>• Naya Blog likhna hai? <a href="/admin?key={ADMIN_KEY}&tab=pages">Pages → Naya Page</a><br>• Nayi Train jodni hai? <a href="/admin?key={ADMIN_KEY}&tab=trains">Trains → Nayi Train</a><br>• Fare badalna hai? <a href="/admin?key={ADMIN_KEY}&tab=settings">Settings → Fare</a></p></div>'''
            elif tab == "pages":
                edit_slug = q.get('edit',[''])[0]
                ed = pages.get(edit_slug, {"title":"","desc":"","heading":"","content":""}) if edit_slug else {"title":"","desc":"","heading":"","content":""}
                rows = ""
                for s, d in pages.items():
                    rows += f'<div style="background:white;padding:14px;border-radius:12px;margin-bottom:10px;display:flex;justify-content:space-between;align-items:center;"><div><b>{esc(d["heading"])}</b><br><span style="font-size:12px;color:grey;">/{s}</span></div><div><a href="/admin?key={ADMIN_KEY}&tab=pages&edit={s}" style="background:#1a73e8;color:white;padding:8px 12px;border-radius:8px;text-decoration:none;">✏️ Edit</a> <a href="/admin-del?key={ADMIN_KEY}&type=page&slug={s}" onclick="return confirm(\'Delete?\')" style="background:#ff4757;color:white;padding:8px 12px;border-radius:8px;text-decoration:none;">🗑️</a></div></div>'
                body = f'''<div style="background:white;padding:16px;border-radius:16px;"><h3>{'✏️ Edit Page' if edit_slug else '➕ Naya Page / Blog'}</h3><form method="POST" action="/admin-save-page"><input type="hidden" name="key" value="{ADMIN_KEY}"><label>URL Slug (english, bina space): Ex: tatkal-refund</label><br><input name="slug" value="{esc(edit_slug)}" placeholder="tatkal-refund" required style="padding:11px;width:95%;border-radius:10px;border:1px solid #ddd;margin:6px 0;"><br><label>Heading:</label><br><input name="heading" value="{esc(ed['heading'])}" placeholder="Tatkal Refund Kaise Milega?" required style="padding:11px;width:95%;border-radius:10px;border:1px solid #ddd;margin:6px 0;"><br><label>SEO Title:</label><br><input name="title" value="{esc(ed['title'])}" placeholder="Tatkal Refund..." style="padding:11px;width:95%;border-radius:10px;border:1px solid #ddd;margin:6px 0;"><br><label>SEO Description:</label><br><input name="desc" value="{esc(ed['desc'])}" placeholder="Tatkal refund ka rule..." style="padding:11px;width:95%;border-radius:10px;border:1px solid #ddd;margin:6px 0;"><br><label>Content ( &lt;h3&gt; &lt;p&gt; &lt;b&gt; use karo):</label><br><textarea name="content" rows="12" required style="padding:11px;width:95%;border-radius:10px;border:1px solid #ddd;">{esc(ed['content'])}</textarea><br><button style="background:linear-gradient(90deg,#1a73e8,#6a11cb);color:white;padding:14px 30px;border:none;border-radius:10px;font-weight:bold;width:100%;">💾 SAVE PAGE</button></form></div><h3>📄 Sab Pages ({len(pages)})</h3>{rows}'''
            elif tab == "trains":
                edit_no = q.get('edit',[''])[0]
                ed = None
                for t in trains:
                    if t["no"] == edit_no:
                        ed = t
                        break
                if not ed:
                    ed = {"no":"","name":"","from":"","to":"","dep":"","arr":"","dist":"","stops":[]}
                stops_str = ", ".join(ed["stops"]) if isinstance(ed.get("stops"), list) else str(ed.get("stops",""))
                rows = ""
                for t in trains:
                    rows += f'<div style="background:white;padding:12px;border-radius:12px;margin-bottom:8px;display:flex;justify-content:space-between;align-items:center;"><div><b>{t["no"]} - {esc(t["name"])}</b><br><span style="font-size:12px;color:grey;">{esc(t["from"])} ({t["dep"]}) ➡️ {esc(t["to"])} ({t["arr"]}) | {t["dist"]} KM</span></div><div><a href="/admin?key={ADMIN_KEY}&tab=trains&edit={t["no"]}" style="background:#1a73e8;color:white;padding:8px 12px;border-radius:8px;text-decoration:none;">✏️</a> <a href="/admin-del?key={ADMIN_KEY}&type=train&slug={t["no"]}" onclick="return confirm(\'Delete?\')" style="background:#ff4757;color:white;padding:8px 12px;border-radius:8px;text-decoration:none;">🗑️</a></div></div>'
                body = f'''<div style="background:white;padding:16px;border-radius:16px;"><h3>{'✏️ Edit Train' if edit_no else '➕ Nayi Train Add Karo'}</h3><form method="POST" action="/admin-save-train"><input type="hidden" name="key" value="{ADMIN_KEY}"><input name="no" value="{esc(ed['no'])}" placeholder="Train No - 14708" required style="padding:11px;width:45%;border-radius:10px;border:1px solid #ddd;margin:4px;"> <input name="name" value="{esc(ed['name'])}" placeholder="Train Name" required style="padding:11px;width:45%;border-radius:10px;border:1px solid #ddd;margin:4px;"><br><input name="from" value="{esc(ed['from'])}" placeholder="From - Bikaner" required style="padding:11px;width:45%;border-radius:10px;border:1px solid #ddd;margin:4px;"> <input name="to" value="{esc(ed['to'])}" placeholder="To - Jaipur" required style="padding:11px;width:45%;border-radius:10px;border:1px solid #ddd;margin:4px;"><br><input name="dep" value="{esc(ed['dep'])}" placeholder="Dep Time - 07:00" required style="padding:11px;width:30%;border-radius:10px;border:1px solid #ddd;margin:4px;"> <input name="arr" value="{esc(ed['arr'])}" placeholder="Arr Time - 13:00" required style="padding:11px;width:30%;border-radius:10px;border:1px solid #ddd;margin:4px;"> <input name="dist" value="{esc(ed['dist'])}" placeholder="Distance KM - 340" required style="padding:11px;width:30%;border-radius:10px;border:1px solid #ddd;margin:4px;"><br><label>Stops - Comma se alag likho:</label><br><input name="stops" value="{esc(stops_str)}" placeholder="Bikaner, Nagaur, Merta, Jaipur" required style="padding:11px;width:95%;border-radius:10px;border:1px solid #ddd;margin:4px;"><br><button style="background:linear-gradient(90deg,#34A853,#00b894);color:white;padding:14px 30px;border:none;border-radius:10px;font-weight:bold;width:100%;">💾 SAVE TRAIN</button></form></div><h3>🚆 Sab Trains ({len(trains)})</h3>{rows}'''
            elif tab == "settings":
                f = st["fare"]
                body = f'''<div style="background:white;padding:16px;border-radius:16px;"><h3>⚙️ Website Settings</h3><form method="POST" action="/admin-save-settings"><input type="hidden" name="key" value="{ADMIN_KEY}"><label>Site Name:</label><br><input name="site_name" value="{esc(st['site_name'])}" style="padding:11px;width:95%;border-radius:10px;border:1px solid #ddd;margin:4px;"><br><label>Tagline:</label><br><input name="tagline" value="{esc(st['tagline'])}" style="padding:11px;width:95%;border-radius:10px;border:1px solid #ddd;margin:4px;"><br><label>Email:</label><br><input name="email" value="{esc(st['email'])}" style="padding:11px;width:95%;border-radius:10px;border:1px solid #ddd;margin:4px;"><br><label>City:</label><br><input name="city" value="{esc(st['city'])}" style="padding:11px;width:95%;border-radius:10px;border:1px solid #ddd;margin:4px;"><br><label>Owner Name:</label><br><input name="owner" value="{esc(st['owner'])}" style="padding:11px;width:95%;border-radius:10px;border:1px solid #ddd;margin:4px;"><br><label>Footer Text (Rules):</label><br><textarea name="footer_text" rows="3" style="padding:11px;width:95%;border-radius:10px;border:1px solid #ddd;">{esc(st['footer_text'])}</textarea><br><label>Checklist (Home pe dikhega):</label><br><textarea name="checklist" rows="2" style="padding:11px;width:95%;border-radius:10px;border:1px solid #ddd;">{esc(st['checklist'])}</textarea><br><h3>💰 Fare - Base Rate (Tatkal auto judega)</h3><label>SL:</label> <input name="fare_SL" value="{f.get('SL',170)}" type="number" style="padding:10px;width:80px;border-radius:8px;border:1px solid #ddd;"> <label>3A:</label> <input name="fare_3A" value="{f.get('3A',450)}" type="number" style="padding:10px;width:80px;border-radius:8px;border:1px solid #ddd;"> <label>2A:</label> <input name="fare_2A" value="{f.get('2A',650)}" type="number" style="padding:10px;width:80px;border-radius:8px;border:1px solid #ddd;"><br><br><label>1A:</label> <input name="fare_1A" value="{f.get('1A',950)}" type="number" style="padding:10px;width:80px;border-radius:8px;border:1px solid #ddd;"> <label>CC:</label> <input name="fare_CC" value="{f.get('CC',400)}" type="number" style="padding:10px;width:80px;border-radius:8px;border:1px solid #ddd;"> <label>EC:</label> <input name="fare_EC" value="{f.get('EC',800)}" type="number" style="padding:10px;width:80px;border-radius:8px;border:1px solid #ddd;"><br><br><button style="background:linear-gradient(90deg,#FF9800,#ff4081);color:white;padding:14px 30px;border:none;border-radius:10px;font-weight:bold;width:100%;">💾 SAVE SETTINGS</button></form></div>'''
            elif tab == "passengers":
                rows = ""
                for i, p in enumerate(passengers):
                    rows += f'<div style="background:white;padding:12px;border-radius:12px;margin-bottom:8px;display:flex;justify-content:space-between;"><div><b>👤 {esc(p.get("name",""))}</b><br><span style="font-size:12px;color:grey;">{esc(p.get("age",""))} yrs | {esc(p.get("gender",""))} | {esc(p.get("berth",""))}</span></div><a href="/del?id={i}" style="background:#ff4757;color:white;padding:8px 12px;border-radius:8px;text-decoration:none;">🗑️</a></div>'
                if not rows:
                    rows = "<p>Abhi koi passenger save nahi hai.</p>"
                body = f'''<div style="background:white;padding:16px;border-radius:16px;"><h3>👤 Saved Passengers ({len(passengers)})</h3>{rows}</div>'''
            html = f'''<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"></head><body style="font-family:sans-serif;background:#f1f3f4;margin:0;padding:16px;"><div style="max-width:640px;margin:auto;"><h1>⚙️ Admin Panel</h1>{nav}{body}<br><a href="/" style="background:#34A853;color:white;padding:12px 20px;border-radius:10px;text-decoration:none;">🏠 Site Dekho</a></div></body></html>'''
            self.send_response(200); self.send_header('Content-type','text/html; charset=utf-8'); self.end_headers(); self.wfile.write(html.encode('utf-8')); return
        if path == "/admin-del":
            key = q.get('key',[''])[0]
            typ = q.get('type',[''])[0]
            slug = q.get('slug',[''])[0]
            if key == ADMIN_KEY:
                if typ == "page" and slug in pages:
                    del pages[slug]
                    save_json(PAGES_FILE, pages)
                    self.send_response(302); self.send_header('Location', f'/admin?key={ADMIN_KEY}&tab=pages'); self.end_headers(); return
                if typ == "train":
                    trains = [t for t in trains if str(t["no"]) != slug]
                    save_json(TRAINS_FILE, trains)
                    self.send_response(302); self.send_header('Location', f'/admin?key={ADMIN_KEY}&tab=trains'); self.end_headers(); return
            self.send_response(302); self.send_header('Location', '/admin'); self.end_headers(); return
        if path.startswith("/") and path[1:] in pages:
            html = seo_page(st, pages, path[1:])
            self.send_response(200); self.send_header('Content-type','text/html; charset=utf-8'); self.end_headers(); self.wfile.write(html.encode('utf-8')); return
        if self.path.startswith("/del"):
            q2 = parse_qs(urlparse(self.path).query)
            try:
                idx = int(q2.get('id',['0'])[0])
                if 0 <= idx < len(passengers):
                    passengers.pop(idx)
                    save_json(DATA_FILE, passengers)
            except:
                pass
            self.send_response(302); self.send_header('Location', '/'); self.end_headers(); return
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
        FARE = st["fare"]
        # fare keys may be string, ensure int
        try:
            base = int(FARE.get(cls, 170))
        except:
            base = 170
        tatkal_charge = int(base * 0.30)
        if tatkal_charge < 100:
            tatkal_charge = 100
        if tatkal_charge > 500:
            tatkal_charge = 500
        total_fare = base + tatkal_charge + 40
        p_cards = ""
        copy_text = ""
        for i, p in enumerate(passengers):
            copy_text += f"{p.get('name','')}, {p.get('age','')}, {p.get('gender','')}, {p.get('berth','')}\\n"
            p_cards += f'<div style="background:{"#2a2a2a" if dark else "white"};padding:12px;border-radius:14px;margin-bottom:10px;display:flex;justify-content:space-between;align-items:center;"><div><b>👤 {esc(p.get("name",""))}</b><br><span style="font-size:13px;color:grey;">{p.get("age","")} yrs | {esc(p.get("gender",""))} | 🛏️ {esc(p.get("berth",""))}</span></div><a href="/del?id={i}" style="background:#ff4757;color:white;padding:6px 12px;border-radius:8px;text-decoration:none;">✖</a></div>'
        if p_cards == "":
            p_cards = "<p>No passenger yet.</p>"
        t_cards = ""
        show = [t for t in trains if frm.lower() in t["from"].lower() and to.lower() in t["to"].lower()] if (frm or to) else trains[:8]
        list_days_diff = (jdate_obj.date() - now.date()).days
        for t in show:
            stt, st_bg, st_color, st_msg = seat_status(t["no"])
            if list_days_diff > 0:
                stt = "❓ CHECK ON IRCTC"
                st_bg = "#f1f3f4"
                st_color = "#5f6368"
                st_msg = "Real seat status IRCTC pe check karo."
            logo = train_logo(t["name"])
            t_cards += f'<div style="background:{"#2a2a2a" if dark else "white"};padding:14px;border-radius:14px;margin-bottom:10px;"><div style="display:flex;align-items:center;gap:10px;"><div style="background:#e8f0fe;width:48px;height:48px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:26px;flex-shrink:0;">{logo}</div><div style="flex:1;"><b>{t["no"]} - {esc(t["name"])}</b><br><span style="font-size:12px;color:grey;">📅 {jdate_show}</span></div><span style="background:#e8f5e9;color:#2e7d32;padding:4px 8px;border-radius:20px;font-size:11px;">● LIVE</span></div><div style="font-size:13px;margin-top:10px;">{esc(t["from"])} <b>{t["dep"]}</b> ➡️ {esc(t["to"])} <b>{t["arr"]}</b> | 📍 {t["dist"]} KM</div><div style="background:{st_bg};color:{st_color};padding:8px 10px;border-radius:10px;margin-top:8px;font-size:13px;"><b>{stt}</b><br><span style="font-size:12px;">{st_msg}</span></div><div style="font-size:12px;color:grey;margin-top:4px;">AC Tatkal: 10:00 | Sleeper: 11:00</div><a href="/?run={t["no"]}&jdate={jdate}" style="background:linear-gradient(90deg,#1a73e8,#6a11cb);color:white;padding:11px 16px;border-radius:10px;text-decoration:none;display:block;text-align:center;margin-top:10px;font-size:14px;font-weight:bold;">📍 Live + Book ➡️</a></div>'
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
            for t in trains:
                if str(t["no"]) == run_no:
                    found = t
                    break
            if found:
                dep_m = parse_time(found["dep"])
                arr_m = parse_time(found["arr"])
                if arr_m < dep_m:
                    arr_m += 1440
                total_travel = arr_m - dep_m
                total_hours = total_travel / 60
                avg_speed = int(int(found["dist"]) / total_hours) if total_hours > 0 else 0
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
                    km_left = int(found["dist"])
                    speed_txt = "0 km/h"
                    speed_label = "Parked"
                elif days_diff < 0:
                    status = f"✅ TRIP COMPLETED • Was on {jdate_show}"
                    pct = 100
                    cur_station = found["to"] + " (Destination)"
                    nxt = "Trip Done"
                    cur_speed = 0
                    km_done = int(found["dist"])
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
                        km_left = int(found["dist"])
                        speed_txt = "0 km/h"
                        speed_label = "Parked"
                    elif elapsed >= total_travel:
                        status = f"✅ REACHED • Arrived {found['to']}"
                        pct = 100
                        cur_station = found["to"] + " (Destination)"
                        nxt = "Trip Done"
                        cur_speed = 0
                        km_done = int(found["dist"])
                        km_left = 0
                        speed_txt = "0 km/h"
                        speed_label = "Arrived"
                    else:
                        pct = int((elapsed / total_travel) * 100)
                        stops = found["stops"] if isinstance(found["stops"], list) else [found["stops"]]
                        idx = int((pct/100)*len(stops))
                        if idx >= len(stops):
                            idx = len(stops)-1
                        cur_station = stops[idx]
                        nxt = stops[idx+1] if idx+1 < len(stops) else found["to"]
                        late = "ON TIME ✅" if pct < 80 else "MAY BE LATE ⏳"
                        status = f"🚆 RUNNING • {late} • Departed {found['dep']} from {found['from']}"
                        km_done = int((pct/100)*int(found["dist"]))
                        km_left = int(found["dist"]) - km_done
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
                run_box = f'<div style="background:linear-gradient(90deg,#e3f2fd,#f3e5f5);padding:16px;border-radius:14px;margin-top:10px;color:black;"><h3 style="margin:0;">{train_logo(found["name"])} LIVE - {found["no"]} {esc(found["name"])}</h3><p style="font-size:13px;">📅 {jdate_show}</p><p style="font-size:13px;font-weight:bold;">{status}</p><div style="background:{st2_bg};color:{st2_color};padding:8px 10px;border-radius:10px;margin-bottom:8px;font-size:13px;"><b>{st2}</b><br><span style="font-size:12px;">{st2_msg}</span></div><div style="background:#ddd;height:12px;border-radius:10px;overflow:hidden;"><div style="background:linear-gradient(90deg,#1a73e8,#ff4081);width:{pct}%;height:100%;"></div></div><p style="font-size:13px;"><b>{pct}% Done</b> | {esc(found["from"])} ➡️ {esc(found["to"])}</p><div style="background:white;padding:12px;border-radius:12px;margin:10px 0;display:flex;justify-content:space-between;text-align:center;"><div><div style="font-size:22px;">🚀</div><b style="font-size:18px;">{speed_txt}</b><br><span style="font-size:11px;color:grey;">{speed_label}</span></div><div><div style="font-size:22px;">📍</div><b style="font-size:18px;">{km_done} KM</b><br><span style="font-size:11px;color:grey;">Covered</span></div><div><div style="font-size:22px;">🎯</div><b style="font-size:18px;">{km_left} KM</b><br><span style="font-size:11px;color:grey;">Left</span></div></div><p style="font-size:12px;color:grey;">Avg: {avg_speed} km/h | Max: 130 km/h</p><p style="font-size:14px;"><b>📍 Current:</b> {cur_station}<br><b>➡️ Next:</b> {nxt}</p><a href="https://www.irctc.co.in" target="_blank" style="background:linear-gradient(90deg,#1a73e8,#6a11cb);color:white;padding:10px 16px;border-radius:10px;text-decoration:none;display:block;text-align:center;margin-top:8px;font-weight:bold;">🎫 Book on IRCTC ➡️</a><p style="font-size:11px;color:grey;">⚠️ Smart Estimate - Based on Time Table. Auto updates every 30 sec.</p><a href="/?run={run_no}&jdate={jdate}" style="background:#1a73e8;color:white;padding:8px 14px;border-radius:8px;text-decoration:none;display:inline-block;">🔄 Refresh</a></div>'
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
        guides_links = ""
        for s, d in pages.items():
            guides_links += f'<a href="/{s}">👉 {esc(d["heading"])}</a><br>'
        footer = f'''
        <footer style="background:#0f172a;color:#cbd5e1;margin:20px -14px 0 -14px;padding:28px 20px 18px 20px;">
        <div style="max-width:620px;margin:auto;">
        <div style="display:flex;flex-wrap:wrap;gap:20px;justify-content:space-between;">
        <div style="flex:1;min-width:160px;"><b style="color:white;font-size:15px;">🚆 {esc(st["site_name"])}</b><p style="font-size:12px;line-height:1.6;margin:8px 0 0 0;">Fast & easy Tatkal booking helper. Not an official IRCTC app.</p></div>
        <div style="flex:1;min-width:120px;"><b style="color:white;font-size:13px;">Quick Links</b><p style="font-size:12px;line-height:1.9;margin:8px 0 0 0;"><a href="/" style="color:#cbd5e1;text-decoration:none;">Home</a><br><a href="https://www.irctc.co.in" target="_blank" style="color:#cbd5e1;text-decoration:none;">IRCTC Official</a><br><a href="https://enquiry.indianrail.gov.in/ntes/" target="_blank" style="color:#cbd5e1;text-decoration:none;">NTES Live</a></p></div>
        <div style="flex:1;min-width:160px;"><b style="color:white;font-size:13px;">Contact Us</b><p style="font-size:12px;line-height:1.9;margin:8px 0 0 0;">{esc(st["owner"])}<br><a href="mailto:{esc(st["email"])}" style="color:#60a5fa;text-decoration:none;">{esc(st["email"])}</a><br>{esc(st["city"])}</p></div>
        </div>
        <hr style="border:0;border-top:1px solid #1e293b;margin:20px 0 12px 0;">
        <p style="font-size:11px;line-height:1.6;color:#94a3b8;margin:0;">{esc(st["footer_text"])}</p>
        <p style="text-align:center;font-size:11px;color:#64748b;margin:14px 0 0 0;">© 2026 {esc(st["site_name"])} • Made by {esc(st["owner"])} • All Rights Reserved</p>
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
        h = f'''<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{esc(st["site_name"])} - Tatkal Ticket, PNR, Live Status</title><meta name="description" content="Tatkal Ticket Kaise Book Kare? PNR Status, Live Train Status, Tatkal Time, Fare Calculator - Sab ek jagah free me.">
        <style>body{{font-family:sans-serif;background:{bg};color:{tc};margin:0;padding:0;padding-bottom:70px;}} .wrap{{max-width:620px;margin:auto;padding:14px;}} .card{{background:{card_bg};padding:16px;border-radius:16px;margin-bottom:12px;box-shadow:0 4px 15px rgba(0,0,0,0.08);}} input,select{{padding:11px;width:95%;border-radius:10px;border:1px solid #ddd;margin-bottom:8px;font-size:14px;}} button{{background:linear-gradient(90deg,#1a73e8,#6a11cb);color:white;border:none;padding:11px 20px;border-radius:10px;font-weight:bold;}}</style>
        <script>function copyP(){{var t=document.getElementById("copyTxt").innerText; navigator.clipboard.writeText(t); alert("✅ Copied!");}} setTimeout(function(){{location.reload();}}, 30000); function show(id){{document.querySelectorAll('.sec').forEach(e=>e.style.display='none'); document.getElementById(id).style.display='block'; window.scrollTo(0,0);}}</script>
        </head><body><div style="background:linear-gradient(90deg,#1a73e8,#6a11cb,#ff4081);color:white;padding:22px 15px;text-align:center;"><div style="display:flex;justify-content:space-between;max-width:620px;margin:auto;"><b>🚆 Tatkal PRO</b><a href="{dark_link}" style="color:white;text-decoration:none;">{dark_txt}</a></div><div style="background:white;width:64px;height:64px;border-radius:50%;margin:12px auto 0 auto;display:flex;align-items:center;justify-content:center;font-size:34px;">🚆</div><h1 style="margin:10px 0 5px;">{esc(st["site_name"])}</h1><p style="margin:0;opacity:0.9;">{esc(st["tagline"])}</p><div style="background:rgba(255,255,255,0.2);display:inline-block;padding:6px 14px;border-radius:20px;margin-top:10px;font-size:13px;">🕐 IST: {ist_show} • 📅 {ist_date_show}</div></div>
        <div class="wrap">
        <div id="home" class="sec" style="display:{home_style};">
        <div style="background:linear-gradient(90deg,#fff3cd,#ffe0b2);color:black;padding:16px;border-radius:16px;text-align:center;margin-bottom:12px;"><h2 style="margin:0;">⏰ Tatkal Countdown</h2><p><b>📅 Journey:</b> {jdate_show}</p><p><b>🔵 AC Tatkal (10:00):</b> {fmt(ac_time)}</p><p><b>🟢 Sleeper Tatkal (11:00):</b> {fmt(sl_time)}</p></div>
        <div class="card"><h3>🚆 Train Search + 📅 Date</h3><form method="GET"><input name="from" placeholder="From? Ex: Bikaner" value="{esc(frm)}"><input name="to" placeholder="To? Ex: Jaipur" value="{esc(to)}"><label style="font-size:13px;">📅 Journey Date:</label><input type="date" name="jdate" value="{jdate}"><button>🔍 Search</button></form></div>
        <div>{t_cards}</div>
        <div class="card"><h3>👤 Add Passenger</h3><form method="POST" action="/add"><input name="name" placeholder="Full Name as per ID" required><input name="age" placeholder="Age" type="number" required><select name="gender"><option>Male</option><option>Female</option><option>Other</option></select><select name="berth"><option>Lower</option><option>Middle</option><option>Upper</option><option>Side Lower</option><option>Side Upper</option><option>No Preference</option></select><button>➕ Add Passenger</button></form></div>
        <div class="card"><h3>📋 Saved Passengers ({len(passengers)})</h3><div id="copyTxt" style="display:none;">{copy_text}</div>{p_cards}<button onclick="copyP()" style="background:linear-gradient(90deg,#34A853,#00b894);">📋 Copy All</button></div>
        <div class="card"><h3>📚 Tatkal Guides - Free Padho</h3><p style="font-size:13px;line-height:2;">{guides_links}</p></div>
        </div>
        <div id="pnrsec" class="sec" style="display:{pnr_style};"><div class="card"><h3>🎫 PNR Status</h3><form method="GET"><input name="pnr" placeholder="10 digit PNR" value="{pnr}" maxlength="10"><button style="background:#FF9800;">Check PNR</button></form>{pnr_box}</div></div>
        <div id="faresec" class="sec" style="display:none;"><div class="card"><h3>💰 Tatkal Fare Calculator</h3><form method="GET"><input name="dist" placeholder="Distance KM - Ex: 340" value="{dist}"><select name="cls"><option value="SL" {"selected" if cls=="SL" else ""}>Sleeper (SL)</option><option value="3A" {"selected" if cls=="3A" else ""}>3AC (3A)</option><option value="2A" {"selected" if cls=="2A" else ""}>2AC (2A)</option><option value="1A" {"selected" if cls=="1A" else ""}>1AC (1A)</option><option value="CC" {"selected" if cls=="CC" else ""}>Chair Car (CC)</option><option value="EC" {"selected" if cls=="EC" else ""}>Executive (EC)</option></select><button>💰 Get Fare</button></form><div style="background:#e8f5e9;padding:14px;border-radius:12px;margin-top:10px;color:#2e7d32;"><b>Distance:</b> {d_int} KM | <b>Class:</b> {cls}<br><b>Base:</b> ₹{base} + <b>Tatkal:</b> ₹{tatkal_charge} + <b>GST:</b> ₹40<br><h3 style="margin:5px 0 0;">Total: ₹{total_fare} (Approx)</h3></div></div></div>
        <div id="runsec" class="sec" style="display:{run_style};"><div class="card"><h3>📍 Live Running Status</h3><p style="font-size:13px;">Enter Train No, see live location in this app!</p><form method="GET"><input name="run" placeholder="Train No - Ex: 14708" value="{run_no}"><label style="font-size:13px;">📅 Journey Date:</label><input type="date" name="jdate" value="{jdate}"><button style="background:#FF9800;">📍 Check Live</button></form>{run_box}<p style="font-size:12px;color:grey;">Try: 14708, 12015, 12953</p></div></div>
        <div class="card"><h3>✅ Tatkal Checklist</h3><p>{esc(st["checklist"])}</p></div>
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
        if self.path == "/admin-save-page":
            key = d.get('key',[''])[0]
            if key == ADMIN_KEY:
                slug = d.get('slug',[''])[0].strip().lower().replace(" ","-")
                slug = re.sub(r'[^a-z0-9-]', '', slug)
                pages = load_json(PAGES_FILE, default_pages())
                pages[slug] = {"title": d.get('title',[''])[0] or d.get('heading',[''])[0], "desc": d.get('desc',[''])[0], "heading": d.get('heading',[''])[0], "content": d.get('content',[''])[0]}
                save_json(PAGES_FILE, pages)
                self.send_response(302); self.send_header('Location', f'/admin?key={ADMIN_KEY}&tab=pages'); self.end_headers(); return
        if self.path == "/admin-save-train":
            key = d.get('key',[''])[0]
            if key == ADMIN_KEY:
                trains = load_json(TRAINS_FILE, default_trains())
                no = d.get('no',[''])[0].strip()
                stops = [s.strip() for s in d.get('stops',[''])[0].split(",") if s.strip()]
                new_t = {"no": no, "name": d.get('name',[''])[0], "from": d.get('from',[''])[0], "to": d.get('to',[''])[0], "dep": d.get('dep',[''])[0], "arr": d.get('arr',[''])[0], "dist": d.get('dist',[''])[0], "stops": stops}
                trains = [t for t in trains if str(t["no"]) != no]
                trains.append(new_t)
                save_json(TRAINS_FILE, trains)
                self.send_response(302); self.send_header('Location', f'/admin?key={ADMIN_KEY}&tab=trains'); self.end_headers(); return
        if self.path == "/admin-save-settings":
            key = d.get('key',[''])[0]
            if key == ADMIN_KEY:
                st = load_json(SETTINGS_FILE, default_settings())
                st["site_name"] = d.get('site_name',[''])[0]
                st["tagline"] = d.get('tagline',[''])[0]
                st["email"] = d.get('email',[''])[0]
                st["city"] = d.get('city',[''])[0]
                st["owner"] = d.get('owner',[''])[0]
                st["footer_text"] = d.get('footer_text',[''])[0]
                st["checklist"] = d.get('checklist',[''])[0]
                st["fare"] = {"SL": d.get('fare_SL',['170'])[0], "3A": d.get('fare_3A',['450'])[0], "2A": d.get('fare_2A',['650'])[0], "1A": d.get('fare_1A',['950'])[0], "CC": d.get('fare_CC',['400'])[0], "EC": d.get('fare_EC',['800'])[0]}
                save_json(SETTINGS_FILE, st)
                self.send_response(302); self.send_header('Location', f'/admin?key={ADMIN_KEY}&tab=settings'); self.end_headers(); return
        if self.path == "/add":
            ps = load_json(DATA_FILE, [])
            ps.append({"name": d.get('name',[''])[0], "age": d.get('age',[''])[0], "gender": d.get('gender',['Male'])[0], "berth": d.get('berth',['Lower'])[0]})
            save_json(DATA_FILE, ps)
        self.send_response(302)
        self.send_header('Location', '/')
        self.end_headers()
        return
    def log_message(self, format, *args):
        return
PORT = int(os.environ.get("PORT", 8080))
print("Tatkal PRO chal raha hai")
HTTPServer(('0.0.0.0', PORT), Tatkal).serve_forever()
