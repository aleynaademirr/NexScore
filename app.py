import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from agents import build_pipeline, run_scenario_simulation

st.set_page_config(
    page_title="NexScore",
    page_icon="N",
    layout="wide",
    initial_sidebar_state="collapsed"
)

for k, v in {
    'step': 0, 'result': None, 'user_data': None,
    'chat_history': [], 'limit_bal': 10000, 'age': 28,
    'pay_0': 0, 'bill_amt1': 0, 'pay_amt1': 0,
    'gender_select': 'Erkek', 'education_select': 'Uzman / Profesyonel',
    'profile_select': 'Manuel Giriş Modu',
}.items():
    if k not in st.session_state:
        st.session_state[k] = v

PROFILES = {
    "Manuel Giriş Modu": {"limit":25000,"yas":28,"gecikme":0,"ekstre":8500,"odeme":5000,"cinsiyet":"Erkek","egitim":"Uzman / Profesyonel"},
    "Freelancer Mert (Güçlü Finansal Sağlık)": {"limit":45000,"yas":27,"gecikme":0,"ekstre":12000,"odeme":11500,"cinsiyet":"Erkek","egitim":"Freelancer / Serbest Çalışan"},
    "Yeni Mezun Elif (Sınırlı Veri & Gecikmeli)": {"limit":6000,"yas":23,"gecikme":2,"ekstre":4500,"odeme":800,"cinsiyet":"Kadın","egitim":"Öğrenci / Yeni Mezun"},
}

def tr_num(n):
    """Türkçe sayı formatı: 75000 → 75.000"""
    return f"{int(n):,}".replace(",", ".")

def on_profile_change():
    pass

def on_value_change():
    if st.session_state.profile_select != "Manuel Giriş Modu":
        st.session_state.profile_select = "Manuel Giriş Modu"

def apply_profile_if_needed():
    s = st.session_state.get("profile_select", "Manuel Giriş Modu")
    if s == "Manuel Giriş Modu" or s not in PROFILES:
        return
    p = PROFILES[s]
    st.session_state.limit_bal        = int(p["limit"])
    st.session_state.age              = int(p["yas"])
    st.session_state.pay_0            = int(p["gecikme"])
    st.session_state.bill_amt1        = int(p["ekstre"])
    st.session_state.pay_amt1         = int(p["odeme"])
    st.session_state.gender_select    = p.get("cinsiyet", "Erkek")
    st.session_state.education_select = p.get("egitim", "Uzman / Profesyonel")

# ── CSS ──────────────────────────────────────────────────────
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500;600&display=swap');
:root{--bg:#05050F;--sur:#0C0C1E;--sur2:#12122A;--brd:#1E1E42;--brh:#3A3A7A;--p:#6C63FF;--p2:#9C63FF;--pg:rgba(108,99,255,.25);--ok:#00D68F;--wn:#FFB800;--bd:#FF4D6D;--t1:#EEEEFF;--t2:#9999CC;--t3:#55557A;}
html,body,[class*="css"],.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"],[data-testid="block-container"]{background:var(--bg)!important;color:var(--t1)!important;font-family:'DM Sans',sans-serif!important;}
div[data-testid="block-container"]{padding-left:3rem!important;padding-right:3rem!important;padding-top:1rem!important;max-width:1200px!important;margin-left:auto!important;margin-right:auto!important;}
h1,h2,h3,h4,h5,h6{font-family:'Syne',sans-serif!important;color:var(--t1)!important;}
.stMarkdown p{color:var(--t2)!important;line-height:1.75!important;font-size:15px!important;}
#nx-cv{position:fixed;top:0;left:0;width:100%;height:100%;pointer-events:none;z-index:0;}
div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:last-child{position:sticky!important;top:1rem!important;align-self:flex-start!important;}
div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] { display:flex !important; flex-direction:column !important; }
div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] > div { flex:1 !important; display:flex !important; flex-direction:column !important; }
div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] > div > div { flex:1 !important; }
div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] > div > div > div.stMarkdown { flex:1 !important; display:flex !important; flex-direction:column !important; }
div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] > div > div > div.stMarkdown > div { flex:1 !important; }
.fcard{background:#0C0C1E;border-radius:16px;padding:24px 22px;height:170px;box-sizing:border-box;display:flex;flex-direction:column;transition:border-color .3s,box-shadow .3s,transform .3s;}
.fcard:hover{border-color:rgba(108,99,255,.75)!important;box-shadow:0 0 32px rgba(108,99,255,.22),0 8px 32px rgba(0,0,0,.4)!important;transform:translateY(-5px)!important;}
.hpill{display:inline-flex;align-items:center;gap:7px;background:#0C0C1E;border:1px solid #1E1E42;border-radius:100px;padding:7px 15px;font-size:12px;font-weight:500;color:#9999CC;transition:border-color .25s,box-shadow .25s,color .25s,transform .25s;}
.hpill:hover{border-color:rgba(108,99,255,.7)!important;box-shadow:0 0 20px rgba(108,99,255,.2)!important;color:#EEEEFF!important;transform:translateY(-2px)!important;}
div[data-testid="stVerticalBlockBorderContainer"]{background:var(--sur)!important;border:1px solid rgba(108,99,255,.4)!important;border-radius:20px!important;padding:28px 32px!important;box-shadow:0 0 0 1px rgba(108,99,255,.15),0 0 40px rgba(108,99,255,.12),0 20px 60px rgba(0,0,0,.55)!important;}
.stNumberInput div[data-baseweb="input"],.stSelectbox div[data-baseweb="select"]{background:var(--sur2)!important;border:1px solid var(--brd)!important;border-radius:12px!important;min-height:50px!important;transition:border-color .2s,box-shadow .2s!important;}
.stNumberInput div[data-baseweb="input"]:focus-within,.stSelectbox div[data-baseweb="select"]:focus-within{border-color:var(--p)!important;box-shadow:0 0 0 3px var(--pg)!important;}
.stNumberInput input{color:var(--t1)!important;font-size:16px!important;font-weight:500!important;background:transparent!important;font-family:'DM Sans',sans-serif!important;}
.stSelectbox [data-baseweb="select"] div[class*="singleValue"],.stSelectbox [data-baseweb="select"] span{color:var(--t1)!important;font-size:15px!important;}
[data-baseweb="popover"] ul,[data-baseweb="menu"],[role="listbox"]{background:#14143A!important;border:1px solid var(--brh)!important;border-radius:12px!important;}
[role="option"]{color:var(--t2)!important;background:transparent!important;}
[role="option"]:hover{background:rgba(108,99,255,.15)!important;color:var(--t1)!important;}
.stNumberInput label,.stSelectbox label,.stNumberInput label p,.stSelectbox label p{color:var(--t3)!important;font-family:'Syne',sans-serif!important;font-size:11px!important;font-weight:700!important;letter-spacing:.12em!important;text-transform:uppercase!important;}
.stNumberInput button{background:transparent!important;border:none!important;color:var(--p)!important;font-size:20px!important;}
div.stButton>button[kind="primary"]{background:linear-gradient(135deg,#6C63FF,#9C63FF)!important;color:#fff!important;border:none!important;border-radius:12px!important;padding:.8rem 2.4rem!important;font-family:'Syne',sans-serif!important;font-weight:700!important;font-size:15px!important;letter-spacing:.03em!important;box-shadow:0 4px 20px rgba(108,99,255,.4)!important;transition:all .25s!important;white-space:nowrap!important;text-align:center!important;width:100%!important;display:flex!important;align-items:center!important;justify-content:center!important;}
div.stButton>button[kind="primary"]:hover{transform:translateY(-3px) scale(1.02)!important;box-shadow:0 8px 30px rgba(108,99,255,.6)!important;}
div.stButton>button[kind="primary"],div.stButton>button[kind="secondary"]{min-height:52px!important;height:52px!important;}
div.stButton>button[kind="secondary"]{background:transparent!important;color:var(--t2)!important;border:1px solid var(--brh)!important;border-radius:12px!important;padding:.8rem 2.4rem!important;font-family:'Syne',sans-serif!important;font-weight:600!important;font-size:15px!important;transition:all .25s!important;}
div.stButton>button[kind="secondary"]:hover{border-color:var(--p)!important;color:var(--t1)!important;background:rgba(108,99,255,.08)!important;transform:translateY(-2px)!important;}
/* Senaryo chip butonları — daha küçük */
div[data-testid="stHorizontalBlock"] div.stButton>button[kind="secondary"]{padding:.45rem .9rem!important;font-size:12px!important;border-radius:8px!important;font-family:'DM Sans',sans-serif!important;letter-spacing:0!important;white-space:normal!important;text-align:center!important;}
[data-testid="stChatInput"] textarea{background:var(--sur2)!important;color:var(--t1)!important;border:1px solid var(--brh)!important;border-radius:14px!important;font-size:14px!important;}
[data-testid="stChatInput"] textarea::placeholder{color:var(--t3)!important;}
[data-testid="stChatMessageContent"]{background:var(--sur)!important;border:1px solid var(--brd)!important;border-radius:14px!important;}
[data-testid="stChatMessageContent"] p{color:var(--t2)!important;}
[data-testid="stSpinner"] p{color:var(--t2)!important;}
.stAlert{background:var(--sur)!important;border-radius:12px!important;}
.stAlert p{color:var(--t1)!important;}
::-webkit-scrollbar{width:5px;height:5px;}
::-webkit-scrollbar-track{background:var(--bg);}
::-webkit-scrollbar-thumb{background:var(--brh);border-radius:4px;}
::-webkit-scrollbar-thumb:hover{background:var(--p);}
#MainMenu,footer,header{visibility:hidden;}
[data-testid="baseButton-headerNoPadding"]{display:none!important;}
div[data-testid="stDecoration"]{display:none!important;}

/* ── Responsive ── */
@media (max-width:768px){
  div[data-testid="block-container"]{padding:1rem!important;}
  .fcard{height:auto!important;min-height:140px!important;}
}
* { box-sizing:border-box; }
img,svg,video { max-width:100%; }
p,div,span { word-break:break-word; overflow-wrap:break-word; }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# ── Particle canvas ──────────────────────────────────────────
st.markdown("""
<canvas id="nx-cv"></canvas>
<script>
(function(){
  var c=document.getElementById('nx-cv');if(!c)return;
  var x=c.getContext('2d'),W,H;
  function sz(){W=c.width=window.innerWidth;H=c.height=window.innerHeight;}sz();
  window.addEventListener('resize',sz);
  var p=[];for(var i=0;i<50;i++)p.push({x:Math.random()*W,y:Math.random()*H,vx:(Math.random()-.5)*.3,vy:(Math.random()-.5)*.3,r:Math.random()*1.5+.3,a:Math.random()*.45});
  function d(){
    x.clearRect(0,0,W,H);
    p.forEach(function(t){t.x+=t.vx;t.y+=t.vy;if(t.x<0||t.x>W)t.vx*=-1;if(t.y<0||t.y>H)t.vy*=-1;x.beginPath();x.arc(t.x,t.y,t.r,0,Math.PI*2);x.fillStyle='rgba(108,99,255,'+t.a+')';x.fill();});
    for(var i=0;i<p.length;i++)for(var j=i+1;j<p.length;j++){var dx=p[i].x-p[j].x,dy=p[i].y-p[j].y,dd=Math.sqrt(dx*dx+dy*dy);if(dd<120){x.beginPath();x.moveTo(p[i].x,p[i].y);x.lineTo(p[j].x,p[j].y);x.strokeStyle='rgba(108,99,255,'+((1-dd/120)*.1)+')';x.lineWidth=.5;x.stroke();}}
    requestAnimationFrame(d);
  }d();
})();
</script>
""", unsafe_allow_html=True)

# ── Helpers ──────────────────────────────────────────────────
def H(html): st.markdown(html, unsafe_allow_html=True)

def logo(size=52):
    H(f'<div style="text-align:center;margin:10px 0 6px;line-height:1.1;white-space:nowrap">'
      f'<span style="font-family:Syne,sans-serif;font-size:clamp(36px,{size}px,{size}px);font-weight:800;letter-spacing:-.04em;color:#EEEEFF">Nex</span>'
      f'<span style="font-family:Syne,sans-serif;font-size:clamp(36px,{size}px,{size}px);font-weight:800;letter-spacing:-.04em;'
      f'background:linear-gradient(90deg,#6C63FF,#9C63FF);-webkit-background-clip:text;-webkit-text-fill-color:transparent">Score</span>'
      f'</div>'
      f'<p style="text-align:center;color:#55557A;font-size:13px;margin-bottom:20px">'
      f'Yapay zeka destekli kredi &amp; finansal sağlık analizi</p>')

def stepper(step):
    parts = []
    for n, label in [(1,"Profil"),(2,"Finansal"),(3,"Rapor")]:
        act  = step==n; dn = step>n
        bg   = "#6C63FF" if (act or dn) else "#12122A"
        brd  = "none"    if (act or dn) else "1px solid #1E1E42"
        col  = "#fff"    if (act or dn) else "#55557A"
        glow = "box-shadow:0 0 16px rgba(108,99,255,.55);" if act else ""
        tc   = "#8C7DFF" if act else ("#EEEEFF" if dn else "#55557A")
        icon = "✓" if dn else str(n)
        parts.append(
            f'<div style="display:flex;flex-direction:column;align-items:center;width:78px">'
            f'<div style="width:36px;height:36px;border-radius:50%;border:{brd};background:{bg};'
            f'display:flex;align-items:center;justify-content:center;color:{col};'
            f'font-weight:700;font-size:13px;font-family:Syne,sans-serif;{glow}">{icon}</div>'
            f'<div style="color:{tc};font-size:10px;font-weight:700;letter-spacing:.12em;'
            f'margin-top:8px;text-transform:uppercase;font-family:Syne,sans-serif">{label}</div></div>'
        )
        if n < 3:
            lbg = "#6C63FF" if step>n else "#1E1E42"
            parts.append(f'<div style="height:1px;width:52px;margin-bottom:20px;background:{lbg}"></div>')
    H('<div style="display:flex;justify-content:center;align-items:center;margin-bottom:30px">'
      + "".join(parts) + "</div>")

def sec_header(title, sub, color):
    H(f'<div style="display:flex;align-items:center;gap:12px;margin-bottom:14px">'
      f'<div style="width:4px;border-radius:4px;align-self:stretch;min-height:22px;background:{color}"></div>'
      f'<div><p style="font-family:Syne,sans-serif;font-size:18px;font-weight:700;color:#EEEEFF;margin:0">{title}</p>'
      f'<p style="font-size:12px;color:#55557A;margin:2px 0 0">{sub}</p></div></div>')

def divider():
    H('<div style="height:1px;background:linear-gradient(90deg,transparent,#1E1E42,transparent);margin:22px 0"></div>')

# ══════════════════════════════════════════════════════════════
#  STEP 0 — LANDING
# ══════════════════════════════════════════════════════════════
if st.session_state.step == 0:
    _, col, _ = st.columns([1, 2.5, 1])
    with col:
        st.markdown(
            '<div style="height:20px"></div>'

            '<div style="text-align:center;margin:20px 0 6px;line-height:1.1">'
            '<span style="font-family:Syne,sans-serif;font-size:clamp(42px,8vw,72px);font-weight:800;letter-spacing:-.04em;color:#EEEEFF">Nex</span>'
            '<span style="font-family:Syne,sans-serif;font-size:clamp(42px,8vw,72px);font-weight:800;letter-spacing:-.04em;'
            'background:linear-gradient(90deg,#6C63FF,#9C63FF);-webkit-background-clip:text;-webkit-text-fill-color:transparent">Score</span>'
            '</div>'
            '<p style="text-align:center;color:#55557A;font-size:13px;margin-bottom:20px">Yapay zeka destekli kredi &amp; finansal sağlık analizi</p>'

            '<p style="text-align:center;font-size:17px;color:#9999CC;font-weight:300;'
            'line-height:1.65;max-width:460px;margin:0 auto 30px">'
            'Kredi geçmişin sınırlı mı? Yapay zeka ve '
            'topluluk verisi ile gerçek finansal tablonu gör. '
            'Sadece skor değil — <em>neden</em> ve <em>nasıl iyileştirirsin</em>.</p>'

            '<div style="display:flex;justify-content:center;gap:10px;flex-wrap:wrap;margin-bottom:36px">'
            '<span class="hpill"><span style="width:7px;height:7px;border-radius:50%;background:#00D68F;display:inline-block"></span>Graf Tabanlı Topluluk Analizi</span>'
            '<span class="hpill"><span style="width:7px;height:7px;border-radius:50%;background:#6C63FF;display:inline-block"></span>SHAP Açıklanabilirliği</span>'
            '<span class="hpill"><span style="width:7px;height:7px;border-radius:50%;background:#00E5FF;display:inline-block"></span>Gemini AI Raporu</span>'
            '</div>'

            '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:14px;margin-bottom:32px">'

            '<div class="fcard" style="border:1px solid #1E1E42">'
            '<div style="width:36px;height:36px;border-radius:10px;background:rgba(108,99,255,.15);'
            'display:flex;align-items:center;justify-content:center;margin-bottom:14px">'
            '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#6C63FF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<circle cx="12" cy="12" r="10"/><path d="M12 8v4l3 3"/></svg></div>'
            '<div style="font-family:Syne,sans-serif;font-size:14px;font-weight:700;color:#EEEEFF;margin-bottom:8px">Çok Katmanlı AI</div>'
            '<div style="font-size:12.5px;color:#55557A;line-height:1.6">XGBoost, Graf ağı ve Gemini — 4 özerk ajan koordineli çalışır</div>'
            '</div>'

            '<div class="fcard" style="border:1px solid rgba(108,99,255,.35)">'
            '<div style="width:36px;height:36px;border-radius:10px;background:rgba(108,99,255,.15);'
            'display:flex;align-items:center;justify-content:center;margin-bottom:14px">'
            '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#9C63FF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg></div>'
            '<div style="font-family:Syne,sans-serif;font-size:14px;font-weight:700;color:#EEEEFF;margin-bottom:8px">Senaryo Simülatörü</div>'
            '<div style="font-size:12.5px;color:#55557A;line-height:1.6">"Borcumu %20 azaltsam ne olur?" sorularına anında yanıt verir</div>'
            '</div>'

            '<div class="fcard" style="border:1px solid #1E1E42">'
            '<div style="width:36px;height:36px;border-radius:10px;background:rgba(0,229,255,.1);'
            'display:flex;align-items:center;justify-content:center;margin-bottom:14px">'
            '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#00E5FF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/>'
            '<line x1="8.59" y1="13.51" x2="15.42" y2="17.49"/><line x1="15.41" y1="6.51" x2="8.59" y2="10.49"/></svg></div>'
            '<div style="font-family:Syne,sans-serif;font-size:14px;font-weight:700;color:#EEEEFF;margin-bottom:8px">Topluluk Verisi</div>'
            '<div style="font-size:12.5px;color:#55557A;line-height:1.6">Benzer profillerin davranışından beslenip daha adil değerlendirir</div>'
            '</div>'

            '</div>',
            unsafe_allow_html=True
        )

        _, btn_col, _ = st.columns([1.5, 1, 1.5])
        with btn_col:
            if st.button("Analize Başla", type="primary", use_container_width=True):
                st.session_state.step = 1; st.rerun()

        H('<p style="text-align:center;color:#55557A;font-size:12px;margin-top:14px">'
          'Verileriniz yalnızca analiz süresince kullanılır · Ücretsiz · Demo</p>')

# ══════════════════════════════════════════════════════════════
#  STEP 1
# ══════════════════════════════════════════════════════════════
if st.session_state.step == 1:
    apply_profile_if_needed()
    _, col, _ = st.columns([1.4, 1.5, 1.4])
    with col:
        logo()
        stepper(1)
        with st.container(border=True):
            H('<div style="display:flex;align-items:center;gap:10px;margin-bottom:18px">'
              '<span style="background:rgba(108,99,255,.15);border:1px solid rgba(108,99,255,.3);'
              'border-radius:8px;padding:5px 12px;font-family:Syne,sans-serif;font-size:10px;'
              'font-weight:700;letter-spacing:.15em;color:#8C7DFF">ADIM 1 / 2</span>'
              '<span style="color:#9999CC;font-size:14px">Kişisel profilinizi belirleyin</span></div>')
            st.selectbox("Hızlı Profil", list(PROFILES.keys()),
                         key="profile_select", on_change=on_profile_change, label_visibility="collapsed")
            H('<div style="height:1px;background:linear-gradient(90deg,transparent,#1E1E42,transparent);margin:16px 0"></div>')
            st.number_input("YAŞ", min_value=18, max_value=80, key="age", step=1, on_change=on_value_change)
            c1, c2 = st.columns(2)
            with c1:
                st.selectbox("CİNSİYET", ["Erkek","Kadın"], key="gender_select", on_change=on_value_change)
            with c2:
                st.selectbox("PROFİL SEGMENTİ",
                    ["Uzman / Profesyonel","Kurumsal / Üst Düzey","Öğrenci / Yeni Mezun",
                     "Freelancer / Serbest Çalışan","Mavi Yaka / Diğer"],
                    key="education_select", on_change=on_value_change)
            H('<div style="height:10px"></div>')
            if st.button("Finansal Bilgilere Geç  →", type="primary", use_container_width=True):
                st.session_state.step = 2; st.rerun()
        if st.button("← Ana Sayfaya Dön", type="secondary", use_container_width=False):
            st.session_state.step = 0; st.rerun()

# ══════════════════════════════════════════════════════════════
#  STEP 2
# ══════════════════════════════════════════════════════════════
elif st.session_state.step == 2:
    apply_profile_if_needed()
    _, col, _ = st.columns([1.4, 1.5, 1.4])
    with col:
        logo()
        stepper(2)
        s = st.session_state.profile_select
        if s != "Manuel Giriş Modu" and s in PROFILES:
            p = PROFILES[s]
            limit = int(p["limit"]); bill = int(p["ekstre"]); pay = int(p["odeme"]); gec = int(p["gecikme"])
        else:
            limit = st.session_state.limit_bal
            bill  = st.session_state.bill_amt1
            pay   = st.session_state.pay_amt1
            gec   = st.session_state.pay_0
        ratio = min(bill / max(limit, 1), 1.0)
        rp    = ratio * 100
        rc    = "#00D68F" if ratio<.3 else ("#FFB800" if ratio<.7 else "#FF4D6D")
        rl    = "İDEAL" if ratio<.3 else ("ORTA" if ratio<.7 else "YÜKSEK")
        with st.container(border=True):
            H('<div style="display:flex;align-items:center;gap:10px;margin-bottom:18px">'
              '<span style="background:rgba(108,99,255,.15);border:1px solid rgba(108,99,255,.3);'
              'border-radius:8px;padding:5px 12px;font-family:Syne,sans-serif;font-size:10px;'
              'font-weight:700;letter-spacing:.15em;color:#8C7DFF">ADIM 2 / 2</span>'
              '<span style="color:#9999CC;font-size:14px">Finansal bilgilerinizi girin</span></div>')
            st.number_input("KREDİ KARTI LİMİTİ (₺)", min_value=1000, key="limit_bal", step=1000)
            c1, c2 = st.columns(2)
            with c1:
                st.number_input("EKSTRE BORCU (₺)", min_value=0, key="bill_amt1", step=1000)
            with c2:
                st.number_input("SON ÖDEME (₺)", min_value=0, key="pay_amt1", step=500)
            H(f'<div style="background:rgba(0,0,0,.2);border:1px solid #1E1E42;border-radius:12px;padding:12px 15px;margin:6px 0 13px">'
              f'<div style="display:flex;justify-content:space-between;margin-bottom:6px">'
              f'<span style="font-size:11px;font-weight:700;letter-spacing:.1em;color:#55557A;font-family:Syne,sans-serif">LİMİT KULLANIM ORANI</span>'
              f'<span style="font-size:13px;font-weight:700;color:{rc}">%{rp:.0f} — {rl}</span></div>'
              f'<div style="background:#1E1E42;border-radius:100px;height:5px;overflow:hidden">'
              f'<div style="width:{rp:.0f}%;height:100%;background:{rc};border-radius:100px"></div></div></div>')
            st.selectbox("GECİKME GEÇMİŞİ", options=[0,1,2,3,4,5,6], key="pay_0",
                format_func=lambda x: "Düzenli Ödeme (Gecikme Yok)" if x==0 else ("6+ Ay Gecikme" if x==6 else f"{x} Ay Gecikme"))

            H('<div style="height:10px"></div>')
            cb, cg = st.columns([1, 1])
            with cb:
                if st.button("← Geri", type="secondary", use_container_width=True):
                    st.session_state.step = 1; st.rerun()
            with cg:
                if st.button("Skoru Hesapla", type="primary", use_container_width=True):
                    st.session_state.step = 3; st.rerun()

        if st.session_state.profile_select != "Manuel Giriş Modu":
            H(f'<p style="text-align:center;color:#55557A;font-size:12px;margin-top:8px">'
              f'Profil: {st.session_state.profile_select.split(" (")[0]}</p>')
        if st.button("← Ana Sayfaya Dön", type="secondary", use_container_width=False):
            st.session_state.step = 0; st.rerun()

# ══════════════════════════════════════════════════════════════
#  STEP 3 — RAPOR
# ══════════════════════════════════════════════════════════════
elif st.session_state.step == 3:

    if st.session_state.result is None:
        _, lc, _ = st.columns([1,2,1])
        with lc:
            H('<div style="text-align:center;padding:80px 0">'
              '<div style="width:56px;height:56px;border-radius:16px;background:rgba(108,99,255,.15);'
              'border:1px solid rgba(108,99,255,.3);display:flex;align-items:center;justify-content:center;'
              'margin:0 auto 20px">'
              '<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#6C63FF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
              '<circle cx="12" cy="12" r="10"/><path d="M12 8v4l3 3"/></svg></div>'
              '<h2 style="font-family:Syne,sans-serif;font-size:22px;font-weight:700;color:#EEEEFF;margin-bottom:8px">AI Ajanları Çalışıyor</h2>'
              '<p style="color:#55557A;font-size:14px">Veri doğrulama · Graf analizi · Model hesaplama · Gemini raporu</p></div>')
        with st.spinner(""):
            pipeline = build_pipeline()
            gm = {"Erkek":1,"Kadın":2}
            em = {"Kurumsal / Üst Düzey":1,"Uzman / Profesyonel":2,"Mavi Yaka / Diğer":3,"Öğrenci / Yeni Mezun":4,"Freelancer / Serbest Çalışan":4}

            b1 = st.session_state.bill_amt1
            p1 = st.session_state.pay_amt1
            limit = st.session_state.limit_bal
            pay_ratio = p1 / max(b1, 1)
            util_ratio = b1 / max(limit, 1)

            if pay_ratio >= 0.9 and util_ratio < 0.4:
                trend = "Azalıyor"   # Borcunu iyi ödüyor, harcama düşüyor
                bill_amounts = [b1, int(b1*1.10), int(b1*1.22), int(b1*1.35), int(b1*1.48), int(b1*1.60)]
                pay_amounts  = [p1, int(p1*1.08), int(p1*1.15), int(p1*1.22), int(p1*1.28), int(p1*1.32)]
            elif pay_ratio < 0.3 or util_ratio > 0.7:
                trend = "Artıyor"   # Düşük ödeme, yüksek kullanım = harcama artıyor
                bill_amounts = [b1, int(b1*0.90), int(b1*0.80), int(b1*0.70), int(b1*0.62), int(b1*0.55)]
                pay_amounts  = [p1, int(p1*0.92), int(p1*0.84), int(p1*0.76), int(p1*0.68), int(p1*0.62)]
            else:
                trend = "Sabit"
                bill_amounts = [b1] * 6
                pay_amounts  = [p1] * 6

            user_data = {
                'LIMIT_BAL': st.session_state.limit_bal,
                'AGE': st.session_state.age,
                'PAY_0': st.session_state.pay_0,
                'BILL_AMT1': bill_amounts[0], 'BILL_AMT2': bill_amounts[1],
                'BILL_AMT3': bill_amounts[2], 'BILL_AMT4': bill_amounts[3],
                'BILL_AMT5': bill_amounts[4], 'BILL_AMT6': bill_amounts[5],
                'PAY_AMT1':  pay_amounts[0],  'PAY_AMT2':  pay_amounts[1],
                'PAY_AMT3':  pay_amounts[2],  'PAY_AMT4':  pay_amounts[3],
                'PAY_AMT5':  pay_amounts[4],  'PAY_AMT6':  pay_amounts[5],
                'SEX': gm.get(st.session_state.gender_select,2),
                'EDUCATION': em.get(st.session_state.education_select,2),
                'SEX_LABEL': st.session_state.gender_select,
                'EDUCATION_LABEL': st.session_state.education_select,
                'TREND_LABEL': trend
            }
            init = {'user_data':user_data,'validation_status':'','validation_message':'',
                    'community_risk':0.0,'community_size':0,'community_graph_data':{},
                    'ml_score':0.0,'shap_values':{},'final_report':'','community_status':'optimal','community_warning':''}
            result = pipeline.invoke(init)
            st.session_state.result = result
            st.session_state.user_data = user_data
            st.session_state.chat_history = []
            st.rerun()

    result    = st.session_state.result
    user_data = st.session_state.user_data

    if result['validation_status'] != 'valid':
        st.error(f"Hata: {result['validation_message']}")
        if st.button("← Geri Dön", type="primary"):
            st.session_state.step=1; st.session_state.result=None; st.rerun()
        st.stop()

    score = result['ml_score']
    if score >= 700:
        sc,sl,sb,scol,ba = "linear-gradient(135deg,#00D68F,#00B377)","DÜŞÜK RİSK","rgba(0,214,143,.12)","#00D68F","#00D68F"
        gcss = "rgba(0,214,143,.28)"
    elif score >= 400:
        sc,sl,sb,scol,ba = "linear-gradient(135deg,#FFB800,#E69A00)","ORTA RİSK","rgba(255,184,0,.12)","#FFB800","#FFB800"
        gcss = "rgba(255,184,0,.28)"
    else:
        sc,sl,sb,scol,ba = "linear-gradient(135deg,#FF4D6D,#CC1E3A)","YÜKSEK RİSK","rgba(255,77,109,.12)","#FF4D6D","#FF4D6D"
        gcss = "rgba(255,77,109,.28)"

    H('<div style="height:6px"></div>')
    h1, h2 = st.columns([5,1])
    with h1:
        H(f'<div style="display:flex;align-items:center;gap:14px;margin-bottom:16px">'
          f'<div style="background:linear-gradient(135deg,#6C63FF,#9C63FF);border-radius:14px;'
          f'width:48px;height:48px;display:flex;align-items:center;justify-content:center;'
          f'font-weight:800;font-size:22px;color:#fff;font-family:Syne,sans-serif;'
          f'box-shadow:0 4px 16px rgba(108,99,255,.4)">N</div>'
          f'<div><h2 style="margin:0;font-family:Syne,sans-serif;font-size:24px;font-weight:800;'
          f'color:#EEEEFF;letter-spacing:-.03em">NexScore Raporu</h2>'
          f'<p style="margin:0;color:#55557A;font-size:13px">'
          f'{user_data["SEX_LABEL"]} · {user_data["AGE"]} yaş · {user_data["EDUCATION_LABEL"]}</p></div></div>')
    with h2:
        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        if st.button("Yeni Analiz", type="secondary", use_container_width=True):
            for k, v in {'limit_bal':10000,'age':28,'pay_0':0,'bill_amt1':0,'pay_amt1':0,
                         'profile_select':'Manuel Giriş Modu','gender_select':'Erkek',
                         'education_select':'Uzman / Profesyonel'}.items():
                st.session_state[k] = v
            st.session_state.step=0; st.session_state.result=None; st.session_state.chat_history=[]; st.rerun()

    stepper(3)

    H(f'<div style="background:#0C0C1E;border:1px solid {ba}44;border-radius:24px;'
      f'padding:40px 32px;text-align:center;margin-bottom:24px;position:relative;overflow:hidden;'
      f'box-shadow:0 0 70px {gcss}">'
      f'<div style="position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);'
      f'width:320px;height:320px;border-radius:50%;'
      f'background:radial-gradient(circle,{gcss} 0%,transparent 70%);pointer-events:none"></div>'
      f'<div style="position:relative;z-index:1">'
      f'<div style="font-family:Syne,sans-serif;font-size:11px;font-weight:700;'
      f'letter-spacing:.18em;color:#55557A;margin-bottom:12px">NexScore PUANI</div>'
      f'<div id="nxs" style="font-family:DM Sans,sans-serif;font-size:clamp(72px,12vw,108px);'
      f'font-weight:800;line-height:1;font-style:normal;letter-spacing:-.02em;'
      f'font-variant-numeric:tabular-nums;background:{sc};'
      f'-webkit-background-clip:text;-webkit-text-fill-color:transparent;margin-bottom:16px">{score:.0f}</div>'
      f'<div style="display:inline-flex;align-items:center;gap:8px;background:{sb};'
      f'border:1px solid {ba}44;border-radius:100px;padding:8px 20px;margin-bottom:20px">'
      f'<div style="width:8px;height:8px;border-radius:50%;background:{scol};box-shadow:0 0 8px {scol}"></div>'
      f'<span style="font-family:Syne,sans-serif;font-size:12px;font-weight:700;letter-spacing:.12em;color:{scol}">{sl}</span></div>'
      f'<div style="max-width:560px;margin:0 auto">'
      f'<div style="display:flex;justify-content:space-between;font-size:11px;color:#55557A;margin-bottom:6px">'
      f'<span>0</span><span style="color:{scol};font-weight:600">{score:.0f}</span><span>1000</span></div>'
      f'<div style="background:#1E1E42;border-radius:100px;height:8px;overflow:hidden">'
      f'<div style="width:{score/10:.0f}%;height:100%;border-radius:100px;background:{sc}"></div>'
      f'</div></div></div></div>')

    st.markdown(
        f'<script>(function(){{var e=document.getElementById("nxs");'
        f'if(!e||e.dataset.d)return;e.dataset.d=1;var t={score:.0f},s=performance.now();'
        f'function f(n){{var p=Math.min((n-s)/1200,1),q=1-Math.pow(1-p,3);'
        f'e.textContent=Math.round(q*t);if(p<1)requestAnimationFrame(f);else e.textContent=t;}}'
        f'requestAnimationFrame(f);}})();</script>',
        unsafe_allow_html=True
    )

    m1,m2,m3 = st.columns(3)
    with m1:
        H(f'<div style="background:#0C0C1E;border:1px solid #1E1E42;border-top:3px solid {ba};'
          f'border-radius:18px;padding:1.8rem 1.5rem;text-align:center">'
          f'<div style="font-family:DM Sans,sans-serif;font-size:3rem;font-weight:800;line-height:1.1;'
          f'font-variant-numeric:tabular-nums;font-style:normal;'
          f'background:{sc};-webkit-background-clip:text;-webkit-text-fill-color:transparent">{score:.0f}</div>'
          f'<div style="color:#55557A;font-size:.78rem;font-weight:600;text-transform:uppercase;letter-spacing:.1em;margin-top:.5rem">Kredi Skoru / 1000</div></div>')
    with m2:
        rp2 = result['community_risk']*100
        rc2 = "#00D68F" if rp2<30 else ("#FFB800" if rp2<60 else "#FF4D6D")
        H(f'<div style="background:#0C0C1E;border:1px solid #1E1E42;border-radius:18px;padding:1.8rem 1.5rem;text-align:center">'
          f'<div style="font-family:DM Sans,sans-serif;font-size:3rem;font-weight:800;line-height:1.1;font-variant-numeric:tabular-nums;color:{rc2}">%{rp2:.1f}</div>'
          f'<div style="color:#55557A;font-size:.78rem;font-weight:600;text-transform:uppercase;letter-spacing:.1em;margin-top:.5rem">Segment Risk Oranı</div></div>')
    with m3:
        H(f'<div style="background:#0C0C1E;border:1px solid #1E1E42;border-radius:18px;padding:1.8rem 1.5rem;text-align:center">'
          f'<div style="font-family:DM Sans,sans-serif;font-size:3rem;font-weight:800;line-height:1.1;font-variant-numeric:tabular-nums;color:#6C63FF">{result["community_size"]}</div>'
          f'<div style="color:#55557A;font-size:.78rem;font-weight:600;text-transform:uppercase;letter-spacing:.1em;margin-top:.5rem">Referans Topluluk</div></div>')

    H('<div style="height:20px"></div>')

    col_l, col_r = st.columns([6,4], gap="large")

    with col_l:
        sec_header("Finansal İstihbarat Raporu","Gemini AI tarafından kişiselleştirildi","linear-gradient(180deg,#6C63FF,#9C63FF)")
        st.markdown(result['final_report'])
        divider()
        sec_header("Senaryo Simülatörü","Finansal kararlarınızın etkisini anlık test edin","linear-gradient(180deg,#00E5FF,#6C63FF)")

        sq1, sq2, sq3 = st.columns([1,1,1])
        quick_query = None
        with sq1:
            if st.button("Borcumu %20 azaltsam ne olur?", type="secondary", use_container_width=True):
                quick_query = "Borcumu %20 azaltsam ne olur?"
        with sq2:
            if st.button("Limiti artırsam değişir mi?", type="secondary", use_container_width=True):
                quick_query = "Limiti artırsam değişir mi?"
        with sq3:
            if st.button("Gecikmeyi sıfırlasam skor ne olur?", type="secondary", use_container_width=True):
                quick_query = "Gecikmeyi sıfırlasam skor ne olur?"

        for msg in st.session_state.chat_history:
            with st.chat_message(msg["role"]): st.markdown(msg["content"])

        uq = st.chat_input("Senaryo sorunuzu yazın…") or quick_query
        if uq:
            st.session_state.chat_history.append({"role":"user","content":uq})
            with st.chat_message("user"): st.markdown(uq)
            with st.chat_message("assistant"):
                with st.spinner("Simüle ediliyor…"):
                    resp = run_scenario_simulation(user_data=st.session_state.user_data,current_score=result['ml_score'],shap_values=result['shap_values'],user_query=uq)
                    st.markdown(resp)
            st.session_state.chat_history.append({"role":"assistant","content":resp})

    with col_r:
        graph_container = st.container()
        with graph_container:
            sec_header("Karar Faktörleri (SHAP)","Skoru ne ne kadar etkiliyor?","linear-gradient(180deg,#00D68F,#00B377)")
        shap_vals = result['shap_values']
        if shap_vals:
            TR = {
                'LIMIT_BAL':'Kredi Limiti',
                'AGE':'Yaş',
                'PAY_0':'Son Ödeme Gecikmesi',
                'PAY_2':'2. Ay Gecikme',
                'PAY_3':'3. Ay Gecikme',
                'PAY_4':'4. Ay Gecikme',
                'PAY_5':'5. Ay Gecikme',
                'PAY_6':'6. Ay Gecikme',
                'TOTAL_DELAY_MONTHS':'Toplam Gecikme Ayı',
                'MAX_DELAY':'Maks. Gecikme',
                'AVG_BILL_AMT':'Ort. Ekstre Tutarı',
                'AVG_PAY_AMT':'Ort. Ödeme Tutarı',
                'CREDIT_UTILIZATION_RATIO':'Limit Kullanım Oranı',
                'PAYMENT_RATIO':'Asgari Ödeme Oranı',
                'OUTSTANDING_DEBT':'Kalan Net Borç',
                'BILL_AMT1':'Son Fatura Tutarı',
                'BILL_AMT2':'2. Ay Fatura',
                'BILL_AMT3':'3. Ay Fatura',
                'BILL_AMT4':'4. Ay Fatura',
                'BILL_AMT5':'5. Ay Fatura',
                'BILL_AMT6':'6. Ay Fatura',
                'PAY_AMT1':'Son Yapılan Ödeme',
                'PAY_AMT2':'2 Ay Önceki Ödeme',
                'PAY_AMT3':'3 Ay Önceki Ödeme',
                'PAY_AMT4':'4 Ay Önceki Ödeme',
                'PAY_AMT5':'5 Ay Önceki Ödeme',
                'PAY_AMT6':'6 Ay Önceki Ödeme',
                'SEX':'Cinsiyet',
                'EDUCATION':'Eğitim Seviyesi',
                'MARRIAGE':'Medeni Durum',
            }
            df = pd.DataFrame({'F':list(shap_vals.keys()),'V':list(shap_vals.values())})
            df['F'] = df['F'].map(lambda x: TR.get(x,x))
            df = df.sort_values('V',ascending=True)
            df['C'] = df['V'].apply(lambda x: '#00D68F' if x<0 else '#FF4D6D')
            fig = px.bar(df,x='V',y='F',orientation='h',color='C',color_discrete_map='identity',text_auto='.2f')
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#9999CC',family='DM Sans'),
                xaxis_title="Skoru Artıran  ←  |  →  Skoru Düşüren",
                yaxis_title="",margin=dict(l=0,r=10,t=10,b=0),height=290,
                xaxis=dict(gridcolor='#1E1E42',zerolinecolor='#3A3A7A'),
            )
            fig.update_traces(textposition='outside',textfont=dict(color='#9999CC',size=11))
            st.plotly_chart(fig,use_container_width=True)

        divider()
        sec_header("Topluluk Ağı","Benzer profillerin davranışı","linear-gradient(180deg,#6C63FF,#00E5FF)")
        nodes = result.get('community_graph_data',{}).get('nodes',[])

        if nodes:
            nd = {"SİZ":{"limit":user_data['LIMIT_BAL'],"yas":user_data['AGE'],"gecikme":user_data['PAY_0'],"ekstre":user_data['BILL_AMT1'],"odeme":user_data['PAY_AMT1'],"score":int(score),"risk":sl}}
            opts,omap = ["— Bir profil seçin —","🔵 SİZ (Mevcut Profil)"],{"🔵 SİZ (Mevcut Profil)":"SİZ"}
            for n in nodes:
                np.random.seed(int(n['id']))
                lim=int(np.random.choice([5000,10000,20000,45000,75000]));av=int(np.random.randint(20,60))
                gec=int(np.random.choice([1,2,3]) if n['target']==1 else 0)
                ex=int(lim*np.random.uniform(.1,.6));od=int(ex*(np.random.uniform(.1,.4) if n['target']==1 else np.random.uniform(.8,1.)))
                ss=int(300+(1-n['target'])*450+np.random.randint(0,150));risk="YÜKSEK RİSK" if n['target']==1 else "DÜŞÜK RİSK"
                nd[n['id']]={"limit":lim,"yas":av,"gecikme":gec,"ekstre":ex,"odeme":od,"score":ss,"risk":risk}
                pfx="🟢" if "DÜŞÜK" in risk else "🔴"
                lbl=f"{pfx} Müşteri {n['id']} ({'Güvenli' if 'DÜŞÜK' in risk else 'Riskli'} · {ss}pt)"
                opts.append(lbl);omap[lbl]=n['id']

            sel_lbl=st.session_state.get("selected_graph_node","— Bir profil seçin —")
            sel_id=omap.get(sel_lbl)
            np.random.seed(42)
            nx2,ny2,nc2,nt2,nsy2,nsz2,nlw2,nlc2=[],[],[],[],[],[],[],[]
            pos={"SİZ":(.5,.5)}
            nx2.append(.5);ny2.append(.5);nc2.append('#6C63FF');nt2.append("● SİZ (Mevcut Profil)")
            nsy2.append("diamond");nsz2.append(20)
            nlw2.append(3.5 if sel_id=="SİZ" else 1.5);nlc2.append('#EEEEFF' if sel_id=="SİZ" else '#05050F')
            for n in nodes:
                r=np.random.uniform(.15,.45);th=np.random.uniform(0,2*np.pi)
                x2=.5+r*np.cos(th);y2=.5+r*np.sin(th);pos[n['id']]=(x2,y2)
                nx2.append(x2);ny2.append(y2);nc2.append('#FF4D6D' if n['target']==1 else '#00D68F')
                nt2.append(f"ID:{n['id']} {'Riskli' if n['target']==1 else 'Güvenli'}")
                nsy2.append("circle");nsz2.append(12)
                nlw2.append(3.5 if sel_id==n['id'] else 1);nlc2.append('#EEEEFF' if sel_id==n['id'] else '#05050F')
            ex2,ey2=[],[]
            for n in nodes:
                if sel_id and n['id']==sel_id: continue
                x0,y0=pos["SİZ"];x1,y1=pos[n['id']];ex2.extend([x0,x1,None]);ey2.extend([y0,y1,None])
            hx2,hy2=[],[]
            if sel_id and sel_id!="SİZ" and sel_id in pos:
                x0,y0=pos["SİZ"];x1,y1=pos[sel_id];hx2.extend([x0,x1,None]);hy2.extend([y0,y1,None])
            fig2=go.Figure(data=[
                go.Scatter(x=ex2,y=ey2,line=dict(width=.6,color='rgba(108,99,255,.2)',dash='dash'),hoverinfo='none',mode='lines'),
                go.Scatter(x=hx2,y=hy2,line=dict(width=2,color='#6C63FF'),hoverinfo='none',mode='lines'),
                go.Scatter(x=nx2,y=ny2,mode='markers',hoverinfo='text',text=nt2,marker=dict(showscale=False,color=nc2,size=nsz2,symbol=nsy2,line=dict(width=nlw2,color=nlc2)))
            ],layout=go.Layout(paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',showlegend=False,hovermode='closest',margin=dict(b=0,l=0,r=0,t=0),height=240,xaxis=dict(showgrid=False,zeroline=False,showticklabels=False),yaxis=dict(showgrid=False,zeroline=False,showticklabels=False),hoverlabel=dict(bgcolor="#14143A",font_size=12,font_color="#EEEEFF")))
            st.plotly_chart(fig2,use_container_width=True)
            sel_lbl=st.selectbox("Profil İncele",opts,label_visibility="collapsed",key="selected_graph_node")
            if sel_id:
                det=nd[sel_id]
                if sel_id=="SİZ":
                    bc,bgc,tc_=ba,f"{ba}11",scol;sim_html=""
                else:
                    bc="#FF4D6D" if "YÜKSEK" in det["risk"] else "#00D68F"
                    bgc="rgba(255,77,109,.06)" if "YÜKSEK" in det["risk"] else "rgba(0,214,143,.06)"
                    tc_="#FF4D6D" if "YÜKSEK" in det["risk"] else "#00D68F"
                    ld=abs(det['limit']-user_data['LIMIT_BAL'])/max(det['limit'],user_data['LIMIT_BAL'],1e-5)
                    ad=abs(det['yas']-user_data['AGE'])/max(det['yas'],user_data['AGE'],1e-5)
                    sv=max(0,min(100,(1-(.7*ld+.3*ad))*100))
                    sim_html=f'<div style="grid-column:span 2"><span style="color:#9999CC">Benzerlik Oranı:</span> <span style="font-weight:700;color:#00E5FF">%{sv:.1f}</span></div>'
                H(f'<div style="background:{bgc};border-left:3px solid {bc};border-radius:12px;'
                  f'padding:18px;margin-top:10px;border:1px solid {bc}33">'
                  f'<div style="font-family:Syne,sans-serif;font-size:13px;font-weight:700;color:#EEEEFF;margin-bottom:14px">Benzer Portföy Üyesi Analiz Kartı (ID: {sel_id})</div>'
                  f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;font-size:13.5px">'
                  f'<div><span style="color:#9999CC">Risk Durumu:</span> <span style="color:{tc_};font-weight:700">{det["risk"]}</span></div>'
                  f'<div><span style="color:#9999CC">Kredi Skoru:</span> <span style="color:#EEEEFF;font-weight:700">{det["score"]} / 1000</span></div>'
                  f'<div><span style="color:#9999CC">Kredi Limiti:</span> <span style="color:#EEEEFF">{tr_num(det['limit'])} ₺</span></div>'
                  f'<div><span style="color:#9999CC">Yaş:</span> <span style="color:#EEEEFF">{det["yas"]}</span></div>'
                  f'<div><span style="color:#9999CC">Son Ödeme Gecikmesi:</span> <span style="color:#EEEEFF">{det["gecikme"]} Ay</span></div>'
                  f'<div><span style="color:#9999CC">Son Ödeme / Ekstre:</span> <span style="color:#EEEEFF">{tr_num(det["odeme"])} ₺ / {tr_num(det["ekstre"])} ₺</span></div>'
                  f'{sim_html}'
                  f'</div></div>')
        else:
            st.info("Bu profil için topluluk verisi bulunamadı.")