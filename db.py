import json, os
from datetime import datetime

CFG_FILE = "server_cfg.json"
LOG_FILE = "ticket_logs.json"

def load_json(path):
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}

def save_json(path, data):
    json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

def get_cfg(gid):
    default = {
        "support_role": "", "category_id": "", "log_channel": "",
        "welcome_msg": "مرحباً {user}، اخترت قسم: **{type}**\nيرجى كتابة مشكلتك وسيتواصل معك فريق الدعم.",
        "opt1_name": "دعم فني", "opt1_on": True,
        "opt2_name": "شكاوى", "opt2_on": True,
        "opt3_name": "استفسار", "opt3_on": True,
        "opt4_name": "شراء / متجر", "opt4_on": True,
        "opt5_name": "إدارة عليا", "opt5_on": True
    }
    saved = load_json(CFG_FILE).get(str(gid), {})
    default.update(saved)
    return default

def set_cfg(gid, cfg):
    data = load_json(CFG_FILE)
    data[str(gid)] = cfg
    save_json(CFG_FILE, data)

def add_log(gid, t_name, opener, closer, text):
    data = load_json(LOG_FILE)
    data.setdefault(str(gid), []).insert(0, {
        "ticket": t_name, "opener": opener, "closer": closer,
        "time": datetime.now().strftime("%Y-%m-%d %H:%M"), "transcript": text
    })
    save_json(LOG_FILE, data)

def get_logs(gid):
    return load_json(LOG_FILE).get(str(gid), [])
