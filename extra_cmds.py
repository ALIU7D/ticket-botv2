import discord, random, re, asyncio
from discord.ext import commands
from datetime import datetime, timedelta

def parse_dur(s):
    m = re.match(r"^(\d+)([smhd])$", s.lower())
    if not m: return None
    v, u = int(m.group(1)), m.group(2)
    return {"s": timedelta(seconds=v), "m": timedelta(minutes=v), "h": timedelta(hours=v), "d": timedelta(days=v)}[u]

class GiveawayView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.users = set()

    @discord.ui.button(label="مشاركة (0)", style=discord.ButtonStyle.success, emoji="🎉", custom_id="gw_join_btn")
    async def join(self, button, interaction):
        if interaction.user.id in self.users:
            self.users.remove(interaction.user.id)
            msg = "❌ تم إلغاء مشاركتك في القيف أواي."
        else:
            self.users.add(interaction.user.id)
            msg = "✅ تم تسجيل مشاركتك في القيف أواي!"
        button.label = f"مشاركة ({len(self.users)})"
        await interaction.response.edit_message(view=self)
        await interaction.followup.send(msg, ephemeral=True)

class ExtraCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @discord.slash_command(name="massage", description="يرسل رسالة عبر البوت")
    async def massage(self, ctx, text: discord.Option(str, "اكتب رسالتك هنا")):
        await ctx.send(text)
        await ctx.respond("تم الإرسال!", ephemeral=True)

    @discord.slash_command(name="lock", description="قفل القناة الحالية")
    @discord.default_permissions(manage_channels=True)
    async def lock(self, ctx):
        await ctx.channel.set_permissions(ctx.guild.default_role, send_messages=False)
        await ctx.respond(f"🔒 تم قفل القناة {ctx.channel.mention}.")

    @discord.slash_command(name="unlock", description="فتح القناة الحالية")
    @discord.default_permissions(manage_channels=True)
    async def unlock(self, ctx):
        await ctx.channel.set_permissions(ctx.guild.default_role, send_messages=True)
        await ctx.respond(f"🔓 تم فتح القناة {ctx.channel.mention}.")

    @discord.slash_command(name="giveaway", description="بدء قيف أواي جديد")
    @discord.default_permissions(manage_guild=True)
    async def giveaway(
        self, ctx,
        prize: discord.Option(str, "الجائزة"),
        time: discord.Option(str, "المدة (مثال: 30s, 10m, 1h, 1d)"),
        winners: discord.Option(int, "عدد الفائزين", min_value=1, max_value=20)
    ):
        delta = parse_dur(time)
        if not delta:
            return await ctx.respond("❌ صيغة المدة غير صحيحة! استخدم مثل: `30s` أو `10m` أو `1h` أو `1d`.", ephemeral=True)
        
        end_ts = int((datetime.now() + delta).timestamp())
        em = discord.Embed(
            title=f"🎉 قيف أواي: {prize}",
            description=f"اضغط على الزر بالأسفل للمشاركة!\n\n🏆 **عدد الفائزين:** {winners}\n⏰ **ينتهي:** <t:{end_ts}:R>\n👑 **بواسطة:** {ctx.author.mention}",
            color=discord.Color.gold()
        )
        view = GiveawayView()
        await ctx.respond("✅ تم بدء القيف أواي!", ephemeral=True)
        gw_msg = await ctx.channel.send(embed=em, view=view)

        await asyncio.sleep(delta.total_seconds())
        
        view.join.disabled = True
        if not view.users:
            end_em = discord.Embed(title=f"🎉 انتهى القيف أواي: {prize}", description="❌ لم يشارك أحد في القيف أواي!", color=discord.Color.red())
            return await gw_msg.edit(embed=end_em, view=view)

        win_ids = random.sample(list(view.users), min(winners, len(view.users)))
        mentions = ", ".join([f"<@{uid}>" for uid in win_ids])
        end_em = discord.Embed(title=f"🎉 انتهى القيف أواي: {prize}", description=f"🏆 **الفائزون:** {mentions}\n👑 **بواسطة:** {ctx.author.mention}", color=discord.Color.green())
        await gw_msg.edit(embed=end_em, view=view)
        await ctx.channel.send(f"🎊 مبروك {mentions}! فزتم بـ **{prize}**!")

    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot or not message.guild or message.reference is not None:
            return
        txt = message.content.strip()
        if txt == "ق" and message.author.guild_permissions.manage_channels:
            await message.channel.set_permissions(message.guild.default_role, send_messages=False)
            await message.channel.send(f"🔒 تم قفل القناة {message.channel.mention}.")
        elif txt == "ف" and message.author.guild_permissions.manage_channels:
            await message.channel.set_permissions(message.guild.default_role, send_messages=True)
            await message.channel.send(f"🔓 تم فتح القناة {message.channel.mention}.")

def setup(bot):
    bot.add_cog(ExtraCog(bot))
