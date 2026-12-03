#!/usr/bin/env python3
"""Genera la web estática (ES / EN / ZH) a partir de _fuente/datos/*.yaml.
Uso:  python3 _fuente/build.py   → escribe las páginas en la raíz del repositorio,
que es lo que Plesk publica en tacho.ulpgc.es.
"""
import yaml, shutil, pathlib, datetime
from jinja2 import Environment, FileSystemLoader, select_autoescape

R = pathlib.Path(__file__).parent
OUT = R.parent
S = yaml.safe_load(open(R / "datos/sitio.yaml", encoding="utf-8"))
P = yaml.safe_load(open(R / "datos/publicaciones.yaml", encoding="utf-8")) or []
D = yaml.safe_load(open(R / "datos/divulgacion.yaml", encoding="utf-8")) or []
D.sort(key=lambda d: d.get("año") or 0, reverse=True)
años_d = sorted({d["año"] for d in D if d.get("año")}, reverse=True)
C = yaml.safe_load(open(R / "datos/congresos.yaml", encoding="utf-8")) or []
C.sort(key=lambda c: c.get("año") or 0, reverse=True)
años_c = sorted({c["año"] for c in C if c.get("año")}, reverse=True)
invitadas = [c for c in C if c.get("ponencia_invitada")]
cstats = {"int": sum(c["ambito"] == "internacional" for c in C), "nac": sum(c["ambito"] == "nacional" for c in C),
          "com": sum(len(c.get("comunicaciones") or []) for c in C),
          "inv": sum(1 if isinstance(c["ponencia_invitada"], str) else len(c["ponencia_invitada"]) for c in invitadas)}
F = yaml.safe_load(open(R / "datos/formacion.yaml", encoding="utf-8")) or {}
UI = yaml.safe_load(open(R / "datos/textos_interfaz.yaml", encoding="utf-8"))
LANGS = {"es": "", "en": "en/", "zh": "zh/"}

# ordenar publicaciones: año y mes, más recientes primero
P.sort(key=lambda p: (p.get("año") or 0, p.get("mes") or 0), reverse=True)
for p in P:
    p["lineas"] = p.get("lineas") or []
    p["enlace"] = f"https://doi.org/{p['doi']}" if p.get("doi") else p.get("url")
conteo = {l["id"]: sum(l["id"] in p["lineas"] for p in P) for l in S["lineas"]}
divul = sorted(S.get("divulgacion") or [], key=lambda d: (str(d.get("fecha", "")).startswith("["), str(d.get("fecha") or "")), reverse=True)
años = sorted({p["año"] for p in P if p.get("año")}, reverse=True)

env = Environment(loader=FileSystemLoader(R / "plantillas"), autoescape=select_autoescape())

def t(v, lang):
    """Devuelve el texto del idioma; si no es un dict, el valor tal cual."""
    if isinstance(v, dict):
        return v.get(lang) or v.get("es") or ""
    return v or ""
env.filters["t"] = t

def anchos(nombre):
    """Anchos disponibles de una imagen en img/ (nombre-ANCHO.webp)."""
    return sorted(int(f.stem.rsplit("-", 1)[1]) for f in (R / "img").glob(f"{nombre}-*.webp"))
def jpg(nombre):
    f = sorted((R / "img").glob(f"{nombre}-*.jpg"))
    return f[0].name if f else None
env.globals.update(anchos=anchos, jpg=jpg)
MESES = {"es": "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split(),
         "en": "January February March April May June July August September October November December".split()}
def fecha(d, lang):
    import re
    m = re.fullmatch(r"(\d{4})-(\d{2})", str(d or ""))
    if m:  # solo año y mes, p. ej. 2025-05
        a, mm = m.group(1), int(m.group(2))
        return f"{a}年{mm}月" if lang == "zh" else f"{MESES[lang][mm-1]} {a}"
    return _fecha(d, lang)
env.filters["fecha"] = fecha
_fecha = lambda d, lang: (d.strftime("%d/%m/%Y") if lang == "es" else d.strftime("%Y-%m-%d") if lang == "zh" else d.strftime("%-d %b %Y")) if isinstance(d, (datetime.date,)) else (d or "")

# borrar solo lo generado (nunca _fuente ni .git)
for carpeta in ("img", "css", "js", "en", "zh"):
    if (OUT / carpeta).exists():
        shutil.rmtree(OUT / carpeta)
for f in OUT.glob("*.html"):
    f.unlink()
for carpeta in ("img", "css", "js"):
    shutil.copytree(R / carpeta, OUT / carpeta)

for lang, sub in LANGS.items():
    raiz = "../" if sub else ""
    ctx = dict(S=S, P=P, U=UI, lang=lang, raiz=raiz, sub=sub, LANGS=LANGS,
               conteo=conteo, años=años, divul=divul, D=D, años_d=años_d, C=C, años_c=años_c, F=F, com_doc=[c for c in C if __import__("re").search("InnoEduca|Docencia|Innovación Educativa", c["nombre"])], invitadas=invitadas, cstats=cstats,
               videos=[p for p in P if p.get("video")], video_doi={p["doi"]: p["video"] for p in P if p.get("video") and p.get("doi")}, recientes=P[:3])
    (OUT / sub).mkdir(exist_ok=True)
    for pag in ("index", "publicaciones", "divulgacion", "congresos"):
        html = env.get_template(f"{pag}.html").render(**ctx, pagina=pag)
        (OUT / sub / f"{pag}.html").write_text(html, encoding="utf-8")
print(f"Web generada en {OUT}: {len(P)} publicaciones, idiomas {', '.join(LANGS)}")
