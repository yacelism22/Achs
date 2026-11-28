"""Arma la base precargada de empresas ACHS para Achs Go (sin dotación).
Salida: carpeta e/ con 64 fragmentos JSON. Cada empresa queda indexada por SHA-256(sal|i|rut)
y cifrada con AES-GCM usando una llave derivada de su RUT: solo se lee consultando el RUT exacto."""
import pandas as pd, json, hashlib, hmac, os, base64, re, datetime, sys
from multiprocessing import Pool
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

SAL = "achs-go-base-2026-11"
NFRAG = 64
OUT = sys.argv[1] if len(sys.argv) > 1 else "e"
ITER = 2000
# Secreto para generar los códigos de activación: guárdalo en un lugar seguro. Con el mismo secreto los códigos no cambian de un mes a otro.
SEC_F = "secreto_codigos.txt"
if not os.path.exists(SEC_F): open(SEC_F, "w").write(os.urandom(32).hex())
SECRETO = bytes.fromhex(open(SEC_F).read().strip())
B32 = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"  # Crockford: sin I, L, O ni U
def codigo(rut):
    h = int.from_bytes(hmac.new(SECRETO, rut.encode(), hashlib.sha256).digest()[:8], "big") >> 14
    return "".join(B32[(h >> (5 * i)) & 31] for i in range(9, -1, -1))
def llave(args):
    rut, cod = args
    return hashlib.pbkdf2_hmac("sha256", cod.encode(), (SAL + "|k|" + rut).encode(), ITER, 32)

d = pd.read_csv("base.csv", dtype=str, keep_default_na=False)
d = d[d.BP_Rut != ""].copy()

CIIU = {
 "CONSTRUCCIÓN": "41", "COMERCIO AL POR MENOR, EXCEPTO EL COMERCIO DE VEHÍCULOS AUTOMOTORES Y MOTOCICLET": "47",
 "COMERCIO AL POR MAYOR Y EN COMISIÓN EXCEPTO EL COMERCIO DE VEHÍCULOS AUTOMOTORES": "46",
 "VENTA, MANTENIMIENTO Y REPARACIÓN DE VEHÍCULOS AUTOMOTORES Y MOTOCICLETAS; VENTA": "45",
 "TRANSPORTE POR VÍA TERRESTRE; TRANSPORTE POR TUBERÍAS": "49", "TRANSPORTE POR VÍA ACUÁTICA": "50", "TRANSPORTE POR VÍA AÉREA": "51",
 "ACTIVIDADES DE TRANSPORTE COMPLEMENTARIAS Y AUXILIARES; ACTIVIDADES DE AGENCIAS": "52", "CORREO Y TELECOMUNICACIONES": "61",
 "AGRICULTURA, GANADERÍA, CAZA Y ACTIVIDADES DE SERVICIOS CONEXOS": "01", "SILVICULTURA, EXTRACCIÓN DE MADERA Y ACTIVIDADES DE SERVICIOS CONEXAS": "02",
 "PESCA, EXPLOTACIÓN  CRIADEROS DE PECES Y GRANJAS PISCÍCOLAS; ACTIVIDADES DE SERV": "03",
 "HOTELES Y RESTAURANTES": "56", "ACTIVIDADES INMOBILIARIAS": "68", "HOGARES PRIVADOS CON SERVICIO DOMÉSTICO": "97",
 "SERVICIOS SOCIALES Y DE SALUD": "86", "ENSEÑANZA": "85", "ELABORACIÓN DE PRODUCTOS ALIMENTICIOS Y BEBIDAS": "10",
 "INFORMÁTICA Y ACTIVIDADES CONEXAS": "62", "ACTIVIDADES DE ASOCIACIONES N.C.P.": "94",
 "FABRICACIÓN DE PRODUCTOS ELABORADOS DE METAL, EXCEPTO MAQUINARIA Y EQUIPO": "25",
 "FABRICACIÓN DE MAQUINARIA Y EQUIPO N.C.P. ; LAS RESPECTIVAS REPARACIONES EN CADA": "28", "OTRAS ACTIVIDADES DE SERVICIOS": "96",
 "ALQUILER DE MAQUINARIA Y EQUIPO SIN OPERARIOS Y DE EFECTOS PERSONALES Y ENSERES": "77",
 "INTERMEDIACIÓN FINANCIERA, EXCEPTO LA FINANCIACIÓN DE PLANES DE SEGUROS Y DE PEN": "64", "ACTIVIDADES AUXILIARES DE LA INTERMEDIACIÓN FINANCIERA": "66",
 "FINANCIACIÓN DE PLANES DE SEGUROS Y DE PENSIONES, EXCEPTO LOS PLANES DE SEGURIDA": "65",
 "ACTIVIDADES DE ESPARCIMIENTO Y ACTIVIDADES CULTURALES Y DEPORTIVAS": "93", "CAPTACIÓN, DEPURACIÓN Y DISTRIBUCIÓN DE AGUA": "36",
 "EXPLOTACIÓN DE OTRAS MINAS Y CANTERAS": "08", "ACTIVIDADES DE EDICIÓN E IMPRESIÓN Y DE REPRODUCCIÓN DE GRABACIONES": "18",
 "ELIMINACIÓN DE DESPERDICIOS Y AGUAS RESIDUALES, SANEAMIENTO Y ACTIVIDADES SIMILA": "38",
 "PRODUCCIÓN DE MADERA Y FABRICACIÓN DE PRODUCTOS DE MADERA Y CORCHO, EXCEPTO MUEB": "16", "FABRICACIÓN DE MUEBLES; INDUSTRIAS MANUFACTURERAS N.C.P.": "31",
 "FABRICACIÓN DE MAQUINARIA Y APARATOS ELÉCTRICOS N.C.P.": "27", "EXTRACCIÓN, AGLOMERACIÓN DE CARBÓN DE PIEDRA, LIGNITO Y TURBA": "05",
 "FABRICACIÓN DE PRODUCTOS TEXTILES": "13", "FABRICACIÓN DE PRODUCTOS DE CAUCHO Y PLÁSTICO": "22", "FABRICACIÓN DE OTROS PRODUCTOS MINERALES NO METÁLICOS": "23",
 "SUMINISTRO DE ELECTRICIDAD, GAS, VAPOR Y AGUA CALIENTE": "35", "FABRICACIÓN DE INSTRUMENTOS MÉDICOS, ÓPTICOS Y DE PRECISIÓN Y FABRICACIÓN DE REL": "26",
 "FABRICACIÓN DE PRENDAS DE VESTIR; ADOBO Y TEÑIDO  DE PIELES": "14", "ADMINISTRACIÓN PÚBLICA Y DEFENSA; PLANES DE SEGURIDAD SOCIAL DE AFILIACIÓN OBLIG": "84",
 "RECICLAMIENTO": "38", "EXTRACCIÓN DE MINERALES METALÍFEROS": "07", "FABRICACIÓN DE METALES COMUNES": "24",
 "FABRICACIÓN DE OTROS TIPOS DE EQUIPO DE TRANSPORTE": "30", "FABRICACIÓN DE SUSTANCIAS Y PRODUCTOS QUÍMICOS": "20", "FABRICACIÓN DE PAPEL Y PRODUCTOS DEL PAPEL": "17",
 "ELABORACIÓN DE PRODUCTOS DEL TABACO": "12", "FABRICACIÓN DE EQUIPO Y APARATOS DE RADIO, TELEVISIÓN Y COMUNICACIONES": "26", "INVESTIGACIÓN Y DESARROLLO": "72",
 "CURTIDO Y ADOBO DE CUEROS; FABRICACIÓN DE MALETAS, BOLSOS DE MANO, ARTÍCULOS DE": "15",
 "FABRICACIÓN DE COQUE, PRODUCTOS DE LA REFINACIÓN DEL PETRÓLEO Y COMBUSTIBLE NUCL": "19",
 "FABRICACIÓN DE VEHÍCULOS AUTOMOTORES, REMOLQUES Y SEMIREMOLQUES": "29", "ORGANIZACIONES Y ÓRGANOS EXTRATERRITORIALES": "99",
 "EXTRACCIÓN DE PETRÓLEO CRUDO Y GAS NATURAL; SERVICIOS RELACIONADOS CON EXTRACCIÓ": "06",
 "FABRICACIÓN DE MAQUINARIA DE OFICINA, CONTABILIDAD E INFORMÁTICA": "26", "EXTRACCIÓN DE MINERALES DE URANIO Y TORIO": "07",
}
# El rubro ACHS afina la división cuando la actividad CIIU (Rev. 3) es demasiado amplia
RUBRO = {
 "CONTABILIDAD, AUDITORIA Y TENE": "69", "SERVICIOS JURIDICOS": "69", "SERVICIOS TECNICOS": "71", "SERVICIOS PRESTADOS A EMPRESAS": "82",
 "SERVICIOS PERSONALES NO CLASIF": "96", "HOTELES, CASAS DE HUESPEDES Y": "55", "INSTITUCIONES DE ASISTENCIA SO": "88",
 "FABRICACION DE BEBIDAS NO ALCO": "11", "FABRICACION DE CERVEZA Y MALTA": "11", "INDUSTRIAS VINICOLAS": "11", "DESTILACION, RECTIFICACION Y M": "11",
 "BIBLIOTECAS, MUSEOS, JARDINES": "91", "TEATROS Y SERVICIOS CONEXOS": "90", "PRODUCCION, DISTRIBUCION Y EXH": "59",
 "DEPOSITO Y ALMACENAJE": "52", "PELUQUERIAS Y SALONES DE BELLE": "96", "LAVANDERIA Y SERVICIOS DE LAVA": "96",
}
SECTOR_NULL = {"CONSTRUCCIÓN": "41", "COMERCIO AL POR MAYO": "46", "TRANSPORTE Y ALMACEN": "49", "ACTIVIDADES DE ALOJA": "56", "SUMINISTRO DE ELECTR": "35"}
REG = {"01": "Tarapacá", "02": "Antofagasta", "03": "Atacama", "04": "Coquimbo", "05": "Valparaíso", "06": "O'Higgins", "07": "Maule", "08": "Biobío",
       "09": "La Araucanía", "10": "Los Lagos", "11": "Aysén", "12": "Magallanes", "13": "Metropolitana", "14": "Los Ríos", "15": "Arica y Parinacota", "16": "Ñuble"}
MIN = {"de", "del", "la", "las", "los", "y", "el", "en", "al", "por", "a", "con", "e", "o", "sin", "para"}
def tit(s):
    s = re.sub(r"\s+", " ", (s or "").strip())
    if not s or s.lower() == "null": return ""
    out = []
    for i, w in enumerate(s.lower().split(" ")):
        out.append(w if (i and w in MIN) else w[:1].upper() + w[1:])
    return " ".join(out)
def limpia(s):
    s = re.sub(r"\s+", " ", (s or "").strip())
    return "" if s.lower() == "null" else s
def fecha(x):
    try: return (datetime.date(1899, 12, 30) + datetime.timedelta(days=int(float(x)))).isoformat()
    except Exception: return ""
def division(r):
    if r.Rubro in RUBRO and r.CIIU in ("OTRAS ACTIVIDADES EMPRESARIALES", "HOTELES Y RESTAURANTES", "SERVICIOS SOCIALES Y DE SALUD",
                                      "ELABORACIÓN DE PRODUCTOS ALIMENTICIOS Y BEBIDAS", "ACTIVIDADES DE ESPARCIMIENTO Y ACTIVIDADES CULTURALES Y DEPORTIVAS",
                                      "ACTIVIDADES DE TRANSPORTE COMPLEMENTARIAS Y AUXILIARES; ACTIVIDADES DE AGENCIAS", "OTRAS ACTIVIDADES DE SERVICIOS"):
        return RUBRO[r.Rubro]
    if r.CIIU == "OTRAS ACTIVIDADES EMPRESARIALES": return "70"
    if r.CIIU in CIIU: return CIIU[r.CIIU]
    return SECTOR_NULL.get(r.sector, "")

d["div"] = [division(r) for r in d.itertuples()]
d["casa"] = (d.Tipo_sucursal == "Casa Matriz").astype(int)
d = d.sort_values(["BP_Rut", "casa"], ascending=[True, False])
emp = {}
TRU, TAC = [], []
def cod(t, v):
    if not v: return -1
    if v not in t: t.append(v)
    return t.index(v)
for r in d.itertuples():
    rut = r.BP_Rut.strip().upper()
    e = emp.get(rut)
    if e is None:
        e = emp[rut] = {"r": limpia(r.Razon_social), "ru": cod(TRU, re.sub(r"\s*\(\d+\)\s*$", "", tit(r.Rubro))), "a": cod(TAC, tit(r.CIIU)), "d": r.div, "c": []}
    e["c"].append([r.BP_Sucursal, "C" if r.casa else "S", tit(r.Direccion), limpia(r.Numero), tit(r.Ciudad_comuna or r.Comuna), r.Regiones, fecha(r.Fecha_Vigencia_Sucursal)])

os.makedirs(OUT, exist_ok=True)
frags = [dict() for _ in range(NFRAG)]
COD = {rut: codigo(rut) for rut in emp}
with Pool(2) as pool: KEYS = dict(zip(emp.keys(), pool.map(llave, [(r, COD[r]) for r in emp], chunksize=2000)))
for rut, e in emp.items():
    idx = hashlib.sha256((SAL + "|i|" + rut).encode()).hexdigest()
    key = KEYS[rut]  # sin el código de activación no se puede descifrar
    iv = hashlib.sha256((SAL + "|v|" + rut).encode()).digest()[:12]  # llave única por RUT: el IV derivado no se repite con la misma llave
    ct = AESGCM(key).encrypt(iv, json.dumps(e, ensure_ascii=False, separators=(",", ":")).encode(), None)
    frags[int(idx[:2], 16) % NFRAG][idx[2:18]] = base64.b64encode(ct).decode()
tot = 0
for i, f in enumerate(frags):
    p = os.path.join(OUT, "%02x.json" % i)
    with open(p, "w") as fh: json.dump({"v": 1, "e": f}, fh, separators=(",", ":"))
    tot += os.path.getsize(p)
meta = {"empresas": len(emp), "centros": int(len(d)), "corte": "2026-11", "fragmentos": NFRAG, "bytes": tot,
        "sinDivision": int((d.drop_duplicates("BP_Rut")["div"] == "").sum()), "rubros": TRU, "actividades": TAC, "kdf": {"alg": "PBKDF2-SHA256", "iter": ITER}}
json.dump(meta, open(os.path.join(OUT, "meta.json"), "w"))
print(meta)
# muestras para pruebas (no se publican)
json.dump({k: emp[k] for k in list(emp)[:3] + [x for x in emp if len(emp[x]["c"]) > 3][:2]}, open("muestras.json", "w"), ensure_ascii=False, indent=1)

# Excel privado con los códigos para repartir por experto (NO se publica ni va en la app)
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
cm = d[d.casa == 1].drop_duplicates("BP_Rut").set_index("BP_Rut")
wb = Workbook(); ws = wb.active; ws.title = "Códigos"
ws.append(["RUT", "Razón social", "Rubro ACHS", "Comuna casa matriz", "Región", "Sede ACHS", "Cartera experto PRE", "Cartera experto pyme SVE", "Centros", "Código de activación"])
for rut, e in emp.items():
    x = cm.loc[rut] if rut in cm.index else None
    c = COD[rut]
    ws.append([rut, e["r"], TRU[e["ru"]] if e["ru"] >= 0 else "", tit(x.Ciudad_comuna) if x is not None else "", REG.get(x.Regiones, "") if x is not None else "",
               tit(x.Sede) if x is not None else "", (x.codigo_cartera_experto_pre if x is not None else ""), (x.cartera_experto_pyme_sve if x is not None else ""), len(e["c"]), c[:5] + "-" + c[5:]])
for cell in ws[1]: cell.font = Font(bold=True, color="FFFFFF"); cell.fill = PatternFill("solid", fgColor="004C14")
for col, w in zip("ABCDEFGHIJ", [13, 42, 30, 20, 18, 18, 18, 22, 9, 16]): ws.column_dimensions[col].width = w
ws.freeze_panes = "A2"; ws.auto_filter.ref = ws.dimensions
wb.save("codigos-activacion-achs-go-2026-11.xlsx")
MU = json.load(open("muestras.json")); json.dump({k: COD[k] for k in MU}, open("muestras_cod.json", "w"))
print("codigos ok")
