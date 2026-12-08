import os
from datetime import date, datetime
from functools import wraps
from flask import Flask, request, redirect, url_for, session, flash, render_template_string, abort, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import check_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "local-only-change-before-deploy")
url = os.getenv("DATABASE_URL", "sqlite:///local.db")
if url.startswith("postgres://"): url = url.replace("postgres://", "postgresql://", 1)
app.config["SQLALCHEMY_DATABASE_URI"] = url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = bool(os.getenv("RENDER"))
db = SQLAlchemy(app)
csrf = CSRFProtect(app)

NAMES = ["Gabriel Calixto","Simone Fernandes","Marcelo Negreiros","Rodrigo Melo","Camila Medeiros","Fabricio Barbosa","Ana Paula Matos","Juliana Silva Rheinaimer","Dominnique Saba","Wainer Marques","Sandra Mara"]

class GP(db.Model):
    id=db.Column(db.Integer,primary_key=True); name=db.Column(db.String(140),unique=True,nullable=False); active=db.Column(db.Boolean,default=True)
    monitoramentos=db.relationship("Monitoramento",backref="gp",cascade="all,delete-orphan")
class Monitoramento(db.Model):
    id=db.Column(db.Integer,primary_key=True); gp_id=db.Column(db.Integer,db.ForeignKey("gp.id"),nullable=False)
    data=db.Column(db.Date,default=date.today,nullable=False); mes=db.Column(db.String(20),nullable=False)
    reuniao=db.Column(db.String(30),default="Realizado"); utilizacao=db.Column(db.String(30),default="A verificar"); aderencia=db.Column(db.String(40),default="A verificar"); observacoes=db.Column(db.Text,default="")
    projetos=db.relationship("Projeto",backref="monitoramento",cascade="all,delete-orphan")
    feedbacks=db.relationship("Feedback",backref="monitoramento",cascade="all,delete-orphan")
class Projeto(db.Model):
    id=db.Column(db.Integer,primary_key=True); monitoramento_id=db.Column(db.Integer,db.ForeignKey("monitoramento.id"),nullable=False)
    nome=db.Column(db.String(180),nullable=False); cliente=db.Column(db.String(180),default=""); conversa=db.Column(db.String(30),default="A verificar")
    contexto=db.Column(db.String(40),default="A verificar"); prompts=db.Column(db.String(40),default="A verificar"); aplicacao=db.Column(db.String(40),default="A verificar"); validacao=db.Column(db.String(40),default="A verificar"); evidencia=db.Column(db.Text,default="")
class GanhoProdutividade(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    gp_id=db.Column(db.Integer,db.ForeignKey("gp.id"),nullable=True)
    atividade=db.Column(db.String(180),nullable=False)
    minutos_antes=db.Column(db.Integer,nullable=False)
    minutos_depois=db.Column(db.Integer,nullable=False)
    data=db.Column(db.Date,default=date.today,nullable=False)
    observacao=db.Column(db.Text,default="")
    gp=db.relationship("GP",backref="ganhos_produtividade")

class Feedback(db.Model):
    id=db.Column(db.Integer,primary_key=True); monitoramento_id=db.Column(db.Integer,db.ForeignKey("monitoramento.id"),nullable=False)
    relato=db.Column(db.Text,default=""); dificuldades=db.Column(db.Text,default=""); sugestoes=db.Column(db.Text,default=""); acao=db.Column(db.Text,default="")
    responsavel=db.Column(db.String(140),default=""); prazo=db.Column(db.Date,nullable=True); status=db.Column(db.String(30),default="Não necessária")

def users():
    out={}
    for key,label in [("LARA","PMO"),("LUCIANO","Liderança PMO")]:
        u=os.getenv(key+"_USERNAME","").strip(); p=os.getenv(key+"_PASSWORD","")
        if u and p: out[u]=(p,label)
    return out
def auth(fn):
    @wraps(fn)
    def inner(*a,**k):
        if not session.get("user"): return redirect(url_for("login"))
        return fn(*a,**k)
    return inner
with app.app_context():
    db.create_all()
    if GP.query.count()==0:
        db.session.add_all([GP(name=n) for n in NAMES]); db.session.commit()

BASE = """
<!doctype html><html lang=pt-br><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>AI Guides | Monitoramento PMO</title><style>
:root{--p:#660099;--green:#9AD952;--ink:#29232f;--muted:#77717d;--line:#ece5f1;--bg:#f7f5f9;--soft-purple:#f2e8f8;--soft-green:#eff8e7}*{box-sizing:border-box}body{margin:0;background:var(--bg);font:14px Arial,sans-serif;color:var(--ink)}a{color:inherit;text-decoration:none}.shell{display:flex;min-height:100vh}.side{width:230px;min-width:230px;background:linear-gradient(155deg,#17131b 0%,#281333 58%,#351342 100%);color:#f7f3fa;padding:25px 17px;display:flex;flex-direction:column;border-right:1px solid #dfcce9;box-shadow:4px 0 18px #40204a0a}.brand{font-size:19px;font-weight:bold;margin:4px 8px 34px;line-height:1.2}.brand-logo-img{display:block;width:132px;max-width:132px;height:auto;object-fit:contain;object-position:left center;margin:0 0 15px;background:transparent;padding:0;border:0;} .brand small{display:block;font-size:9px;letter-spacing:1.35px;color:#d4c3df;font-weight:800;margin-top:8px}.side nav{display:flex;flex-direction:column;gap:9px;margin-top:8px}.side nav a{display:flex;align-items:center;gap:13px;min-height:48px;box-sizing:border-box;padding:13px 15px;border-radius:11px;color:#4b3657;margin:0;font-size:15px;font-weight:650;letter-spacing:.1px;transition:background .18s ease,color .18s ease,transform .18s ease}.side nav a:hover{background:#fff;color:#660099;box-shadow:0 4px 12px #66009914;transform:translateX(2px)}.side nav a:focus{outline:2px solid #9AD952;outline-offset:2px}.user{margin-top:auto;border-top:1px solid #d6c3df;padding-top:15px;font-size:12px;color:#4b3657}.user a{color:#660099;font-weight:700}.main{padding:30px 38px;flex:1;max-width:1500px}.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:25px}.top h1{font-size:27px;margin:5px 0}.eyebrow{font-size:10px;letter-spacing:1.3px;color:#92899f;font-weight:bold}.btn{display:inline-block;border:0;border-radius:9px;background:var(--p);color:white;padding:11px 15px;font-weight:bold;cursor:pointer;box-shadow:0 4px 12px #66009924}.btn:hover{background:#510078}.btn.alt{background:#eee9f5;color:#5d477e}.btn.danger{background:#fff0f0;color:#9d4550}.panel,.stat,.card,.form{background:white;border:1px solid var(--line);border-radius:15px;padding:20px;margin-bottom:16px;box-shadow:0 5px 18px #39204408}.hero{background:linear-gradient(112deg,#3c174d 0%,#660099 72%,#7f25a8 100%);border-radius:17px;padding:28px;color:white;margin-bottom:22px;box-shadow:0 12px 28px #4e17651c;position:relative;overflow:hidden}.hero:after{content:'';position:absolute;width:190px;height:190px;border:28px solid #9ad95230;border-radius:50%;right:-42px;top:-82px}.hero h2{margin:8px 0}.hero p{color:#e1d8ed}.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:13px}.stat span,.stat small{display:block;color:var(--muted)}.stat strong{font-size:30px;display:block;margin:8px 0;color:var(--p)}.stat{border-top:3px solid var(--p);box-shadow:0 5px 18px #3920440a}.stat:nth-child(2){border-top-color:var(--green)}.stat:nth-child(2) strong{color:#548c20}.stat:nth-child(3){border-top-color:#b78bd0}.stat:nth-child(4){border-top-color:#d7c5e2}.stat small{font-size:11px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:15px}.section{display:flex;justify-content:space-between;align-items:center;margin:25px 0 14px}.muted{color:var(--muted)}table{width:100%;border-collapse:collapse;text-align:left}th,td{padding:12px;border-bottom:1px solid var(--line);font-size:12px}th{color:#92899f;font-size:10px;text-transform:uppercase}input,select,textarea{width:100%;padding:11px;border:1px solid #ddd7e6;border-radius:7px;font:14px Arial;background:white}label{display:block;font-weight:bold;font-size:12px;margin:14px 0 7px}.form{max-width:900px;padding:25px}.fields{display:grid;grid-template-columns:1fr 1fr;gap:0 16px}.full{grid-column:1/-1}.actions{display:flex;justify-content:flex-end;gap:8px;margin-top:22px}.flash{padding:12px;border-radius:8px;background:#eaf6f0;color:#247454;margin-bottom:14px}.flash.error{background:#fff0f0;color:#9d4550}.empty{padding:30px;text-align:center;color:var(--muted)}.gpgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.gpcard{display:flex;align-items:center;gap:12px;background:white;border:1px solid var(--line);padding:15px;border-radius:10px}.avatar{width:38px;height:38px;border-radius:10px;background:#eee8f6;color:var(--p);display:grid;place-items:center;font-weight:bold}.gpcard small{display:block;color:var(--muted);margin-top:4px}.pill{background:var(--soft-purple);color:#660099;padding:6px 10px;border-radius:20px;font-size:10px;font-weight:bold}.adoption-list{display:grid;gap:14px}.adoption-row{display:grid;grid-template-columns:minmax(115px,180px) 1fr 105px;gap:12px;align-items:center}.adoption-track{height:11px;background:#eee9f1;border-radius:20px;overflow:hidden}.adoption-fill{height:100%;border-radius:20px;background:var(--green)}.adoption-fill.partial{background:#a96ac6}.adoption-fill.none{background:#c9c2cd}.adoption-label{font-size:11px;font-weight:bold}.adoption-status{font-size:10px;color:var(--muted);text-align:right}.legend-dot{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:5px}.trend-grid{display:flex;align-items:end;gap:12px;height:145px;padding:12px 5px 0}.trend-col{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:end;height:100%;gap:7px}.trend-bar{width:min(34px,70%);background:linear-gradient(180deg,#9ad952,#6cae30);border-radius:7px 7px 2px 2px;min-height:3px}.trend-col small{font-size:10px;color:var(--muted)}.row{display:flex;justify-content:space-between;align-items:center;gap:10px}.project{border:1px solid var(--line);border-radius:10px;padding:15px;margin:10px 0}.project h3{margin:5px 0}.two{display:grid;grid-template-columns:1fr 1fr;gap:12px}.preserve{white-space:pre-wrap;line-height:1.5}.back{color:var(--p);font-weight:bold;display:inline-block;margin-bottom:15px}footer{color:#aaa3b1;font-size:10px;margin-top:25px}@media(max-width:850px){.side{width:180px}.main{padding:20px}.stats{grid-template-columns:1fr 1fr}.gpgrid{grid-template-columns:1fr 1fr}}@media(max-width:620px){.shell{display:block}.side{width:auto}.side nav{display:flex;overflow:auto}.side nav a{white-space:nowrap}.user{display:none}.main{padding:15px}.top{align-items:flex-start;gap:10px}.top h1{font-size:20px}.grid,.fields,.two{grid-template-columns:1fr}.full{grid-column:auto}.gpgrid{grid-template-columns:1fr}.stats{grid-template-columns:1fr 1fr}}

/* IPNET visual refresh: dark plum, charcoal and lime */
:root{--p:#7100a8;--green:#91d500;--ink:#29232f;--muted:#77717d;--line:#e9e2ed;--bg:#f6f4f7;--soft-purple:#f1e8f5;--soft-green:#eff8df}
.side{width:228px;min-width:228px;padding:22px 15px 18px;background:radial-gradient(ellipse at 85% 5%,#3d174d 0%,transparent 38%),linear-gradient(160deg,#17131b 0%,#24112f 58%,#17151b 100%);color:#fff;border-right:1px solid #3b2845;box-shadow:5px 0 24px #170d201c;position:relative}
.side:after{content:"";position:absolute;left:0;top:0;width:3px;height:100%;background:linear-gradient(180deg,#91d500 0%,#7100a8 68%,transparent 100%);opacity:.9}
.brand{margin:2px 4px 34px;padding:0;line-height:1.2}
.brand-logo-img{display:block;width:132px;max-width:132px;height:auto;object-fit:contain;object-position:left center;margin:0 0 15px;padding:8px 10px;background:#f7f2fa;border:1px solid #ffffff40;border-radius:10px}
.brand small{display:block;font-size:9px;line-height:1.6;letter-spacing:1.5px;color:#cbb7d5;font-weight:800;margin:0 5px}
.side nav{display:flex;flex-direction:column;gap:8px;margin-top:0}
.side nav a{display:flex;align-items:center;gap:12px;min-height:46px;padding:11px 12px;border:1px solid transparent;border-radius:10px;color:#e6dfea;margin:0;font-size:14px;font-weight:600;letter-spacing:.1px;transition:background .18s ease,color .18s ease,border-color .18s ease}
.side nav a:hover{background:#ffffff12;color:#fff;border-color:#ffffff12;box-shadow:none;transform:translateX(2px)}
.side nav a:focus{outline:2px solid #91d500;outline-offset:2px}
.user{margin-top:auto;border-top:1px solid #ffffff20;padding:15px 5px 0;font-size:11px;line-height:1.8;color:#cbb7d5}
.user a{color:#a5e52b;font-weight:700}
.main{background:linear-gradient(135deg,#f8f6f9 0%,#f2eef5 100%);padding:30px 38px;flex:1;max-width:1500px}
.top h1{color:#29232f}
.eyebrow{color:#79518c}
.btn{background:linear-gradient(110deg,#65008f,#8500b5);box-shadow:0 5px 14px #66009925}
.btn:hover{background:linear-gradient(110deg,#520078,#71009c)}
.hero{background:radial-gradient(ellipse at 90% 10%,#5b8d132e 0%,transparent 35%),linear-gradient(112deg,#17131b 0%,#30113e 54%,#590078 100%);border:1px solid #4b2859;box-shadow:0 12px 28px #26112f24}
.hero:after{border-color:#91d50038}
.stat{background:linear-gradient(160deg,#fff 0%,#fbf9fc 100%)}
.stat:nth-child(2){border-top-color:#91d500}
.stat:nth-child(2) strong{color:#568900}
.panel,.card,.form{background:#fff;border-color:#e8e0ec}
.adoption-fill{background:linear-gradient(90deg,#75b900,#a3e52b)}
.adoption-fill.partial{background:linear-gradient(90deg,#7100a8,#b66bd0)}
@media(max-width:800px){.side{width:190px;min-width:190px;padding:18px 11px}.brand-logo-img{width:116px;max-width:116px}.main{padding:22px 18px}}

/* Navegação minimalista e painel de produtividade */
.side{background:linear-gradient(160deg,#17131b 0%,#281333 58%,#351342 100%);color:#f7f3fa;border-right:1px solid #452552;box-shadow:5px 0 22px #17101d18;padding:24px 16px;position:relative}
.side:before{content:"";position:absolute;left:0;top:0;width:4px;height:100%;background:linear-gradient(180deg,#91d500,#660099 65%,transparent)}
.brand{margin:2px 5px 36px}
.brand-logo-img{width:86px;max-width:86px;height:auto;margin:0 0 13px;background:transparent;padding:0;border:0;border-radius:0}
.brand small{color:#fff;font-size:9px;letter-spacing:1.3px;line-height:1.65;font-weight:800}
.side nav{gap:7px;margin-top:0}
.side nav a{display:flex;align-items:center;min-height:44px;padding:11px 13px;border:1px solid transparent;border-radius:8px;color:#fff;font-size:14px;font-weight:600;letter-spacing:.1px}
.side nav a:hover{background:#ffffff12;color:#fff;border-color:#ffffff16;box-shadow:none;transform:none}
.user{color:#cdbbd6;border-top:1px solid #ffffff20}
.user a{color:#a4df38}
.main{background:linear-gradient(135deg,#f8f6f9 0%,#f1edf4 100%)}
.productivity-grid{display:grid;grid-template-columns:minmax(230px,300px) 1fr;gap:22px;align-items:center}
.donut{width:190px;height:190px;border-radius:50%;margin:8px auto;background:conic-gradient(#91d500 0 var(--saved),#7100a8 var(--saved) 100%);display:grid;place-items:center;position:relative}
.donut:after{content:"";position:absolute;width:126px;height:126px;background:#fff;border-radius:50%}
.donut-center{z-index:1;text-align:center}
.donut-center strong{display:block;font-size:26px;color:#660099}
.donut-center span{font-size:11px;color:#77717d}
.metric-row{display:flex;justify-content:space-between;gap:12px;padding:12px 0;border-bottom:1px solid #eee8f1}
.metric-row:last-child{border:0}
.legend-line{display:flex;align-items:center;gap:8px;font-size:12px;color:#62586a;margin:8px 0}
.legend-swatch{width:10px;height:10px;border-radius:3px;display:inline-block}
@media(max-width:800px){.productivity-grid{grid-template-columns:1fr}.donut{width:160px;height:160px}.donut:after{width:106px;height:106px}}


/* Ajustes de legibilidade e formulários */
.side .brand small{color:#fff!important}
.side nav a{color:#fff!important}
.side nav a.active{background:#ffffff16;border-color:#ffffff20;color:#fff;box-shadow:inset 3px 0 0 #91d500}
.side nav a.active:hover{background:#ffffff1c;transform:none}
.brand-logo-img{width:86px!important;max-width:86px!important}
.form-page{max-width:980px}
.form-page>.back{font-size:12px;margin:0 0 16px;color:#7100a8}
.monitor-form{max-width:920px;margin:0;background:#fff;border:1px solid #e8e0ec;border-radius:18px;padding:0;overflow:hidden;box-shadow:0 12px 34px #2813330d}
.form-heading{padding:26px 30px 23px;background:linear-gradient(110deg,#fbf8fc,#f4edf8);border-bottom:1px solid #eee6f1}
.form-heading h2{font-size:23px;margin:8px 0 6px;color:#29232f}
.form-heading p,.form-section-title p{margin:0;color:#817887;font-size:12px;line-height:1.6}
.form-section{padding:23px 30px 25px;border-bottom:1px solid #f0ebf2}
.form-section.last{border-bottom:0}
.form-section-title{display:flex;align-items:flex-start;gap:12px;margin-bottom:15px}
.section-number{display:grid;place-items:center;flex:0 0 30px;height:30px;border-radius:9px;background:#f1e8f5;color:#7100a8;font-size:11px;font-weight:800}
.form-section-title h3{margin:1px 0 4px;font-size:15px;color:#33263a}
.fields{display:grid;grid-template-columns:1fr 1fr;gap:0 18px}
.field label{margin:9px 0 7px;color:#4a4050;font-size:12px;font-weight:700}
.field label b{color:#7100a8}
.monitor-form input,.monitor-form select,.monitor-form textarea{min-height:43px;border:1px solid #ded5e4;border-radius:9px;padding:11px 12px;background:#fdfcfe;color:#302837;transition:border-color .15s,box-shadow .15s}
.monitor-form input:focus,.monitor-form select:focus,.monitor-form textarea:focus{outline:none;border-color:#8c35ad;box-shadow:0 0 0 3px #7100a814;background:#fff}
.monitor-form textarea{resize:vertical;min-height:105px}
.form-actions{display:flex;justify-content:flex-end;align-items:center;gap:10px;padding:18px 30px;background:#fbf9fc;border-top:1px solid #eee8f1}
.form-actions .btn{min-width:145px;text-align:center;padding:12px 17px}
.form-actions .btn.alt{background:#f0ebf3;color:#594967;box-shadow:none}
@media(max-width:700px){.form-heading{padding:22px 19px}.form-section{padding:20px 19px}.fields{grid-template-columns:1fr}.form-actions{padding:16px 19px;flex-wrap:wrap}.form-actions .btn{flex:1}}


/* Tela de monitoramentos: visualização limpa e hierarquia de informação */
:root{--bg:#f7f6f8}
.main{background:#f7f6f8!important}
.monitor-list{width:100%;max-width:1320px}
.monitor-list-heading{display:flex;align-items:flex-end;justify-content:space-between;gap:18px;margin:30px 0 20px}
.monitor-list-heading h2{font-size:21px;line-height:1.25;margin:7px 0 6px;color:#29232f}
.monitor-list-heading p{margin:0;color:#77717d;font-size:13px;line-height:1.5}
.record-count{display:inline-flex;align-items:center;white-space:nowrap;border:1px solid #e8dced;background:#f3eaf7;color:#7100a8;padding:8px 13px;border-radius:30px;font-size:11px;font-weight:700}
.monitor-table-wrap{background:#fff;border:1px solid #e9e4eb;border-radius:15px;overflow-x:auto;box-shadow:0 5px 20px #21142a08}
.monitor-table{width:100%;min-width:790px;border-collapse:separate;border-spacing:0;text-align:left}
.monitor-table thead th{background:#fbfafc;color:#766b7d;font-size:10px;font-weight:800;letter-spacing:.65px;padding:17px 18px;border-bottom:1px solid #ece7ef;white-space:nowrap}
.monitor-table thead th:first-child{padding-left:23px}
.monitor-table tbody td{padding:17px 18px;border-bottom:1px solid #f0edf2;color:#4b4350;font-size:12px;vertical-align:middle}
.monitor-table tbody tr:last-child td{border-bottom:0}
.monitor-table tbody tr{transition:background .15s ease}
.monitor-table tbody tr:hover{background:#fcf9fd}
.monitor-table tbody td:first-child{padding-left:23px}
.gp-name{display:block;color:#302737;font-size:13px;font-weight:700}
.row-caption{display:block;margin-top:4px;color:#a19aa5;font-size:10px}
.cell-primary{color:#4c4351;font-weight:600;font-variant-numeric:tabular-nums}
.month-tag{display:inline-block;padding:6px 9px;background:#f5f0f7;border-radius:6px;color:#6f3987;font-size:11px;font-weight:700}
.project-count{display:inline-grid;place-items:center;min-width:27px;height:27px;padding:0 7px;background:#f1edf4;border-radius:8px;color:#55435f;font-weight:700}
.status-pill{display:inline-flex;align-items:center;gap:6px;white-space:nowrap;padding:6px 10px;border-radius:30px;font-size:10px;font-weight:700}
.status-pill:before{content:"";width:6px;height:6px;border-radius:50%;background:currentColor}
.status-pill.yes{background:#eef7e4;color:#4f8016}
.status-pill.partial{background:#f5eefa;color:#8545a1}
.status-pill.no{background:#fceeee;color:#a54f55}
.status-pill.pending{background:#f1eff3;color:#77717d}
.action-cell{text-align:right;white-space:nowrap;padding-right:22px!important}
.detail-link{display:inline-flex;align-items:center;gap:8px;color:#7100a8;font-size:11px;font-weight:800;padding:8px 11px;border-radius:8px;transition:background .15s ease}
.detail-link:hover{background:#f4eafa}
.detail-link span{font-size:15px}
.empty-state{background:#fff;border:1px dashed #dcd1e2;border-radius:15px;padding:48px 20px;text-align:center}
.empty-mark{width:40px;height:40px;margin:0 auto 13px;display:grid;place-items:center;background:#f2e9f6;border-radius:12px;color:#7100a8;font-size:22px}
.empty-state h3{margin:0 0 7px;color:#302737;font-size:16px}
.empty-state p{margin:0 0 18px;color:#817987;font-size:12px}
@media(max-width:700px){.monitor-list-heading{align-items:flex-start;flex-direction:column;margin-top:20px}.record-count{align-self:flex-start}.monitor-table-wrap{border-radius:12px}}
</style>
{% if session.get('user') %}<div class=shell><aside class=side><div class=brand><img src="{{url_for('brand_logo')}}" alt="IPNET by Vivo" class=brand-logo-img><small>AI GUIDES · MONITORAMENTO PMO</small></div><nav><a class="{{ 'active' if request.endpoint == 'home' else '' }}" href="{{url_for('home')}}">Visão geral</a><a class="{{ 'active' if request.endpoint in ['gps','gp_detail'] else '' }}" href="{{url_for('gps')}}">GPs</a><a class="{{ 'active' if request.endpoint in ['monitoramentos','novo','detalhe','projeto_novo','feedback'] else '' }}" href="{{url_for('monitoramentos')}}">Monitoramentos</a><a class="{{ 'active' if request.endpoint == 'indicadores' else '' }}" href="{{url_for('indicadores')}}">Indicadores</a><a class="{{ 'active' if request.endpoint == 'produtividade' else '' }}" href="{{url_for('produtividade')}}">Produtividade</a></nav><div class=user>{{session.get('user')}} · {{session.get('label')}}<br><a href="{{url_for('logout')}}">Sair</a></div></aside><main class=main><div class=top><div><span class=eyebrow>PMO · ADOÇÃO E ADERÊNCIA</span><h1>{{title}}</h1></div><a class=btn href="{{url_for('novo')}}">＋ Novo monitoramento</a></div>{% with msgs=get_flashed_messages(with_categories=true) %}{% for cat,msg in msgs %}<div class="flash {{cat}}">{{msg}}</div>{% endfor %}{% endwith %}{% block content %}{% endblock %}<footer>AI Guides · Monitoramento PMO · Ambiente interno</footer></main></div>{% else %}{% block public %}{% endblock %}{% endif %}</html>
"""
def page(title, body, **ctx):
    return render_template_string(BASE.replace("{% block content %}{% endblock %}", body).replace("{% block public %}{% endblock %}", ""), title=title, **ctx)

@app.route("/login",methods=["GET","POST"])
def login():
    if request.method=="POST":
        u=request.form.get("username","").strip(); p=request.form.get("password",""); user=users().get(u)
        if user and (p==user[0] or check_password_hash(user[0],p)):
            session["user"]=u; session["label"]=user[1]; return redirect(url_for("home"))
        flash("Usuário ou senha inválidos.","error")
    body="""<div style="max-width:390px;margin:12vh auto;background:white;padding:30px;border:1px solid #e9e5ef;border-radius:15px"><h2>AI Guides | PMO</h2><p class=muted>Acesso restrito à equipe de monitoramento.</p><form method=post><input type="hidden" name="csrf_token" value="{{ csrf_token() }}"><label>Usuário</label><input name=username required><label>Senha</label><input name=password type=password required><p><button class=btn>Entrar</button></p></form></div>"""
    return render_template_string("<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><style>"+BASE.split("<style>")[1].split("</style>")[0]+"</style>"+body)
@app.route("/brand-logo")
def brand_logo(): return send_from_directory(app.root_path, "staticipnet-logo.webp.png")

@app.route("/logout")
def logout(): session.clear(); return redirect(url_for("login"))

@app.route("/")
@auth
def home():
    month=date.today().strftime("%m/%Y"); rows=Monitoramento.query.filter_by(mes=month).all()
    body="""<section class=hero><span class=eyebrow style=color:#d9c8ee>PAINEL DE ACOMPANHAMENTO</span><h2>Monitoramento da adoção do AI Guides</h2><p>Registre demonstrações, feedbacks e acompanhe a evolução mensal.</p></section>
    <div class=stats><div class=stat><span>GPs ativos</span><strong>{{n}}</strong><small>Base de acompanhamento</small></div><div class=stat><span>GPs acompanhados</span><strong>{{distinct}}</strong><small>Reuniões realizadas em {{month}}</small></div><div class=stat><span>Projetos apresentados</span><strong>{{projects}}</strong><small>Exemplos registrados</small></div><div class=stat><span>Ações em aberto</span><strong>{{actions}}</strong><small>Pendentes ou em andamento</small></div></div>
    <section class=panel><div class=section><div><h3>Tempo economizado com AI Guides</h3><p class=muted>Comparativo entre o tempo informado antes e depois do uso do Gemini.</p></div><a class="btn alt" href="{{url_for('produtividade')}}">Registrar resultado</a></div><div class=productivity-grid><div><div class=donut style="--saved:{{saved_pct}}%"><div class=donut-center><strong>{{saved_hours}}h</strong><span>economizadas</span></div></div><div class=legend-line><span class=legend-swatch style="background:#91d500"></span>Tempo economizado</div><div class=legend-line><span class=legend-swatch style="background:#7100a8"></span>Tempo utilizado após AI Guides</div></div><div><div class=metric-row><span>Tempo antes do AI Guides</span><strong>{{before_hours}}h</strong></div><div class=metric-row><span>Tempo após AI Guides</span><strong>{{after_hours}}h</strong></div><div class=metric-row><span>Economia registrada</span><strong>{{saved_hours}}h</strong></div><p class=muted style="font-size:11px;margin-top:12px">Cálculo baseado em {{gain_count}} comparação(ões) cadastrada(s). Sem registros, os indicadores permanecem zerados.</p></div></div></section><section class=panel><h3>Resumo de {{month}}</h3><p class=muted>Uso confirmado: <b>{{usage}}</b> de {{count}} registros</p><p class=muted>Aderência confirmada: <b>{{adh}}</b> de {{count}} registros</p><p class=muted>Registros não verificados não são contabilizados como confirmação.</p></section>
    <div class=grid><section class=panel><div class=section style="margin:0 0 15px"><h3 style="margin:0">Adoção por GP</h3><span class=pill>Último registro</span></div><div class=adoption-list>{% for item in adoption %}<div class=adoption-row><span class=adoption-label>{{item.name}}</span><div class=adoption-track><div class="adoption-fill {{item.kind}}" style="width:{{item.value}}%"></div></div><span class=adoption-status>{{item.status}}</span></div>{% else %}<div class=empty>Os indicadores aparecerão após os primeiros monitoramentos.</div>{% endfor %}</div><p class=muted style="font-size:10px;margin-top:16px"><span class=legend-dot style="background:#9AD952"></span>Utilizando <span class=legend-dot style="background:#a96ac6;margin-left:12px"></span>Parcialmente <span class=legend-dot style="background:#c9c2cd;margin-left:12px"></span>Não utiliza / sem confirmação</p></section><section class=panel><h3>Evolução mensal</h3><p class=muted>Registros de uso confirmado por mês</p><div class=trend-grid>{% for t in trend %}<div class=trend-col><b style="font-size:11px">{{t.count}}</b><div class=trend-bar style="height:{{t.height}}%"></div><small>{{t.month}}</small></div>{% else %}<div class=empty>Sem dados históricos suficientes.</div>{% endfor %}</div></section></div>
    <section class=panel><h3>Últimos monitoramentos</h3>{% if recent %}<table><tr><th>GP</th><th>Data</th><th>Mês</th><th>Uso</th><th></th></tr>{% for m in recent %}<tr><td>{{m.gp.name}}</td><td>{{m.data.strftime('%d/%m/%Y')}}</td><td>{{m.mes}}</td><td>{{m.utilizacao}}</td><td><a class=back href="{{url_for('detalhe',mid=m.id)}}">Abrir →</a></td></tr>{% endfor %}</table>{% else %}<div class=empty>Nenhum monitoramento registrado ainda.</div>{% endif %}</section>"""
    adoption=[]
    for g in GP.query.filter_by(active=True).order_by(GP.name).all():
        latest=Monitoramento.query.filter_by(gp_id=g.id).order_by(Monitoramento.data.desc(),Monitoramento.id.desc()).first()
        if latest and latest.utilizacao=="Sim": value,kind,status=100,"","Utilizando"
        elif latest and latest.utilizacao=="Parcialmente": value,kind,status=55,"partial","Parcialmente"
        elif latest and latest.utilizacao=="Não": value,kind,status=0,"none","Não utiliza"
        else: value,kind,status=0,"none","Sem confirmação"
        adoption.append({"name":g.name,"value":value,"kind":kind,"status":status})
    trend=[]
    from collections import defaultdict
    monthly=defaultdict(int)
    for m in Monitoramento.query.order_by(Monitoramento.data.asc()).all():
        monthly[m.data.strftime("%m/%y")]+=1 if m.utilizacao=="Sim" else 0
    last_months=list(monthly.items())[-6:]
    max_count=max([v for _,v in last_months] or [1])
    for label,count_value in last_months: trend.append({"month":label,"count":count_value,"height":max(5,int(count_value/max_count*100))})
    gains=GanhoProdutividade.query.all()
    before_total=sum(x.minutos_antes for x in gains); after_total=sum(x.minutos_depois for x in gains); saved_total=max(0,before_total-after_total)
    saved_pct=round(saved_total/before_total*100) if before_total else 0
    return page("Visão geral",body,before_hours=round(before_total/60,1),after_hours=round(after_total/60,1),saved_hours=round(saved_total/60,1),saved_pct=saved_pct,gain_count=len(gains),n=GP.query.filter_by(active=True).count(),distinct=len({m.gp_id for m in rows if m.reuniao=="Realizado"}),projects=Projeto.query.count(),actions=Feedback.query.filter(Feedback.status.in_(["Pendente","Em andamento"])).count(),month=month,usage=sum(m.utilizacao=="Sim" for m in rows),adh=sum(m.aderencia=="Sim" for m in rows),count=len(rows),recent=Monitoramento.query.order_by(Monitoramento.data.desc()).limit(7).all(),adoption=adoption,trend=trend)

@app.route("/gps")
@auth
def gps():
    body="""<div class=section><div><h2>Gerentes de projetos</h2><p class=muted>Cadastro inicial dos GPs monitorados pelo PMO.</p></div><span class=pill>{{gps|length}} cadastrados</span></div><div class=gpgrid>{% for g in gps %}<a class=gpcard href="{{url_for('gp_detail',gid=g.id)}}"><span class=avatar>{{g.name.split()[0][0]}}{{g.name.split()[-1][0]}}</span><span><b>{{g.name}}</b><small>{{g.monitoramentos|length}} acompanhamento(s)</small></span></a>{% endfor %}</div>"""
    return page("GPs",body,gps=GP.query.order_by(GP.name).all())

@app.route("/gps/<int:gid>")
@auth
def gp_detail(gid):
    g=GP.query.get_or_404(gid); body="""<a class=back href="{{url_for('gps')}}">← Voltar para GPs</a><section class=panel><h2>{{g.name}}</h2><p class=muted>Histórico individual de monitoramento</p></section><div class=section><h2>Histórico</h2><a class=btn href="{{url_for('novo')}}">＋ Novo monitoramento</a></div>{% for m in history %}<a class=card style=display:block href="{{url_for('detalhe',mid=m.id)}}"><b>{{m.mes}}</b> · {{m.data.strftime('%d/%m/%Y')}}<p class=muted>{{m.projetos|length}} projeto(s) · AI Guides: {{m.utilizacao}}</p></a>{% else %}<div class=empty>Este GP ainda não possui monitoramentos.</div>{% endfor %}"""
    return page(g.name,body,g=g,history=Monitoramento.query.filter_by(gp_id=gid).order_by(Monitoramento.data.desc()).all())

@app.route("/monitoramentos")
@auth
def monitoramentos():
    rows=Monitoramento.query.order_by(Monitoramento.data.desc()).all()
    body="""<section class=monitor-list><div class=monitor-list-heading><div><span class=eyebrow>ACOMPANHAMENTO CONTÍNUO</span><h2>Histórico de monitoramentos</h2><p>Consulte os acompanhamentos realizados e acompanhe a evolução de cada GP.</p></div><span class=record-count>{{rows|length}} registro(s)</span></div>{% if rows %}<div class=monitor-table-wrap><table class=monitor-table><thead><tr><th>Gerente de projetos</th><th>Data</th><th>Mês de referência</th><th>Projetos</th><th>Utilização dos guias</th><th>Aderência</th><th></th></tr></thead><tbody>{% for m in rows %}<tr><td><strong class=gp-name>{{m.gp.name}}</strong><small class=row-caption>Gerente de projetos</small></td><td><span class=cell-primary>{{m.data.strftime('%d/%m/%Y')}}</span></td><td><span class=month-tag>{{m.mes}}</span></td><td><span class=project-count>{{m.projetos|length}}</span></td><td><span class="status-pill {{'yes' if m.utilizacao=='Sim' else 'partial' if m.utilizacao=='Parcialmente' else 'no' if m.utilizacao=='Não' else 'pending'}}">{{m.utilizacao}}</span></td><td><span class="status-pill {{'yes' if m.aderencia=='Sim' else 'partial' if m.aderencia=='Parcialmente' else 'no' if m.aderencia=='Não' else 'pending'}}">{{m.aderencia}}</span></td><td class=action-cell><a class=detail-link href="{{url_for('detalhe',mid=m.id)}}">Ver detalhes <span>→</span></a></td></tr>{% endfor %}</tbody></table></div>{% else %}<div class=empty-state><div class=empty-mark>＋</div><h3>Nenhum monitoramento registrado</h3><p>Quando você cadastrar o primeiro acompanhamento, ele aparecerá aqui.</p><a class=btn href="{{url_for('novo')}}">＋ Novo monitoramento</a></div>{% endif %}</section>"""
    return page("Monitoramentos",body,rows=rows)

@app.route("/monitoramentos/novo",methods=["GET","POST"])
@auth
def novo():
    gps=GP.query.filter_by(active=True).order_by(GP.name).all()
    if request.method=="POST":
        d=datetime.strptime(request.form["data"],"%Y-%m-%d").date(); mes=request.form.get("mes") or d.strftime("%m/%Y")
        m=Monitoramento(gp_id=int(request.form["gp_id"]),data=d,mes=mes,reuniao=request.form["reuniao"],utilizacao=request.form["utilizacao"],aderencia=request.form["aderencia"],observacoes=request.form.get("observacoes",""))
        db.session.add(m); db.session.commit(); flash("Monitoramento criado. Inclua os projetos apresentados e o feedback."); return redirect(url_for("detalhe",mid=m.id))
    body="""<div class=form-page><a class=back href="{{url_for('monitoramentos')}}">← Voltar para monitoramentos</a><form method=post class="form monitor-form"><input type="hidden" name="csrf_token" value="{{ csrf_token() }}"><div class=form-heading><span class=eyebrow>REGISTRO MENSAL · PMO</span><h2>Novo monitoramento</h2><p>Registre o acompanhamento do GP e a utilização dos AI Guides neste período.</p></div><div class=form-section><div class=form-section-title><span class=section-number>01</span><div><h3>Identificação</h3><p>Selecione o gerente de projetos e o período do acompanhamento.</p></div></div><div class=fields><div class=field><label>Gerente de projetos <b>*</b></label><select name=gp_id required>{% for g in gps %}<option value={{g.id}}>{{g.name}}</option>{% endfor %}</select></div><div class=field><label>Data do acompanhamento <b>*</b></label><input type=date name=data required value="{{today}}"></div><div class=field><label>Mês de referência <b>*</b></label><input name=mes placeholder="Ex.: 12/2026" value="{{month}}" required></div><div class=field><label>Status da reunião</label><select name=reuniao>{% for x in ['Realizado','Agendado','Reagendado','Não realizado'] %}<option>{{x}}</option>{% endfor %}</select></div></div></div><div class=form-section><div class=form-section-title><span class=section-number>02</span><div><h3>Adoção e aderência</h3><p>Indique como está a utilização dos guias e o alinhamento ao fluxo padrão.</p></div></div><div class=fields><div class=field><label>Está utilizando AI Guides?</label><select name=utilizacao>{% for x in ['A verificar','Sim','Parcialmente','Não'] %}<option>{{x}}</option>{% endfor %}</select></div><div class=field><label>Segue o fluxo padrão?</label><select name=aderencia>{% for x in ['A verificar','Sim','Parcialmente','Não','Não foi possível verificar'] %}<option>{{x}}</option>{% endfor %}</select></div></div></div><div class="form-section last"><div class=form-section-title><span class=section-number>03</span><div><h3>Observações</h3><p>Inclua pontos relevantes identificados pelo PMO durante o acompanhamento.</p></div></div><div class=field><label>Observações gerais</label><textarea name=observacoes rows=4 placeholder="Descreva feedbacks, dificuldades ou próximos passos..."></textarea></div></div><div class=form-actions><a class="btn alt" href="{{url_for('monitoramentos')}}">Cancelar</a><button class=btn type=submit>Salvar e continuar →</button></div></form></div>"""
    return page("Novo monitoramento",body,gps=gps,today=date.today().isoformat(),month=date.today().strftime("%m/%Y"))

@app.route("/monitoramentos/<int:mid>")
@auth
def detalhe(mid):
    m=Monitoramento.query.get_or_404(mid); f=m.feedbacks[0] if m.feedbacks else None
    body="""<a class=back href="{{url_for('monitoramentos')}}">← Voltar</a><section class=panel><div class=row><div><span class=eyebrow>{{m.mes}}</span><h2>{{m.gp.name}}</h2><p class=muted>{{m.data.strftime('%d/%m/%Y')}} · {{m.reuniao}}</p></div><span class=pill>Uso: {{m.utilizacao}}</span></div><p>Aderência ao fluxo: <b>{{m.aderencia}}</b></p><p class=preserve>{{m.observacoes}}</p></section>
    <section class=panel><div class=row><div><h2>Projetos apresentados</h2><p class=muted>Registre apenas os exemplos que o GP escolheu demonstrar.</p></div><a class=btn href="{{url_for('projeto_novo',mid=m.id)}}">＋ Adicionar projeto</a></div>{% for p in m.projetos %}<article class=project><div class=row><div><span class=eyebrow>PROJETO DEMONSTRADO</span><h3>{{p.nome}}</h3><small>{{p.cliente or 'Cliente não informado'}}</small></div><span class=pill>{{p.conversa}} conversa Gemini</span></div><div class=two><p>Contextualização: <b>{{p.contexto}}</b></p><p>Prompts: <b>{{p.prompts}}</b></p><p>Aplicação: <b>{{p.aplicacao}}</b></p><p>Validação: <b>{{p.validacao}}</b></p></div><p class=preserve>{{p.evidencia}}</p><form method=post action="{{url_for('projeto_excluir',pid=p.id)}}" onsubmit="return confirm('Excluir projeto?')"><input type="hidden" name="csrf_token" value="{{ csrf_token() }}"><button class="btn danger">Remover projeto</button></form></article>{% else %}<div class=empty>Nenhum projeto incluído.</div>{% endfor %}</section>
    <section class=panel><div class=row><h2>Feedback e ações do PMO</h2><a class="btn alt" href="{{url_for('feedback',mid=m.id)}}">{{'Editar feedback' if f else '＋ Registrar feedback'}}</a></div>{% if f %}<div class=two><div><label>Feedback do GP</label><p class=preserve>{{f.relato}}</p></div><div><label>Dificuldades</label><p class=preserve>{{f.dificuldades}}</p></div><div><label>Sugestões</label><p class=preserve>{{f.sugestoes}}</p></div><div><label>Ação do PMO</label><p class=preserve>{{f.acao}}</p><small>{{f.responsavel}} · {{f.status}}</small></div></div>{% else %}<p class=muted>Sem feedback registrado.</p>{% endif %}</section>
    <form method=post action="{{url_for('excluir',mid=m.id)}}" onsubmit="return confirm('Excluir este monitoramento e todos os dados associados?')"><input type="hidden" name="csrf_token" value="{{ csrf_token() }}"><button class="btn danger">Excluir monitoramento</button></form>"""
    return page("Detalhe do monitoramento",body,m=m,f=f)

@app.route("/monitoramentos/<int:mid>/projeto",methods=["GET","POST"])
@auth
def projeto_novo(mid):
    m=Monitoramento.query.get_or_404(mid)
    if request.method=="POST":
        p=Projeto(monitoramento=m,nome=request.form["nome"].strip(),cliente=request.form.get("cliente",""),conversa=request.form["conversa"],contexto=request.form["contexto"],prompts=request.form["prompts"],aplicacao=request.form["aplicacao"],validacao=request.form["validacao"],evidencia=request.form.get("evidencia",""))
        db.session.add(p); db.session.commit(); flash("Projeto apresentado registrado."); return redirect(url_for("detalhe",mid=mid))
    body="""<form method=post class=form><input type="hidden" name="csrf_token" value="{{ csrf_token() }}"><h2>Projeto apresentado</h2><p class=muted>{{m.gp.name}} · {{m.mes}}</p><div class=fields><div><label>Nome do projeto *</label><input name=nome required></div><div><label>Cliente (opcional)</label><input name=cliente></div>{% for name,label in [('conversa','Demonstrou conversa Gemini?'),('contexto','Contextualização'),('prompts','Prompts padronizados'),('aplicacao','Aplicação no projeto'),('validacao','Validação das respostas da IA')] %}<div><label>{{label}}</label><select name={{name}}>{% for x in (['A verificar','Sim','Parcialmente','Não'] if name=='conversa' else ['A verificar','Seguindo o padrão','Utilização parcial','Não está utilizando','Não se aplica']) %}<option>{{x}}</option>{% endfor %}</select></div>{% endfor %}<div class=full><label>Evidências e observações</label><textarea name=evidencia rows=5></textarea></div></div><p class=actions><a class="btn alt" href="{{url_for('detalhe',mid=m.id)}}">Cancelar</a><button class=btn>Salvar projeto</button></p></form>"""
    return page("Projeto apresentado",body,m=m)
@app.route("/projetos/<int:pid>/excluir",methods=["POST"])
@auth
def projeto_excluir(pid):
    p=Projeto.query.get_or_404(pid); mid=p.monitoramento_id; db.session.delete(p); db.session.commit(); flash("Projeto removido."); return redirect(url_for("detalhe",mid=mid))
@app.route("/monitoramentos/<int:mid>/feedback",methods=["GET","POST"])
@auth
def feedback(mid):
    m=Monitoramento.query.get_or_404(mid); f=m.feedbacks[0] if m.feedbacks else None
    if request.method=="POST":
        if not f: f=Feedback(monitoramento=m); db.session.add(f)
        f.relato=request.form.get("relato",""); f.dificuldades=request.form.get("dificuldades",""); f.sugestoes=request.form.get("sugestoes",""); f.acao=request.form.get("acao",""); f.responsavel=request.form.get("responsavel",""); f.status=request.form.get("status","Não necessária")
        prazo=request.form.get("prazo"); f.prazo=datetime.strptime(prazo,"%Y-%m-%d").date() if prazo else None
        db.session.commit(); flash("Feedback salvo."); return redirect(url_for("detalhe",mid=mid))
    body="""<form method=post class=form><input type="hidden" name="csrf_token" value="{{ csrf_token() }}"><h2>Feedback de {{m.gp.name}}</h2><p class=muted>{{m.mes}}</p><label>Feedback do GP</label><textarea name=relato rows=3>{{f.relato if f else ''}}</textarea><label>Dificuldades identificadas</label><textarea name=dificuldades rows=3>{{f.dificuldades if f else ''}}</textarea><label>Sugestões do GP</label><textarea name=sugestoes rows=3>{{f.sugestoes if f else ''}}</textarea><label>Ação ou apoio do PMO</label><textarea name=acao rows=3>{{f.acao if f else ''}}</textarea><div class=fields><div><label>Responsável</label><input name=responsavel value="{{f.responsavel if f else ''}}"></div><div><label>Prazo</label><input type=date name=prazo value="{{f.prazo.isoformat() if f and f.prazo else ''}}"></div><div><label>Status da ação</label><select name=status>{% for x in ['Não necessária','Pendente','Em andamento','Concluída'] %}<option {% if f and f.status==x %}selected{% endif %}>{{x}}</option>{% endfor %}</select></div></div><p class=actions><a class="btn alt" href="{{url_for('detalhe',mid=m.id)}}">Cancelar</a><button class=btn>Salvar feedback</button></p></form>"""
    return page("Feedback e ações",body,m=m,f=f)
@app.route("/monitoramentos/<int:mid>/excluir",methods=["POST"])
@auth
def excluir(mid):
    m=Monitoramento.query.get_or_404(mid); db.session.delete(m); db.session.commit(); flash("Monitoramento excluído."); return redirect(url_for("monitoramentos"))
@app.route("/indicadores")
@auth
def indicadores():
    rows=Monitoramento.query.order_by(Monitoramento.data.desc()).all(); projects=Projeto.query.all()
    body="""<div class=section><div><h2>Indicadores de adoção</h2><p class=muted>Consolidação dos registros; não representa avaliação de desempenho individual.</p></div></div><div class=stats><div class=stat><span>Monitoramentos</span><strong>{{rows|length}}</strong><small>Todos os períodos</small></div><div class=stat><span>Projetos apresentados</span><strong>{{projects|length}}</strong><small>Evidências demonstradas</small></div><div class=stat><span>Uso confirmado</span><strong>{{rows|selectattr('utilizacao','equalto','Sim')|list|length}}</strong><small>Registros marcados Sim</small></div><div class=stat><span>Aderência confirmada</span><strong>{{rows|selectattr('aderencia','equalto','Sim')|list|length}}</strong><small>Registros marcados Sim</small></div></div><section class=panel><h2>Projetos apresentados</h2>{% if projects %}<table><tr><th>Projeto</th><th>GP</th><th>Mês</th><th>Conversa Gemini</th><th>Aplicação</th></tr>{% for p in projects %}<tr><td>{{p.nome}}</td><td>{{p.monitoramento.gp.name}}</td><td>{{p.monitoramento.mes}}</td><td>{{p.conversa}}</td><td>{{p.aplicacao}}</td></tr>{% endfor %}</table>{% else %}<div class=empty>Os projetos aparecerão aqui quando forem registrados.</div>{% endif %}</section>"""
    return page("Indicadores",body,rows=rows,projects=projects)
@app.route("/produtividade",methods=["GET","POST"])
@auth
def produtividade():
    gps=GP.query.filter_by(active=True).order_by(GP.name).all()
    if request.method=="POST":
        atividade=request.form.get("atividade","").strip()
        before=int(request.form.get("minutos_antes","0")); after=int(request.form.get("minutos_depois","0"))
        if not atividade or before<=0 or after<0 or after>before:
            flash("Confira os dados: o tempo após deve ser menor ou igual ao tempo antes.","error")
        else:
            gp_id=request.form.get("gp_id")
            item=GanhoProdutividade(atividade=atividade,minutos_antes=before,minutos_depois=after,data=datetime.strptime(request.form.get("data"),"%Y-%m-%d").date(),gp_id=int(gp_id) if gp_id else None,observacao=request.form.get("observacao",""))
            db.session.add(item); db.session.commit(); flash("Comparação de produtividade registrada.","success"); return redirect(url_for("produtividade"))
    items=GanhoProdutividade.query.order_by(GanhoProdutividade.data.desc(),GanhoProdutividade.id.desc()).all()
    before_total=sum(x.minutos_antes for x in items); after_total=sum(x.minutos_depois for x in items); saved_total=max(0,before_total-after_total)
    pct=round(saved_total/before_total*100) if before_total else 0
    body="""<section class=panel><h2>Resultados de produtividade</h2><p class=muted>Registre o tempo médio gasto em uma atividade antes e depois do AI Guides. Use a mesma unidade (minutos) e compare tarefas equivalentes.</p><form method=post class=form><input type=hidden name=csrf_token value="{{csrf_token()}}"><div class=fields><div class=full><label>Atividade *</label><input name=atividade placeholder="Ex.: elaboração do status report" required></div><div><label>Tempo antes (minutos) *</label><input type=number name=minutos_antes min=1 required placeholder="Ex.: 90"></div><div><label>Tempo depois (minutos) *</label><input type=number name=minutos_depois min=0 required placeholder="Ex.: 30"></div><div><label>GP (opcional)</label><select name=gp_id><option value="">Não vincular a um GP</option>{% for g in gps %}<option value="{{g.id}}">{{g.name}}</option>{% endfor %}</select></div><div><label>Data da medição</label><input type=date name=data value="{{today}}" required></div><div class=full><label>Observação / fonte da estimativa</label><textarea name=observacao rows=2 placeholder="Ex.: média de três entregas semelhantes"></textarea></div></div><p class=actions><button class=btn>Salvar comparação</button></p></form></section><section class=panel><h3>Resumo consolidado</h3><div class=productivity-grid><div><div class=donut style="--saved:{{pct}}%"><div class=donut-center><strong>{{saved_hours}}h</strong><span>economizadas</span></div></div><div class=legend-line><span class=legend-swatch style="background:#91d500"></span>Tempo economizado</div><div class=legend-line><span class=legend-swatch style="background:#7100a8"></span>Tempo após AI Guides</div></div><div><div class=metric-row><span>Antes</span><strong>{{before_hours}}h</strong></div><div class=metric-row><span>Depois</span><strong>{{after_hours}}h</strong></div><div class=metric-row><span>Economia</span><strong>{{saved_hours}}h</strong></div><div class=metric-row><span>Redução do tempo</span><strong>{{pct}}%</strong></div></div></div></section><section class=panel><h3>Comparações cadastradas</h3>{% if items %}<table><tr><th>Atividade</th><th>GP</th><th>Antes</th><th>Depois</th><th>Economia</th><th>Data</th></tr>{% for x in items %}<tr><td>{{x.atividade}}</td><td>{{x.gp.name if x.gp else 'Geral'}}</td><td>{{x.minutos_antes}} min</td><td>{{x.minutos_depois}} min</td><td><b>{{x.minutos_antes-x.minutos_depois}} min</b></td><td>{{x.data.strftime('%d/%m/%Y')}}</td></tr>{% endfor %}</table>{% else %}<div class=empty>Cadastre a primeira comparação para começar a visualizar os ganhos.</div>{% endif %}</section>"""
    return page("Produtividade",body,gps=gps,items=items,today=date.today().isoformat(),before_hours=round(before_total/60,1),after_hours=round(after_total/60,1),saved_hours=round(saved_total/60,1),pct=pct)

@app.route("/health")
def health(): return {"status":"ok"}

if __name__=="__main__": app.run(host="0.0.0.0",port=int(os.getenv("PORT",5000)))
