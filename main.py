import os, threading, asyncio, discord
from flask import Flask, request, render_template_string
from bot_core import bot, MultiPanelView
from db import get_cfg, set_cfg, get_logs
from templates import STYLE, DASH_PAGE

TOKEN = os.environ.get("TOKEN") or (open("token.txt").read().strip() if os.path.exists("token.txt") else "")
bot.load_extension("extra_cmds")
app = Flask(__name__)

async def send_panel_task(ch, title, desc, color, cfg):
    em = discord.Embed(title=title, description=desc, color=color)
    view = MultiPanelView()
    view.btn1.label = cfg["opt1_name"]
    view.btn2.label = cfg["opt2_name"]
    view.btn3.label = cfg["opt3_name"]
    view.btn4.label = cfg["opt4_name"]
    view.btn5.label = cfg["opt5_name"]
    await ch.send(embed=em, view=view)

@app.route("/")
def index():
    html = STYLE + '<div class="nav"><b>🎫 Ticket V2 Dashboard - اختر السيرفر</b></div>'
    for g in bot.guilds:
        html += f'<div class="card" style="display:flex;justify-content:space-between;align-items:center"><b>{g.name}</b><a href="/dash/{g.id}" class="btn btn-green">إدارة</a></div>'
    return html

@app.route("/dash/<gid>", methods=["GET", "POST"])
def dash(gid):
    guild = bot.get_guild(int(gid))
    if not guild: return "السيرفر غير موجود"
    cfg = get_cfg(gid)
    msg = None
    if request.method == "POST":
        act = request.form.get("action")
        cfg["support_role"] = request.form.get("support_role")
        cfg["category_id"] = request.form.get("category_id")
        cfg["log_channel"] = request.form.get("log_channel")
        cfg["welcome_msg"] = request.form.get("welcome_msg")
        for i in range(1, 6):
            cfg[f"opt{i}_name"] = request.form.get(f"opt{i}_name") or f"قسم {i}"
            cfg[f"opt{i}_on"] = f"opt{i}_on" in request.form
        set_cfg(gid, cfg)
        if act == "save":
            msg = "تم حفظ الإعدادات وتحديث الأسماء والخيارات الخمسة بنجاح!"
        elif act == "panel":
            ch = guild.get_channel(int(request.form.get("panel_channel")))
            col = int(request.form.get("color").replace("#", ""), 16)
            asyncio.run_coroutine_threadsafe(
                send_panel_task(ch, request.form.get("title"), request.form.get("desc"), col, cfg),
                bot.loop
            )
            msg = f"تم حفظ الأسماء وإرسال البانل بالخيارات الخمسة إلى #{ch.name}!"
    return render_template_string(DASH_PAGE, guild=guild, cfg=cfg, logs=get_logs(gid), msg=msg)

port = int(os.environ.get("PORT", 5000))
threading.Thread(target=lambda: app.run(host="0.0.0.0", port=port, use_reloader=False), daemon=True).start()
bot.run(TOKEN)
