STYLE = """
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{background:#111214;color:#f2f3f5;font-family:system-ui,sans-serif;margin:0;padding:15px;direction:rtl}
.nav{background:#1e1f22;padding:15px;border-radius:12px;display:flex;justify-content:space-between;align-items:center;margin-bottom:15px;border:1px solid #2b2d31}
.card{background:#1e1f22;padding:18px;border-radius:12px;margin-bottom:15px;border:1px solid #2b2d31}
input[type=text],select,textarea{width:100%;padding:11px;margin:6px 0 12px;background:#111214;color:#fff;border:1px solid #313338;border-radius:8px;box-sizing:border-box}
.btn{background:#5865F2;color:#fff;padding:12px 20px;border:none;border-radius:8px;cursor:pointer;font-weight:bold;text-decoration:none;display:inline-block}
.btn-green{background:#23a55a}
.opt-row{background:#111214;padding:12px;border-radius:8px;margin-bottom:10px;border:1px solid #2b2d31}
.chk{display:flex;align-items:center;gap:8px;font-weight:bold;color:#23a55a;cursor:pointer}
pre{background:#0b0c0e;padding:10px;border-radius:6px;overflow-x:auto;font-size:12px;color:#b5bac1;direction:ltr;text-align:left}
</style>
"""

DASH_PAGE = STYLE + """
<div class="nav">
  <b>🎫 لوحة تحكم: {{ guild.name }}</b>
  <a href="/" class="btn" style="padding:6px 12px;font-size:13px">السيرفرات</a>
</div>

{% if msg %}<div class="card" style="background:#143823;border-color:#23a55a">✅ {{ msg }}</div>{% endif %}

<form method="POST">
<div class="card">
  <h3>⚙️ 1. الرولات واللوق</h3>
  <label>رتبة الإدارة:</label>
  <select name="support_role">
    <option value="">-- اختر الرتبة --</option>
    {% for r in guild.roles if not r.is_default() %}
    <option value="{{ r.id }}" {% if cfg.support_role == r.id|string %}selected{% endif %}>{{ r.name }}</option>
    {% endfor %}
  </select>

  <label>قسم التكتات (Category):</label>
  <select name="category_id">
    <option value="">-- بدون قسم --</option>
    {% for c in guild.categories %}
    <option value="{{ c.id }}" {% if cfg.category_id == c.id|string %}selected{% endif %}>{{ c.name }}</option>
    {% endfor %}
  </select>

  <label>روم لوق التكتات (Logs):</label>
  <select name="log_channel">
    <option value="">-- اختر روم اللوق --</option>
    {% for ch in guild.text_channels %}
    <option value="{{ ch.id }}" {% if cfg.log_channel == ch.id|string %}selected{% endif %}>#{{ ch.name }}</option>
    {% endfor %}
  </select>

  <label>رسالة الترحيب ({user} للعضو، {type} للقسم):</label>
  <textarea name="welcome_msg" rows="2">{{ cfg.welcome_msg }}</textarea>
</div>

<div class="card">
  <h3>🎛️ 2. خيارات البانل (5 خيارات قابلة للتعديل والإغلاق)</h3>
  
  <div class="opt-row"><label class="chk"><input type="checkbox" name="opt1_on" {% if cfg.opt1_on %}checked{% endif %}> تفعيل الخيار 1 (1️⃣)</label><input type="text" name="opt1_name" value="{{ cfg.opt1_name }}"></div>
  <div class="opt-row"><label class="chk"><input type="checkbox" name="opt2_on" {% if cfg.opt2_on %}checked{% endif %}> تفعيل الخيار 2 (2️⃣)</label><input type="text" name="opt2_name" value="{{ cfg.opt2_name }}"></div>
  <div class="opt-row"><label class="chk"><input type="checkbox" name="opt3_on" {% if cfg.opt3_on %}checked{% endif %}> تفعيل الخيار 3 (3️⃣)</label><input type="text" name="opt3_name" value="{{ cfg.opt3_name }}"></div>
  <div class="opt-row"><label class="chk"><input type="checkbox" name="opt4_on" {% if cfg.opt4_on %}checked{% endif %}> تفعيل الخيار 4 (4️⃣)</label><input type="text" name="opt4_name" value="{{ cfg.opt4_name }}"></div>
  <div class="opt-row"><label class="chk"><input type="checkbox" name="opt5_on" {% if cfg.opt5_on %}checked{% endif %}> تفعيل الخيار 5 (5️⃣)</label><input type="text" name="opt5_name" value="{{ cfg.opt5_name }}"></div>

  <button name="action" value="save" class="btn btn-green">💾 حفظ الإعدادات والخيارات</button>
</div>

<div class="card">
  <h3>🎨 3. إرسال البانل للسيرفر</h3>
  <label>اختر الروم:</label>
  <select name="panel_channel">
    {% for ch in guild.text_channels %}
    <option value="{{ ch.id }}">#{{ ch.name }}</option>
    {% endfor %}
  </select>
  <label>عنوان الإيمبد:</label>
  <input type="text" name="title" value="🎫 مركز الدعم الفني">
  <label>وصف الإيمبد:</label>
  <textarea name="desc" rows="3">اختر القسم المناسب من الأزرار بالأسفل لفتح تذكرة:</textarea>
  <label>لون الإيمبد:</label>
  <input type="color" name="color" value="#5865F2" style="width:100px;height:40px"><br><br>
  <button name="action" value="panel" class="btn">🚀 إرسال البانل الآن</button>
</div>
</form>

<div class="card">
  <h3>📑 4. لوق التكتات المغلقة ({{ logs|length }})</h3>
  {% for log in logs %}
  <div class="opt-row">
    <b>🎫 {{ log.ticket }}</b> | فتحه: <b>{{ log.opener }}</b> | أغلقه: <b>{{ log.closer }}</b> | <small>{{ log.time }}</small>
    <details style="margin-top:6px"><summary style="color:#00a8fc;cursor:pointer">عرض المحادثة</summary><pre>{{ log.transcript }}</pre></details>
  </div>
  {% else %}<p style="color:#949ba4">لا يوجد سجلات بعد.</p>{% endfor %}
</div>
"""
