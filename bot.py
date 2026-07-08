import re
import json
import os
import threading
import random
from datetime import datetime
from flask import Flask
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler

# ============ FLASK FOR RENDER ============
flask_app = Flask(__name__)

@flask_app.route('/')
@flask_app.route('/health')
def health():
    return "🔥 Premium Emoji Betting Bot is running!", 200

def run_flask():
    port = int(os.environ.get('PORT', 5000))
    flask_app.run(host='0.0.0.0', port=port)

# ============ CONFIG ============
BOT_TOKEN = "8987058224:AAHWui9wOyFH-y5fVFqLezuEOnw7DjR6f28"
OWNER_ID = 8471373583
ADMIN_IDS_FILE = "admins.json"

USERS_FILE = "users.json"
BANNED_FILE = "banned.json"

# ============ SIRF TERE WALE PREMIUM EMOJI IDs ============
# Jo code tune diya tha, bas wahi IDs use ki hain
P = {
    "verified": "6246537187614005254",
    "verify": "6246782404476803545",
    "verify_blue": "6010060634803148161",
    "verify_purple": "6010498532488778300",
    
    "eye": "6035338338406242050",
    "eyeball": "6035051267087143217",
    "eyes": "6035225389356290238",
    "eyes_blue": "6035081585261287115",
    
    "fire": "4956222745814762495",
    "fire_red": "4956606007221421405",
    "fire_orange": "4956429969396859866",
    "explosion": "6032673796530377389",
    
    "heart": "5783157259152397008",
    "heart_red": "5801084710343938087",
    "heart_pink": "6010280773351904888",
    "heart_blue": "5780496071645991525",
    "heart_green": "5888789252493283486",
    "heart_yellow": "5840261097719148872",
    "heart_orange": "5840263144212529797",
    "heart_purple": "5840265018655703965",
    "heart_black": "5840266939932994956",
    
    "star": "6244496562752331516",
    "star_gold": "5904618938578243567",
    "star_blue": "6010193314932855525",
    "star_glow": "6010156854955480259",
    "sparkle": "6010338729640596556",
    "sparkle_blue": "6010086134023985536",
    
    "vampire": "6034871295072539452",
    "monster": "6034962795055812935",
    "ghost": "6035070298087231243",
    "devil": "6035242444671421879",
    "demon": "6035136809950778133",
    
    "crown": "5794422335599546668",
    "crown_gold": "6089003761496232797",
    "crown_blue": "6247039939305808563",
    
    "money": "6089104607328342288",
    "money_bag": "6086730718774300509",
    "dollar": "6089140105233044310",
    "diamond": "6086778246882399112",
    
    "like": "6089313931149448495",
    "unlike": "6088789257285988672",
    "clap": "6093744967304352336",
    
    "smile": "6093864814071780526",
    "big_smile": "6093922327978840798",
    "laugh": "5782741660936966676",
    "teeth": "6035060329468137931",
    "wink": "6089024570612781324",
    "heart_eyes": "6010179687001625256",
    "kiss": "6044373012566774137",
    "cool": "6032853480782172520",
    "sad": "5780793884678296697",
    "cry": "5783024321324651865",
    "angry": "6035355642829475999",
    "think": "5782756916660802905",
    
    "flex": "6147464060305676048",
    "blue_verification": "6147524086768604985",
    "frozen": "5449449325434266744",
    "crying_face": "6273840152980755328",
    "smiley": "6276057176444246654",
    "seeing_up": "6273997026661241933",
    "teeth_smile": "6273726078649372769",
    "done_emoji": "6274007313107915274",
    "blue_badge": "5978776771623914876",
    "black_badge": "5978686323907628843",
    "busy_tag": "5852873584912896283",
    
    "instagram_emoji": "5895297528106061174",
    "telegram_emoji": "5895735846698487922",
    "whatsapp_emoji": "5895343514320899727",
    "india_emoji": "5913754823643107921",
    "dollar_emoji": "5197434882321567830",
    "top_emoji": "5463071033256848094",
    "bro_emoji": "5463256910851546817",
    "yes_emoji": "5463423955014529788",
    "lock_emoji": "5465443379917629504",
    "good_emoji": "5465465194056525619",
    
    "sigma_emoji": "6235620067942341623",
    "don_emoji": "6235717714023814969",
    "skills_emoji": "6235593671073339928",
    "heart_fire": "6147617184479711380",
    "stars_emoji": "6235403472741603087",
    "github_emoji": "5346181118884331907",
    "motion_emoji": "5971944878815317190",
    
    "bolt": "5791970059597386804",
    "zap": "6087079590377820415",
    
    "kiss_heart": "6044369013952222465",
    "cute": "6044359320211034681",
    
    "mad": "6034865170449175739",
    "angry_face": "6034855438053282213",
    
    "thinking": "5783034045130610245",
    
    "primary1": "6034945975963881533",
    "primary2": "6034845323405299835",
    "primary3": "6035169816774446606",
    "primary4": "6035085583875837709",
    "primary5": "6032965553658794901",
    "primary6": "6035158121578501544",
    "primary7": "6035208832257364215",
    "primary8": "6035067476293718178",
}

def em(name):
    """Return premium emoji HTML tag - sirf teri IDs ke saath"""
    pid = P.get(name, "6244496562752331516")  # star as default
    fallback_map = {
        "verified":"✅","verify":"✅","verify_blue":"✅","verify_purple":"✅",
        "eye":"👁️","eyeball":"👁️","eyes":"👀","eyes_blue":"👀",
        "fire":"🔥","fire_red":"🔥","fire_orange":"🔥","explosion":"💥",
        "heart":"❤️","heart_red":"❤️","heart_pink":"🩷","heart_blue":"💙",
        "heart_green":"💚","heart_yellow":"💛","heart_orange":"🧡",
        "heart_purple":"💜","heart_black":"🖤",
        "star":"⭐","star_gold":"⭐","star_blue":"⭐","star_glow":"🌟",
        "sparkle":"✨","sparkle_blue":"✨",
        "vampire":"🧛","monster":"👹","ghost":"👻","devil":"👿","demon":"😈",
        "crown":"👑","crown_gold":"👑","crown_blue":"👑",
        "money":"💰","money_bag":"💰","dollar":"💵","diamond":"💎",
        "like":"👍","unlike":"👎","clap":"👏",
        "smile":"😀","big_smile":"😀","laugh":"😂","teeth":"😁","wink":"😉",
        "heart_eyes":"😍","kiss":"😘","cool":"😎","sad":"😢","cry":"😭",
        "angry":"😡","think":"🤔",
        "flex":"💪","blue_verification":"💎","frozen":"❄️",
        "crying_face":"😭","smiley":"🙂","seeing_up":"😋",
        "teeth_smile":"😁","done_emoji":"👍",
        "blue_badge":"🟫","black_badge":"🔸","busy_tag":"🟧",
        "instagram_emoji":"🌐","telegram_emoji":"🌐","whatsapp_emoji":"🌐",
        "india_emoji":"🇮🇳","dollar_emoji":"💵","top_emoji":"🔝",
        "bro_emoji":"🤝","yes_emoji":"👌","lock_emoji":"🔒","good_emoji":"👍",
        "sigma_emoji":"🥃","don_emoji":"🍂","skills_emoji":"💀",
        "heart_fire":"❤️‍🔥","stars_emoji":"⭐","github_emoji":"📱",
        "motion_emoji":"💠","bolt":"⚡","zap":"⚡",
        "kiss_heart":"🥰","cute":"🥰","mad":"😤","angry_face":"😤",
        "thinking":"🤔",
        "primary1":"👁️","primary2":"👁️","primary3":"👁️","primary4":"👁️",
        "primary5":"👁️","primary6":"👁️","primary7":"👁️","primary8":"👁️",
    }
    fb = fallback_map.get(name, "⭐")
    return f'<tg-emoji emoji-id="{pid}">{fb}</tg-emoji>'

# ============ STYLISH TEXT ============
ST = {
    'A':'ᴀ','B':'ʙ','C':'ᴄ','D':'ᴅ','E':'ᴇ','F':'ꜰ','G':'ɢ','H':'ʜ',
    'I':'ɪ','J':'ᴊ','K':'ᴋ','L':'ʟ','M':'ᴍ','N':'ɴ','O':'ᴏ','P':'ᴘ',
    'Q':'ǫ','R':'ʀ','S':'ꜱ','T':'ᴛ','U':'ᴜ','V':'ᴠ','W':'ᴡ','X':'x',
    'Y':'ʏ','Z':'ᴢ',
    'a':'ᴀ','b':'ʙ','c':'ᴄ','d':'ᴅ','e':'ᴇ','f':'ꜰ','g':'ɢ','h':'ʜ',
    'i':'ɪ','j':'ᴊ','k':'ᴋ','l':'ʟ','m':'ᴍ','n':'ɴ','o':'ᴏ','p':'ᴘ',
    'q':'ǫ','r':'ʀ','s':'ꜱ','t':'ᴛ','u':'ᴜ','v':'ᴠ','w':'ᴡ','x':'x',
    'y':'ʏ','z':'ᴢ',
    '0':'₀','1':'₁','2':'₂','3':'₃','4':'₄','5':'₅','6':'₆',
    '7':'₇','8':'₈','9':'₉',
}

def sty(txt):
    return ''.join(ST.get(c,c) for c in txt)

# ============ BOX DRAWING ============
H = "╔══════════════════════════════════════════╗"
F = "╚══════════════════════════════════════════╝"
L = "╠══════════════════════════════════════════╣"

# ============ ADMIN MANAGEMENT ============
def get_admins():
    try:
        if os.path.exists(ADMIN_IDS_FILE):
            with open(ADMIN_IDS_FILE, 'r') as f:
                return json.load(f)
    except: pass
    return [OWNER_ID]

def save_admins(admins):
    with open(ADMIN_IDS_FILE, 'w') as f:
        json.dump(admins, f)

def is_admin(uid):
    return uid in get_admins()

def add_admin(uid):
    admins = get_admins()
    if uid not in admins:
        admins.append(uid)
        save_admins(admins)
        return True
    return False

def remove_admin(uid):
    admins = get_admins()
    if uid in admins and uid != OWNER_ID:
        admins.remove(uid)
        save_admins(admins)
        return True
    return False

# ============ DATA HANDLING ============
def load_json(f):
    try:
        if os.path.exists(f):
            with open(f,'r',encoding='utf-8') as x: return json.load(x)
    except: pass
    return {} if f==USERS_FILE else []

def save_json(f,d):
    try:
        with open(f,'w',encoding='utf-8') as x: json.dump(d,x,indent=2,ensure_ascii=False)
    except Exception as e: print(f"Error saving {f}: {e}")

def trk(u):
    uid=str(u.id); us=load_json(USERS_FILE)
    if uid not in us:
        us[uid]={"name":u.full_name,"uname":u.username,"first":datetime.now().isoformat(),"last":datetime.now().isoformat(),"dc":0,"cc":0}
    us[uid]["last"]=datetime.now().isoformat(); us[uid]["name"]=u.full_name
    save_json(USERS_FILE,us)

def up_dice(u):
    uid=str(u.id); us=load_json(USERS_FILE)
    if uid in us: us[uid]["dc"]=us[uid].get("dc",0)+1; save_json(USERS_FILE,us)

def up_coin(u):
    uid=str(u.id); us=load_json(USERS_FILE)
    if uid in us: us[uid]["cc"]=us[uid].get("cc",0)+1; save_json(USERS_FILE,us)

def is_banned(uid): return str(uid) in load_json(BANNED_FILE)

# ============ GAME STATE ============
class Game:
    def __init__(self):
        self.l=threading.Lock()
        self.nd=None; self.nc=None
    
    def roll(self):
        with self.l:
            if self.nd: r=self.nd; self.nd=None; return r
            return random.randint(1,6)
    
    def flip(self):
        with self.l:
            if self.nc: r=self.nc; self.nc=None; return r
            return random.choice(["Heads","Tails"])
    
    def set_d(self,n): with self.l: self.nd=n
    def set_c(self,c): with self.l: self.nc=c
    
    def show_d(self):
        with self.l:
            q=[]
            if self.nd: q.append(self.nd)
            while len(q)<4: q.append(random.randint(1,6))
            return q[:4]
    
    def show_c(self):
        with self.l:
            q=[]
            if self.nc: q.append(self.nc)
            while len(q)<4: q.append(random.choice(["Heads","Tails"]))
            return q[:4]
    
    def prev(self):
        with self.l:
            d=self.nd if self.nd else random.randint(1,6)
            c=self.nc if self.nc else random.choice(["Heads","Tails"])
            return d,c

g=Game()

# ============ DICE ART ============
DA={
    1:["┌─────┐","│     │","│  ●  │","│     │","└─────┘"],
    2:["┌─────┐","│ ●   │","│     │","│   ● │","└─────┘"],
    3:["┌─────┐","│ ●   │","│  ●  │","│   ● │","└─────┘"],
    4:["┌─────┐","│ ● ● │","│     │","│ ● ● │","└─────┘"],
    5:["┌─────┐","│ ● ● │","│  ●  │","│ ● ● │","└─────┘"],
    6:["┌─────┐","│ ● ● │","│ ● ● │","│ ● ● │","└─────┘"],
}
NE={1:"❶",2:"❷",3:"❸",4:"❹",5:"❺",6:"❻"}

def dl(n): return "\n".join(f"║  {l}               ║" for l in DA[n])

# ============ HANDLERS ============

async def start_cmd(u:Update,c:ContextTypes.DEFAULT_TYPE):
    us=u.effective_user; trk(us)
    m=(
        f"{H}\n"
        f"║  {em('star_glow')}  {sty('welcome to premium betting bot')}  {em('star_glow')}  ║\n"
        f"{L}\n"
        f"║  {em('crown_gold')}  {sty('hello')} {sty(us.first_name[:10])}  {em('crown_gold')}            ║\n"
        f"║  {em('diamond')}  {sty('premium dice & coin system')}  {em('diamond')}  ║\n"
        f"{L}\n"
        f"║  {em('fire')}  /dice      {sty('- roll dice 1-6')}      ║\n"
        f"║  {em('money')}  /flipcoin  {sty('- flip coin')}         ║\n"
        f"║  {em('star')}  /start     {sty('- show menu')}        ║\n"
        f"{L}\n"
        f"║  {em('telegram_emoji')}  {sty('join group for bot use')}  {em('telegram_emoji')} ║\n"
        f"║  {em('fire')}  @YourGroupLink  {em('fire')}           ║\n"
        f"{F}"
    )
    await u.message.reply_text(m,parse_mode='HTML')

async def dice_cmd(u:Update,c:ContextTypes.DEFAULT_TYPE):
    us=u.effective_user; trk(us); up_dice(us)
    r=g.roll()
    m=(
        f"{H}\n"
        f"║  {em('dice')}  {sty('dice rolled')}  {em('dice')}              ║\n"
        f"{L}\n"
        f"║  {em('eyes_blue')}  {sty('player')} : {sty(us.first_name[:10])}          ║\n"
        f"║  {em('fire')}  {sty('result')}  {em('star_glow')}                    ║\n"
        f"{L}\n"
        f"{dl(r)}\n"
        f"║  {em('star_glow')}  {sty('result')} : {NE[r]}  {em('star_glow')}             ║\n"
        f"║  {em('diamond')}  {sty('number')} : {r}  {em('diamond')}                ║\n"
        f"{F}"
    )
    await u.message.reply_text(m,parse_mode='HTML')

async def coin_cmd(u:Update,c:ContextTypes.DEFAULT_TYPE):
    us=u.effective_user; trk(us); up_coin(us)
    r=g.flip()
    if r=="Heads":
        ar=["┌───────┐","│       │","│  👑   │","│ HEADS │","│       │","└───────┘"]
    else:
        ar=["┌───────┐","│       │","│  🦅   │","│ TAILS │","│       │","└───────┘"]
    al="\n".join(f"║  {l}             ║" for l in ar)
    m=(
        f"{H}\n"
        f"║  {em('star')}  {sty('coin flipped')}  {em('star')}             ║\n"
        f"{L}\n"
        f"║  {em('eyes_blue')}  {sty('player')} : {sty(us.first_name[:10])}          ║\n"
        f"║  {em('money')}  {sty('result')}  {em('diamond')}                  ║\n"
        f"{L}\n"
        f"{al}\n"
        f"║                                     ║\n"
        f"║  {em('crown_gold')}  {sty('result')} : {r}  {em('crown_gold')}            ║\n"
        f"{F}"
    )
    await u.message.reply_text(m,parse_mode='HTML')

async def showdice_cmd(u:Update,c:ContextTypes.DEFAULT_TYPE):
    uid=u.effective_user.id
    if not is_admin(uid): await u.message.reply_text(f"{em('angry')} {sty('admin only')} {em('angry')}"); return
    
    q=g.show_d()
    ls=""
    for i,n in enumerate(q,1):
        ls+=f"║  {em('fire')}  {sty('roll')} {i} : {NE[n]}  {sty('num')} {n}           ║\n"
    m=(
        f"{H}\n"
        f"║  {em('fire_red')}  {sty('next 4 dice results')}  {em('fire_red')}       ║\n"
        f"║  {em('star_glow')}  {sty('admin preview mode')}  {em('star_glow')}        ║\n"
        f"{L}\n"
        f"{ls}"
        f"{L}\n"
        f"║  {em('eye')}  {sty('use /forcedice to change')}  {em('eye')}    ║\n"
        f"║  {em('bolt')}  {sty('admin panel active')}  {em('bolt')}       ║\n"
        f"{F}"
    )
    await u.message.reply_text(m,parse_mode='HTML')

async def showcoin_cmd(u:Update,c:ContextTypes.DEFAULT_TYPE):
    uid=u.effective_user.id
    if not is_admin(uid): await u.message.reply_text(f"{em('angry')} {sty('admin only')} {em('angry')}"); return
    
    q=g.show_c()
    ls=""
    for i,r in enumerate(q,1):
        ls+=f"║  {em('money')}  {sty('flip')} {i} : {sty(r)}            ║\n"
    m=(
        f"{H}\n"
        f"║  {em('money_bag')}  {sty('next 4 coin results')}  {em('money_bag')}      ║\n"
        f"║  {em('star_glow')}  {sty('admin preview mode')}  {em('star_glow')}        ║\n"
        f"{L}\n"
        f"{ls}"
        f"{L}\n"
        f"║  {em('eye')}  {sty('use /forcecoin to change')}  {em('eye')}    ║\n"
        f"║  {em('bolt')}  {sty('admin panel active')}  {em('bolt')}       ║\n"
        f"{F}"
    )
    await u.message.reply_text(m,parse_mode='HTML')

async def users_cmd(u:Update,c:ContextTypes.DEFAULT_TYPE):
    uid=u.effective_user.id
    if not is_admin(uid): await u.message.reply_text(f"{em('angry')} {sty('admin only')} {em('angry')}"); return
    
    us=load_json(USERS_FILE)
    total=len(us)
    su=sorted(us.items(), key=lambda x: x[1].get("dc",0)+x[1].get("cc",0), reverse=True)
    top=su[:10]
    
    ls=""
    for i,(uid2,dt) in enumerate(top,1):
        nm=dt.get("name","Unknown")[:12]
        dc=dt.get("dc",0); cc=dt.get("cc",0)
        ls+=f"║  {em('star')}  {sty(str(i))}. {sty(nm)}{' '*(15-len(sty(nm)))} {em('fire')}{dc} {em('money')}{cc} ║\n"
    
    m=(
        f"{H}\n"
        f"║  {em('crown_gold')}  {sty('bot users')}  {em('crown_gold')}                ║\n"
        f"║  {em('fire_red')}  {sty('total users')} : {total}  {em('fire_red')}            ║\n"
        f"{L}\n"
        f"║  {em('star_glow')}  {sty('top active users')}  {em('star_glow')}         ║\n"
        f"{L}\n"
        f"{ls}"
        f"{L}\n"
        f"║  {em('eye')}  {sty('total')} : {total} {sty('users')}  {em('eye')}          ║\n"
        f"║  {em('diamond')}  {sty('tracking all activity')}  {em('diamond')}  ║\n"
        f"{F}"
    )
    await u.message.reply_text(m,parse_mode='HTML')

async def approve_cmd(u:Update,c:ContextTypes.DEFAULT_TYPE):
    """Approve new admin - sirf bot owner kar sakta hai"""
    uid=u.effective_user.id
    if uid != OWNER_ID:
        await u.message.reply_text(f"{em('angry')} {sty('only bot owner can approve')} {em('angry')}")
        return
    
    if not c.args:
        await u.message.reply_text(
            f"{em('verified')} {sty('usage')} : /approve <user_id>\n"
            f"{em('star')} {sty('example')} : /approve 123456789\n"
            f"{em('eye')} {sty('get user id from /users command')}"
        )
        return
    
    try:
        new_admin_id = int(c.args[0])
    except:
        await u.message.reply_text(f"{em('angry')} {sty('invalid user id')} {em('angry')}")
        return
    
    if add_admin(new_admin_id):
        await u.message.reply_text(
            f"{H}\n"
            f"║  {em('verified')}  {sty('new admin approved')}  {em('verified')}  ║\n"
            f"{L}\n"
            f"║  {em('crown')}  {sty('admin id')} : {new_admin_id}  {em('crown')}    ║\n"
            f"║  {em('bolt')}  {sty('can now use all admin commands')} ║\n"
            f"║  {em('star_glow')}  {sty('owner panel')} {sty('now')} {sty('accessible')}  {em('star_glow')}║\n"
            f"{F}"
        )
    else:
        await u.message.reply_text(f"{em('warning')} {sty('already an admin')} {em('warning')}")

async def removeadmin_cmd(u:Update,c:ContextTypes.DEFAULT_TYPE):
    """Remove admin - sirf bot owner"""
    uid=u.effective_user.id
    if uid != OWNER_ID:
        await u.message.reply_text(f"{em('angry')} {sty('only bot owner')} {em('angry')}")
        return
    
    if not c.args:
        await u.message.reply_text(f"{em('verified')} {sty('usage')} : /removeadmin <user_id>")
        return
    
    try:
        admin_id = int(c.args[0])
    except:
        await u.message.reply_text(f"{em('angry')} {sty('invalid id')} {em('angry')}")
        return
    
    if remove_admin(admin_id):
        await u.message.reply_text(f"{em('verified')} {sty('admin removed')} {em('verified')}")
    else:
        await u.message.reply_text(f"{em('angry')} {sty('cannot remove or not found')} {em('angry')}")

async def owner_cmd(u:Update,c:ContextTypes.DEFAULT_TYPE):
    uid=u.effective_user.id
    if not is_admin(uid):
        await u.message.reply_text(f"{em('angry')} {sty('admin only')} {em('angry')}")
        return
    
    d,co=g.prev()
    
    # Show if user is owner or admin
    if uid == OWNER_ID:
        role = f"{em('crown_gold')}  {sty('bot owner')}  {em('crown_gold')}"
    else:
        role = f"{em('crown')}  {sty('admin')}  {em('crown')}"
    
    m=(
        f"{H}\n"
        f"║  {role}            ║\n"
        f"{L}\n"
        f"║  {em('eyes_blue')}  {sty('next result preview')}  {em('eyes_blue')}       ║\n"
        f"{L}\n"
        f"║  {em('fire')}  {sty('dice')} : {NE[d]}  {sty('num')} {d}              ║\n"
        f"║  {em('money')}  {sty('coin')} : {sty(co)}                ║\n"
        f"{L}\n"
        f"║  {em('bolt')}  {sty('admin commands')}              ║\n"
        f"║  {em('fire_red')}  /forcedice <1-6>  {sty('- force dice')}  ║\n"
        f"║  {em('money')}  /forcecoin h/t    {sty('- force coin')} ║\n"
        f"║  {em('dice')}  /showdice         {sty('- next 4 dice')}  ║\n"
        f"║  {em('dollar')}  /showcoin         {sty('- next 4 coin')} ║\n"
        f"║  {em('star')}  /users            {sty('- list users')}  ║\n"
        f"║  {em('crown')}  /owner            {sty('- this panel')}  ║\n"
    )
    
    # Owner only commands
    if uid == OWNER_ID:
        m += (
            f"{L}\n"
            f"║  {em('crown_gold')}  {sty('owner only commands')}  {em('crown_gold')}║\n"
            f"║  {em('verified')}  /approve <id>     {sty('- add admin')} ║\n"
            f"║  {em('angry')}  /removeadmin <id> {sty('- remove admin')}║\n"
        )
    
    m += f"{F}"
    await u.message.reply_text(m,parse_mode='HTML')

async def forcedice_cmd(u:Update,c:ContextTypes.DEFAULT_TYPE):
    uid=u.effective_user.id
    if not is_admin(uid): await u.message.reply_text(f"{em('angry')} {sty('admin only')} {em('angry')}"); return
    if not c.args:
        await u.message.reply_text(f"{em('dice')} {sty('usage')}: /forcedice <1-6>\n{em('star')} {sty('eg')}: /forcedice 4")
        return
    try:
        n=int(c.args[0])
        if n<1 or n>6: raise ValueError
    except:
        await u.message.reply_text(f"{em('angry')} {sty('enter 1-6')} {em('angry')}")
        return
    g.set_d(n)
    await u.message.reply_text(
        f"{H}\n"
        f"║  {em('verified')}  {sty('dice forced')}  {em('verified')}            ║\n"
        f"{L}\n"
        f"║  {em('fire')}  {sty('next result')} : {NE[n]}  {sty('num')} {n}  {em('fire')} ║\n"
        f"║  {em('eye')}  {sty('users will get')} {n}  {em('eye')}           ║\n"
        f"{F}"
    )

async def forcecoin_cmd(u:Update,c:ContextTypes.DEFAULT_TYPE):
    uid=u.effective_user.id
    if not is_admin(uid): await u.message.reply_text(f"{em('angry')} {sty('admin only')} {em('angry')}"); return
    if not c.args:
        await u.message.reply_text(f"{em('money')} {sty('usage')}: /forcecoin <head/tail>\n{em('star')} {sty('eg')}: /forcecoin tail")
        return
    s=c.args[0].lower()
    if s in ['h','head','heads']: r="Heads"
    elif s in ['t','tail','tails']: r="Tails"
    else: await u.message.reply_text(f"{em('angry')} {sty('use head or tail')} {em('angry')}"); return
    g.set_c(r)
    await u.message.reply_text(
        f"{H}\n"
        f"║  {em('verified')}  {sty('coin forced')}  {em('verified')}             ║\n"
        f"{L}\n"
        f"║  {em('money')}  {sty('next result')} : {sty(r)}  {em('money')}        ║\n"
        f"║  {em('eye')}  {sty('users will get')} {r}  {em('eye')}          ║\n"
        f"{F}"
    )

# ============ MAIN ============
def main():
    print("🔥 Premium Emoji Betting Bot Starting...")
    
    # Ensure OWNER_ID is in admins list
    admins = get_admins()
    if OWNER_ID not in admins:
        admins.append(OWNER_ID)
        save_admins(admins)
    
    t=threading.Thread(target=run_flask, daemon=True); t.start()
    app=Application.builder().token(BOT_TOKEN).build()
    
    # User commands
    app.add_handler(CommandHandler("start",start_cmd))
    app.add_handler(CommandHandler("dice",dice_cmd))
    app.add_handler(CommandHandler("flipcoin",coin_cmd))
    
    # Admin/Owner commands
    app.add_handler(CommandHandler("owner",owner_cmd))
    app.add_handler(CommandHandler("forcedice",forcedice_cmd))
    app.add_handler(CommandHandler("forcecoin",forcecoin_cmd))
    app.add_handler(CommandHandler("showdice",showdice_cmd))
    app.add_handler(CommandHandler("showcoin",showcoin_cmd))
    app.add_handler(CommandHandler("users",users_cmd))
    
    # Owner only commands
    app.add_handler(CommandHandler("approve",approve_cmd))
    app.add_handler(CommandHandler("removeadmin",removeadmin_cmd))
    
    print("✅ Bot Running with REAL Premium Emojis!")
    print(f"👑 Owner ID: {OWNER_ID}")
    print(f"📝 Admins file: {ADMIN_IDS_FILE}")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__=="__main__":
    main()