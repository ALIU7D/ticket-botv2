import discord, io, asyncio
from db import get_cfg, add_log

intents = discord.Intents.default()
intents.guilds = True
intents.members = True
intents.messages = True
intents.message_content = True

bot = discord.Bot(intents=intents)

class TicketControls(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="استلام التكت", style=discord.ButtonStyle.secondary, emoji="🙋‍♂️", custom_id="claim_tkt_v3")
    async def claim(self, button, interaction):
        await interaction.response.send_message(f"✅ تم استلام التذكرة بواسطة {interaction.user.mention}")

    @discord.ui.button(label="إغلاق وحفظ اللوق", style=discord.ButtonStyle.danger, emoji="🔒", custom_id="close_tkt_v3")
    async def close(self, button, interaction):
        await interaction.response.send_message("⏳ جاري حفظ السجل (Log) وإغلاق التكت...")
        msgs = []
        async for m in interaction.channel.history(limit=200, oldest_first=True):
            msgs.append(f"[{m.created_at.strftime('%H:%M')}] {m.author.name}: {m.content}")
        transcript = "\n".join(msgs) or "لا توجد رسائل."
        
        opener = interaction.channel.topic or "غير معروف"
        add_log(interaction.guild.id, interaction.channel.name, opener, interaction.user.name, transcript)
        
        cfg = get_cfg(interaction.guild.id)
        log_id = cfg.get("log_channel")
        if log_id:
            log_ch = interaction.guild.get_channel(int(log_id))
            if log_ch:
                f = discord.File(io.BytesIO(transcript.encode("utf-8")), filename=f"{interaction.channel.name}.txt")
                em = discord.Embed(title="📑 سجل تكت مغلق", color=discord.Color.red())
                em.add_field(name="التكت", value=interaction.channel.name)
                em.add_field(name="فتحه", value=opener)
                em.add_field(name="أغلقه", value=interaction.user.mention)
                await log_ch.send(embed=em, file=f)
        await asyncio.sleep(3)
        await interaction.channel.delete()

class MultiPanelView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    async def handle_open(self, interaction, opt_key, label_key):
        guild = interaction.guild
        cfg = get_cfg(guild.id)
        if not cfg.get(opt_key, True):
            return await interaction.response.send_message("❌ هذا القسم مغلق حالياً من قبل الإدارة!", ephemeral=True)
        
        t_type = cfg.get(label_key, "تذكرة")
        role_id = cfg.get("support_role")
        cat_id = cfg.get("category_id")
        
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(read_messages=False),
            interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True),
            guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)
        }
        if role_id:
            r = guild.get_role(int(role_id))
            if r: overwrites[r] = discord.PermissionOverwrite(read_messages=True, send_messages=True)
            
        cat = guild.get_channel(int(cat_id)) if cat_id else None
        ch = await guild.create_text_channel(f"{t_type}-{interaction.user.name}", overwrites=overwrites, category=cat, topic=interaction.user.name)
        
        msg = cfg.get("welcome_msg", "").replace("{user}", interaction.user.mention).replace("{type}", t_type)
        em = discord.Embed(title=f"🎫 قسم: {t_type}", description=msg, color=discord.Color.blurple())
        ping = f"<@&{role_id}>" if role_id else ""
        await ch.send(content=f"{interaction.user.mention} {ping}", embed=em, view=TicketControls())
        await interaction.response.send_message(f"✅ تم فتح تذكرتك في قسم **{t_type}**: {ch.mention}", ephemeral=True)

    @discord.ui.button(label="الخيار 1", style=discord.ButtonStyle.primary, emoji="1️⃣", custom_id="tkt_opt_1")
    async def btn1(self, button, interaction): await self.handle_open(interaction, "opt1_on", "opt1_name")

    @discord.ui.button(label="الخيار 2", style=discord.ButtonStyle.success, emoji="2️⃣", custom_id="tkt_opt_2")
    async def btn2(self, button, interaction): await self.handle_open(interaction, "opt2_on", "opt2_name")

    @discord.ui.button(label="الخيار 3", style=discord.ButtonStyle.secondary, emoji="3️⃣", custom_id="tkt_opt_3")
    async def btn3(self, button, interaction): await self.handle_open(interaction, "opt3_on", "opt3_name")

    @discord.ui.button(label="الخيار 4", style=discord.ButtonStyle.primary, emoji="4️⃣", custom_id="tkt_opt_4")
    async def btn4(self, button, interaction): await self.handle_open(interaction, "opt4_on", "opt4_name")

    @discord.ui.button(label="الخيار 5", style=discord.ButtonStyle.danger, emoji="5️⃣", custom_id="tkt_opt_5")
    async def btn5(self, button, interaction): await self.handle_open(interaction, "opt5_on", "opt5_name")

@bot.event
async def on_ready():
    bot.add_view(MultiPanelView())
    bot.add_view(TicketControls())
    print(f"Bot & 5-Options Panel Online: {bot.user}")
