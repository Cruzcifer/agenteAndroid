"""
Agente de Trading Macro Pro - Dashboard Institucional v3.14
---------------------------------------------------------
Cambios v3.14 (ajuste de entradas 15m):
  * Umbral de confirmación 15m reducido de 70 a 65 puntos en vivo y backtest.
  * El backtest y la confirmación en vivo comparten el mismo umbral configurable.
  * Se mantienen los vetos por BOS contrario, divergencia RSI opuesta/conflictiva y conflicto MFI-OBV.

Cambios v3.13 (precisión y validación):
  * Filtro 4H reforzado: ADX >=25 o ADX >=18 con pendiente ascendente; aplicado en vivo y backtest.
  * Backtest causal con confirmación 15m >=65, restringido a la ventana intradía disponible (~60 días).
  * Walk-forward cronológico 60/20/20 para separar calibración, validación y test final.
  * Tabla de acierto/expectativa observados por banda de score; no se presenta como probabilidad individual.
  * Se conservan el motor común evaluar_confluencia, score por bloques y diario con versión/score 15m.
  * Limitaciones explícitas: macro histórico neutral, divergencias históricas no simuladas.

Cambios vs v3.11:
  * Confirmación 15m calculada para todos los activos del radar, aunque 1H esté en ESPERA.
  * El score 15m se muestra como SIN DATOS cuando no hay velas suficientes o los datos están atrasados.
  * El filtro 15m solo bloquea una señal direccional cuando está activada la opción requerir_15m; 1H y 4H mantienen su autorización obligatoria.

Cambios vs v3.10:
  * Filtro diario graduado: la tendencia 1D (EMA50/EMA200) sigue dando ALCISTA/BAJISTA/NEUTRAL, pero el bloque
    de 20 puntos se gradúa por la pendiente de la EMA50 diaria (a favor 100%, plana 50%, en contra 25%).
  * Corrección del denominador: el bloque de estructura (BOS/MSS + divergencia RSI, 10 pts) ahora entra
    en el máximo alcanzable: 15+20+15+12+10+6+3+18+10 = 109.
  * evaluar_confluencia devuelve el aporte bruto de cada bloque ("bloques").
  * Diario enriquecido: guarda versión del modelo, tendencia 1D y su peso, filtro 4H, score 15m, estructura,
    score, bloques (JSON), ATR%, estado de mercado y pre-apertura. Migración automática de la tabla.
  * Pestaña Diario: desgloses por versión, tendencia 1D, calidad de la tendencia 1D, filtro 4H y estructura,
    y rendimiento por bloque (a favor vs resto).

Cambios vs v3.8:
  * Score direccional con denominador fijo de 109 puntos; macro neutral y volumen ausente no inflan la nota.
  * Pesos revisados para reducir doble conteo entre momentum y volumen.
  * BOS/MSS y divergencias regulares incorporados al puntaje estructural.
  * ADX deja de asignar dirección cuando +DI y -DI están prácticamente empatados.
  * Penalización RSI extrema solo cuando el MACD confirma desaceleración.

Cambios vs v3.7:
  * Activación inmediata de señales al abrir EE.UU. con las últimas velas 1H válidas, sin esperar el cierre de la primera vela.
  * Corrección: ticker " ENEL.IT" corregido a "ENEL.MI" (Borsa Italiana sin espacio).
  * Corrección: eliminadas duplicaciones de SLV y URA entre categorías; "NRL" reemplazado por materias primas reales (CPER, DBA).
  * Modelo Groq: eliminado modelo inexistente "openai/gpt-oss-120b" del fallback de LLM.
  * Extracción JSON: parser con balanceo de llaves para evitar fallos por regex glotona con respuestas extensas.
  * Rendimiento: descarga en paralelo con ThreadPoolExecutor(max_workers=8) en el barómetro macro.
  * Reutilización: cálculo de ATR compartido en ADX para eliminar cálculos redundantes de rango verdadero.
  * Modularidad: helper _pivot_points() compartido por la detección de divergencias.
  * Robustez: condición corregida en trampa de absorción y función determinar_estructura() explícita.
  * UI/UX: distancias porcentuales a Stop Loss y Take Profit visibles en operaciones y radiografía con SL/TP y volumen.

Cambios vs v3.6:
  * Validación OHLCV, OBV y veto ante conflicto direccional MFI-OBV.
  * Divergencias regulares/ocultas en RSI, MACD, MFI y OBV; contexto de régimen por activo.
  * Detección de falsas rupturas, barridos de liquidez, BOS/MSS, bandas de confluencia y filtro 15m opcional.
  * Proxy relativo HYG-IEF y rendimiento del diario desglosado por régimen.

Cambios vs v3.5:
  * Detección de feriados por datos: mercado "abierto" por calendario pero sin ninguna vela hoy
    pasada la apertura -> estado FERIADO (la señal se pausa).
  * Aviso de resultado obsoleto: el análisis queda guardado en sesión; ahora se muestra su hora
    (Santiago) y se avisa si el estado de algún mercado cambió desde entonces.

Cambios vs v3.4 (índices):
  * Opción "Índices EE.UU. con futuros" (ES=F, NQ=F, RTY=F): sesión CME casi 24h
    (dom 18:00 ET -> vie 17:00 ET, pausa diaria 17:00-18:00 ET) en vez del horario de la bolsa de contado.

Cambios vs v3.3 (Forex):
  * Unidades/lotes correctos en pares USD-base (USDJPY, USDCAD).
  * Apalancamiento máximo propio para Forex.
  * Sesgo macro de divisas: fuerza del USD (nivel + pendiente del DXY), apetito por riesgo (AUD, JPY)
    y peso reducido en EURUSD (el DXY es ~57% EUR: duplicaba la tendencia 1D).
  * Bloqueo por noticias de alto impacto (FMP + NFP recurrente) y filtro de rollover 16:45-17:30 NY.

Cambios vs v3.2 (antigüedad de vela y cierres de mercado):
  * Calendario de sesiones por activo (EE.UU., Madrid, Londres, Tokio, HK, Forex, Cripto 24/7).
  * La antigüedad se mide contra la vela que DEBERÍA existir: se distingue
    EN SESIÓN / RETRASO DE DATOS / CERRADO / APERTURA (sin vela nueva).
  * La última vela de la sesión (p. ej. 15:30-16:00 en EE.UU.) ya no se descarta por "abierta".
  * Opción de plan pre-apertura, y hora de reapertura en tu zona horaria.

Cambios vs v3.1 (análisis de indicadores):
  * Pendientes por regresión lineal multi-vela, normalizadas (ATR/vela, puntos/vela, %/vela)
    con zona muerta: ya no basta con "> 0" para puntuar.
  * Todas las pendientes son DIRECCIONALES (ADX y volatilidad ya no sesgan a largo).
  * Máximo alcanzable calculado por bloques (el 83 anterior no coincidía con los puntos reales).
  * Backtest idéntico al análisis en vivo (antes calculaba la pendiente de la pendiente).
  * Rebotes confirmados con pendiente de MACD + RSI (3 velas) en vez de 1 vela.
  * Pendientes visibles en el Radar y la Radiografía.
"""
import html
import hmac
import shutil
from io import StringIO
import json
import os
import sqlite3
import time
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone, time as dtime
from pathlib import Path
from zoneinfo import ZoneInfo
from email.utils import parsedate_to_datetime

import numpy as np
import pandas as pd
import requests
import streamlit as st
import yfinance as yf
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from transformers import pipeline

load_dotenv()

st.set_page_config(
    page_title="Agente de Trading Macro Pro",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

USD = "&#36;"  # evita que st.markdown interprete $ como LaTeX
# En cloud, DB_PATH apunta al disco persistente montado por el proveedor.
_APP_DIR = Path(__file__).resolve().parent
_DB_SEED = _APP_DIR / "diario_senales.db"
DB_PATH = os.getenv("DB_PATH", str(_DB_SEED))
Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
if Path(DB_PATH).resolve() != _DB_SEED.resolve() and not Path(DB_PATH).exists() and _DB_SEED.exists():
    shutil.copy2(_DB_SEED, DB_PATH)

# Acceso privado: configurar APP_PASSWORD como secreto del servidor.
_APP_PASSWORD = os.getenv("APP_PASSWORD", "")
if not _APP_PASSWORD:
    st.error("Falta configurar APP_PASSWORD en las variables seguras del servidor.")
    st.stop()
if not st.session_state.get("authenticated", False):
    st.title("⚡ Agente de Trading Macro Pro")
    st.caption("Acceso privado al panel de análisis")
    with st.form("login_form", clear_on_submit=False):
        _password_input = st.text_input("Contraseña de acceso", type="password")
        _login_submit = st.form_submit_button("Ingresar", use_container_width=True)
    if _login_submit:
        if hmac.compare_digest(_password_input, _APP_PASSWORD):
            st.session_state["authenticated"] = True
            st.rerun()
        else:
            st.error("Contraseña incorrecta.")
    st.stop()
SQLITE_TIMEOUT_S = 30
# Cambia esta versión CADA VEZ que modifiques reglas de puntuación o filtros:
# el diario la guarda en cada señal para poder comparar versiones en vivo.
VERSION_MODELO = "v3.14"
UMBRAL_CONFIRMACION_15M = 65
SETUPS = ["TENDENCIA (CONTINUACIÓN)", "RUPTURA / SQUEEZE", "REBOTE / AGOTAMIENTO"]

# ==========================================
# CATEGORÍAS Y ACTIVOS
# ==========================================
CATEGORIAS = {
    "🪙 Criptomonedas": {
        "clase": "riesgo",
        "activos": ["BTC-USD", "ETH-USD", "SOL-USD", "AVAX-USD", "SUI20947-USD", "NEAR-USD", "LINK-USD","DOGE-USD", "AAVE-USD", "RENDER-USD", "PYTH-USD", "TRX-USD" ,"MARA"]
    },
    "📈 Índices Globales": {
        "clase": "riesgo",
        "activos": ["^GSPC", "^NDX", "^RUT", "^IBEX", "^FTSE", "^N225", "^GDAXI", "FTSEMIB.MI", "^HSI"]
    },
    "💻 Tecnología & Chips (Semis)": {
        "clase": "riesgo",
        "activos": ["NFLX", "INTC", "FTNT","CHKP","CSCO","MXL", "NOW", "SMH","COIN" ,"QCOM" ,"ARM" ,"NVDA" , "BOTZ" , "TSLA" , "HOOD","SPXC","ANT", "PLTR", "MU", "SONY"]
    },
    "🏗️ Infraestructura IA & Energía": {
        "clase": "riesgo",
        "activos": ["SMCI", "VRT", "OKLO", "CRWV", "BE"]
    },
    "🇨🇳 China & E-commerce": {
        "clase": "riesgo",
        "activos": ["FXI", "PDD","2823.HK"]
    },
    "🛡️ Sectores Defensivos & Refugio": {
        "clase": "defensivo",
        "activos": ["XLV", "XLP", "XLU", "O", "JNJ","KO","PG","DX-Y.NYB","EYPT", "NEE","ENEL.MI" , "BNDX"]
    },
    "💎 Materias Primas & Metales": {
        "clase": "neutral",
        "activos": ["SLV", "COPX", "URA","NLR", "SQM", "GDX"]
    },
    "👟 Consumo & Retail": {
        "clase": "riesgo",
        "activos": ["NKE", "LULU", "AMZN", "UBER","COST", "HD", "SBUX", "DIS", "ABNB", "BKNG" ,"KHC"]
    },
    "💱 Forex (Divisas)": {
        "clase": "forex",
        "activos": ["EURUSD=X", "GBPUSD=X", "USDJPY=X", "AUDUSD=X", "USDCAD=X" ,"NZDUSD=X"]
    },
    "🏢 Crecimiento & Especiales": {
        "clase": "riesgo",
        "activos": ["NU", "MP", "ZTS", "NVO" ,"BNTX","BBNX", "PHM.MC" , "PFE"],
    },
    "🏦 Financiero & Pagos": {  # NUEVA
        "clase": "riesgo",
        "activos": ["JPM", "V", "PYPL", "XLF", "BRK-B"],
    }
}

TICKER_CAT = {t: cat for cat, v in CATEGORIAS.items() for t in v["activos"]}

CLASE_ACTIVO = {
    "DX-Y.NYB": "usd",
    "GLD": "defensivo",
    "TLT": "defensivo",
    "ENEL.MI": "defensivo",
    "SLV": "neutral",
    "COPX": "neutral",
    "CPER": "neutral",
    "DBA": "neutral"
}

# Relación del par con el USD: +1 sube cuando el USD se fortalece, -1 baja.
FOREX_USD = {"EURUSD=X": -1, "GBPUSD=X": -1, "USDJPY=X": 1, "AUDUSD=X": -1, "USDCAD=X": 1}

# Coste de ida y vuelta (spread + comisión + slippage) en % del precio, por tipo.
COSTE_PCT = {"cripto": 0.10, "forex": 0.02, "indice": 0.05, "accion": 0.06}


def tipo_instrumento(ticker: str) -> str:
    if ticker.endswith("=F"):
        return "indice"
    if ticker.endswith("-USD"):
        return "cripto"
    if ticker.endswith("=X"):
        return "forex"
    if ticker.startswith("^"):
        return "indice"
    return "accion"


def es_accion(ticker: str) -> bool:
    return tipo_instrumento(ticker) == "accion"


def get_secret(name: str, default: str = "") -> str:
    v = os.getenv(name)
    if v:
        return v
    try:
        return st.secrets.get(name, default)
    except Exception:
        return default


# ==========================================
# ESTILOS CSS
# ==========================================
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem; font-weight: 800;
        background: linear-gradient(90deg, #1E88E5, #00C853);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        text-align: center; margin-bottom: 0.2rem;
    }
    .sub-header { text-align: center; color: #78909c; font-size: 0.95rem; margin-bottom: 1.2rem; }
    .barometer-card {
        background: #1e222d; border-radius: 8px; padding: 12px 16px;
        border: 1px solid #2a2e39; text-align: center; color: #e0e0e0;
    }
    .barometer-title { font-size: 0.8rem; color: #90a4ae; text-transform: uppercase; letter-spacing: 0.5px; }
    .barometer-value { font-size: 1.4rem; font-weight: bold; margin: 4px 0; }
    .card-trade {
        padding: 1.2rem; border-radius: 8px; margin-bottom: 1rem;
        background: #1a1e29; border: 1px solid #2d3345; box-shadow: 0 4px 6px rgba(0,0,0,0.15);
    }
    .card-long { border-left: 6px solid #00c853; }
    .card-short { border-left: 6px solid #ff5252; }
    .card-rebote { border-left: 6px solid #ffa726; }
    .card-squeeze { border-left: 6px solid #ab47bc; }
    .badge {
        display: inline-block; padding: 3px 8px; border-radius: 4px;
        font-size: 0.75rem; font-weight: 700; text-transform: uppercase; margin-right: 6px;
    }
    .badge-long { background: rgba(0, 200, 83, 0.2); color: #00e676; border: 1px solid #00c853; }
    .badge-short { background: rgba(255, 82, 82, 0.2); color: #ff5252; border: 1px solid #ff1744; }
    .badge-rebote { background: rgba(255, 167, 38, 0.2); color: #ffa726; border: 1px solid #fb8c00; }
    .badge-squeeze { background: rgba(171, 71, 188, 0.2); color: #ce93d8; border: 1px solid #ab47bc; }
    .tag-reason {
        display: inline-block; background: #252a38; color: #cfd8dc; padding: 2px 7px;
        border-radius: 3px; font-size: 0.78rem; margin: 2px; border: 1px solid #374151;
    }
    .radar-shell { color: #d9e2ec; font-size: 0.76rem; }
    .radar-section-label {
        color: #aeb8c4; font-size: 0.78rem; font-weight: 700;
        margin: 0.45rem 0 0.28rem; letter-spacing: 0.01em;
    }
    .radar-stat-grid {
        display: grid; grid-template-columns: repeat(5, minmax(0, 1fr));
        gap: 6px; margin: 0.25rem 0 0.55rem;
    }
    .radar-stat {
        background: #202020; border: 1px solid #2c2c2c; border-radius: 5px;
        padding: 6px 9px; min-height: 42px;
    }
    .radar-stat-label { color: #a4a4a4; font-size: 0.64rem; }
    .radar-stat-value { color: #f2f4f7; font-size: 1rem; font-weight: 800; line-height: 1.1; }
    .radar-stat-value.green { color: #46d18b; }
    .radar-stat-value.red { color: #ff6b6b; }
    .radar-stat-value.orange { color: #f4b860; }
    .radar-heatmap { margin: 0.15rem 0 0.6rem; }
    .radar-heatmap-row { margin: 0.28rem 0; }
    .radar-heatmap-label { color: #777f89; font-size: 0.62rem; margin-bottom: 3px; }
    .radar-tiles {
        display: grid; grid-template-columns: repeat(auto-fit, minmax(68px, 1fr));
        gap: 4px;
    }
    .radar-tile {
        min-height: 31px; padding: 4px 6px; border-radius: 4px;
        border: 1px solid rgba(255,255,255,0.06); line-height: 1.05;
    }
    .radar-tile strong { display: block; color: #e9eef3; font-size: 0.66rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .radar-tile span { color: #d9e2ec; font-size: 0.68rem; font-weight: 700; }
    .radar-tile.pos { background: #123c32; }
    .radar-tile.neg { background: #3d2022; }
    .radar-tile.flat { background: #292929; }
    .radar-scale { display: flex; justify-content: space-between; color: #737b85; font-size: 0.58rem; border-top: 1px solid #303030; padding-top: 3px; }
    .radar-strength-grid {
        display: grid; grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 6px; margin: 0.25rem 0 0.75rem;
    }
    .radar-strength-card {
        background: #1c1c1c; border: 1px solid #383838; border-radius: 7px;
        padding: 8px; min-height: 66px;
    }
    .radar-strength-head { display: flex; justify-content: space-between; gap: 4px; align-items: center; }
    .radar-strength-head strong { color: #f3f5f7; font-size: 0.72rem; }
    .radar-badge { border-radius: 8px; padding: 1px 5px; font-size: 0.56rem; }
    .radar-badge.long { color: #00d084; background: #0d351f; }
    .radar-badge.short { color: #ff6b6b; background: #421f21; }
    .radar-badge.wait { color: #c4c4c4; background: #343434; }
    .radar-strength-score { color: #f4f5f6; font-size: 1.15rem; font-weight: 800; margin-top: 4px; }
    .radar-strength-meta { color: #8f969e; font-size: 0.58rem; }
    .radar-alignment { color: #53d58d; font-size: 0.7rem; letter-spacing: 0.08em; margin-top: 2px; }
    .radar-alignment.down { color: #ff6b6b; }
    @media (max-width: 760px) {
        /* Adaptación móvil Android: conserva el motor y reorganiza solo la presentación. */
        .radar-stat-grid, .radar-strength-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        .block-container { padding: 0.75rem 0.65rem 2rem 0.65rem !important; }
        [data-testid="stHeader"] { height: 2.6rem; }
        [data-testid="stAppViewContainer"] .main .block-container { max-width: 100% !important; }
        h1 { font-size: 1.55rem !important; line-height: 1.2 !important; }
        h2 { font-size: 1.3rem !important; }
        h3 { font-size: 1.1rem !important; }
        .main-header { font-size: 1.55rem; }
        .sub-header { font-size: 0.82rem; margin-bottom: 0.8rem; }
        [data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; gap: 0.45rem !important; }
        [data-testid="stHorizontalBlock"] > [data-testid="column"] {
            min-width: min(100%, 145px) !important;
            flex: 1 1 145px !important;
        }
        [data-testid="stMetric"] { padding: 0.55rem !important; }
        [data-testid="stMetricValue"] { font-size: 1.25rem !important; }
        [data-testid="stTabs"] [role="tablist"] {
            gap: 0.2rem; overflow-x: auto !important; flex-wrap: nowrap !important;
            scrollbar-width: thin; padding-bottom: 0.25rem;
        }
        [data-testid="stTabs"] button[role="tab"] {
            flex: 0 0 auto !important; white-space: nowrap !important;
            font-size: 0.78rem !important; padding: 0.45rem 0.6rem !important;
        }
        [data-testid="stDataFrame"] { max-width: 100%; overflow-x: auto; }
        [data-testid="stButton"] button, [data-testid="stDownloadButton"] button,
        [data-testid="stFormSubmitButton"] button { min-height: 2.7rem; width: 100%; }
        [data-testid="stSelectbox"], [data-testid="stMultiSelect"],
        [data-testid="stNumberInput"], [data-testid="stSlider"] { width: 100%; }
        .card-trade { padding: 0.85rem; }
        .radar-tile strong { font-size: 0.7rem; }
        .radar-tile span { font-size: 0.72rem; }
    }
    @media (max-width: 420px) {
        .radar-stat-grid, .radar-strength-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        .block-container { padding-left: 0.45rem !important; padding-right: 0.45rem !important; }
        [data-testid="stMetricValue"] { font-size: 1.1rem !important; }
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# MODELOS DE IA
# ==========================================
MODELOS_LLM = ["llama-3.3-70b-versatile", "llama-3.1-8b-instant", "llama3-70b-8192"]


def invocar_llm(mensajes):
    """Fallback real entre modelos: el error aparece al invocar, no al instanciar."""
    api_key = get_secret("GROQ_API_KEY")
    if not api_key:
        return None
    for m in MODELOS_LLM:
        try:
            return ChatGroq(model=m, temperature=0.1, api_key=api_key).invoke(mensajes)
        except Exception as e:
            print(f"LLM {m} falló: {e}")
            continue
    return None


@st.cache_resource
def cargar_finbert():
    try:
        return pipeline("text-classification", model="ProsusAI/finbert", top_k=None)
    except Exception as e:
        print(f"Error cargando FinBERT: {e}")
        return None


classifier_finbert = cargar_finbert()

# ==========================================
# UTILIDADES
# ==========================================
def ajustar_decimales(valor: float) -> float:
    if valor is None or np.isnan(valor):
        return 0.0
    v = abs(float(valor))
    if v == 0:
        return 0.0
    if v < 0.001:
        return round(float(valor), 6)
    if v < 10:
        return round(float(valor), 4)
    if v < 100:
        return round(float(valor), 3)
    return round(float(valor), 2)


def extraer_json(texto):
    """Extrae el primer bloque JSON válido balanceando llaves '{' y '}'."""
    if not isinstance(texto, str):
        return None
    start = texto.find("{")
    while start != -1:
        profundidad = 0
        en_comillas = False
        escape = False
        for i in range(start, len(texto)):
            c = texto[i]
            if escape:
                escape = False
                continue
            if c == "\\":
                escape = True
                continue
            if c == '"':
                en_comillas = not en_comillas
                continue
            if not en_comillas:
                if c == "{":
                    profundidad += 1
                elif c == "}":
                    profundidad -= 1
                    if profundidad == 0:
                        try:
                            return json.loads(texto[start : i + 1])
                        except json.JSONDecodeError:
                            break
        start = texto.find("{", start + 1)
    return None


def clase_de(ticker: str, clase_cat: str) -> str:
    return CLASE_ACTIVO.get(ticker, clase_cat)


FOREX_RIESGO = {"AUDUSD=X": 1, "USDJPY=X": 1}   # suben con apetito por riesgo (AUD pro-cíclico, JPY refugio)
FOREX_PESO_USD = {"EURUSD=X": 0.6}               # el DXY es ~57% EUR: evita duplicar la tendencia 1D


def sesgo_macro(clase: str, zona: str, ticker: str = "", dxy_dir: int = 0, dxy_fuerza=None) -> float:
    """+ favorece largos, - favorece cortos, 0 neutral. En Forex es gradual (-1..+1)."""
    if clase == "forex":
        fuerza = dxy_dir if dxy_fuerza is None else dxy_fuerza      # fuerza del USD: nivel + pendiente
        usd_part = fuerza * FOREX_USD.get(ticker, 0) * FOREX_PESO_USD.get(ticker, 1.0)
        rel_riesgo = FOREX_RIESGO.get(ticker, 0)
        if rel_riesgo:
            riesgo_dir = {"ALCISTA": 1, "BAJISTA": -1}.get(zona, 0)
            return round(0.5 * usd_part + 0.5 * rel_riesgo * riesgo_dir, 2)
        return round(usd_part, 2)
    if clase == "riesgo":
        return {"ALCISTA": 1, "BAJISTA": -1}.get(zona, 0)
    if clase in ("defensivo", "usd"):
        return 1 if zona == "BAJISTA" else 0
    return 0


# ==========================================
# BARÓMETRO MACRO
# ==========================================
@st.cache_data(ttl=600, show_spinner=False)
def obtener_barometro_mercado():
    tickers = {
        "VIX": "^VIX", "BONO_10A": "^TNX", "DXY": "DX-Y.NYB",
        "SPY": "SPY", "ORO": "GLD", "BTC": "BTC-USD",
        "CREDITO_HY": "HYG", "BONO_IEF": "IEF"
    }

    def _fetch_uno(item):
        clave, t = item
        try:
            df = yf.Ticker(t).history(period="6mo", interval="1d", auto_adjust=True)
            if df is not None and not df.empty and "Close" in df.columns:
                c = df["Close"].dropna()
                if len(c) >= 2:
                    actual, previo = float(c.iloc[-1]), float(c.iloc[-2])
                    if not np.isnan(actual) and not np.isnan(previo) and previo != 0:
                        chg_pct = round((actual - previo) / previo * 100, 2)
                        chg_bps = round((actual - previo) * 100, 1)
                    else:
                        chg_pct, chg_bps = 0.0, 0.0
                    ema_serie = c.ewm(span=50, adjust=False).mean()
                    ema50 = float(ema_serie.iloc[-1]) if len(c) >= 50 else actual
                    pend5 = (float(ema_serie.iloc[-1]) - float(ema_serie.iloc[-6])) / ema50 * 100 if len(c) >= 56 and ema50 else 0.0
                    slope_dir = 1 if pend5 > 0.15 else -1 if pend5 < -0.15 else 0
                    return clave, {
                        "precio": ajustar_decimales(actual),
                        "cambio_pct": chg_pct,
                        "cambio_bps": chg_bps,
                        "ema_dir": 1 if actual > ema50 else -1,
                        "ema_slope_dir": slope_dir,
                        "ok": True
                    }
        except Exception as e:
            print(f"Barómetro: error descargando {t}: {e}")
        return clave, {"precio": 0.0, "cambio_pct": 0.0, "cambio_bps": 0.0, "ema_dir": 0, "ema_slope_dir": 0, "ok": False}

    barometro = {}
    with ThreadPoolExecutor(max_workers=8) as ex:
        for clave, res in ex.map(_fetch_uno, tickers.items()):
            barometro[clave] = res

    vix = barometro.get("VIX", {})
    spy = barometro.get("SPY", {})
    vix_ok = bool(vix.get("ok"))
    spy_ok = bool(spy.get("ok"))
    vix_val = float(vix.get("precio", 0.0)) if vix_ok else np.nan
    spy_chg = barometro.get("SPY", {}).get("cambio_pct", 0.0)
    dxy_chg = barometro.get("DXY", {}).get("cambio_pct", 0.0)

    hy_chg = barometro.get("CREDITO_HY", {}).get("cambio_pct", 0.0)
    ief_chg = barometro.get("BONO_IEF", {}).get("cambio_pct", 0.0)
    hy_val = 0.0 if (hy_chg is None or np.isnan(hy_chg)) else float(hy_chg)
    ief_val = 0.0 if (ief_chg is None or np.isnan(ief_chg)) else float(ief_chg)
    barometro["CREDITO_LIQUIDEZ"] = {
        "cambio_pct": round(hy_val - ief_val, 2),
        "ok": barometro.get("CREDITO_HY", {}).get("ok", False)
        and barometro.get("BONO_IEF", {}).get("ok", False)
    }

    if not vix_ok or not spy_ok:
        regimen, color, sesgo = "DATOS MACRO INSUFICIENTES", "#bdbdbd", "MIXTA"
    elif vix_val > 28.0:
        regimen, color, sesgo = "ALTA VOLATILIDAD / PÁNICO (Risk-Off Extremo)", "#ff1744", "BAJISTA"
    elif vix_val < 16.0 and spy_chg >= 0:
        regimen, color, sesgo = "APETITO POR RIESGO (Risk-On Sólido)", "#00e676", "ALCISTA"
    elif dxy_chg > 0.4 and spy_chg < -0.3:
        regimen, color, sesgo = "PRESIÓN POR DÓLAR FUERTE (Aversión al riesgo)", "#ff9100", "BAJISTA"
    else:
        regimen, color, sesgo = "MERCADO MIXTO / CONSOLIDACIÓN", "#29b6f6", "MIXTA"
    return barometro, regimen, color, sesgo


# ==========================================
# NOTICIAS Y CALENDARIO
# ==========================================
QUERIES_NOTICIAS = [
    "stock market OR Wall Street OR SP500 OR Nasdaq",
    "Federal Reserve OR Jerome Powell OR CPI inflation OR interest rates",
    "bitcoin OR crypto market",
    "crude oil OR gold prices OR US dollar index"
]


def _noticias_query(q):
    out = []
    try:
        r = requests.get(
            "https://news.google.com/rss/search",
            params={"q": f"{q} when:2d", "hl": "en-US", "gl": "US", "ceid": "US:en"},
            timeout=8
        )
        if r.status_code != 200:
            return out
        root = ET.fromstring(r.content)
        for it in root.findall(".//item")[:6]:
            titulo = (it.findtext("title") or "").strip()
            if " - " in titulo:
                titulo = titulo.rsplit(" - ", 1)[0].strip()
            try:
                ts = parsedate_to_datetime(it.findtext("pubDate")).timestamp()
            except Exception:
                ts = 0.0
            out.append({"titulo": titulo, "fuente": it.findtext("source") or "Google News", "ts": ts})
    except Exception:
        pass
    return out


def obtener_noticias(max_total=16):
    with ThreadPoolExecutor(max_workers=4) as ex:
        resultados = list(ex.map(_noticias_query, QUERIES_NOTICIAS))
    vistos, items = set(), []
    for lote in resultados:
        for n in lote:
            clave = n["titulo"].lower()[:60]
            if len(n["titulo"]) < 12 or clave in vistos:
                continue
            vistos.add(clave)
            items.append(n)
    items.sort(key=lambda x: x["ts"], reverse=True)
    items = items[:max_total]
    return items, len(items) > 0


FRED_SERIES_CALENDARIO = (
    ("CPIAUCSL", "IPC EE.UU. (interanual)", "pct_yoy"),
    ("UNRATE", "Desempleo EE.UU.", "pct"),
    ("FEDFUNDS", "Tasa Fed Funds", "pct"),
    ("PAYEMS", "Nóminas no agrícolas (mensual)", "change_thousands"),
    ("RSAFS", "Ventas minoristas (mensual)", "pct_mom"),
    ("INDPRO", "Producción industrial (mensual)", "pct_mom"),
)


def _fred_observaciones(series_id: str) -> pd.DataFrame:
    """Carga una serie de FRED usando el CSV público que no requiere API key."""
    inicio = (datetime.now() - timedelta(days=450)).strftime("%Y-%m-%d")
    response = requests.get(
        "https://fred.stlouisfed.org/graph/fredgraph.csv",
        params={"id": series_id, "cosd": inicio},
        headers={"User-Agent": "agente-trading-dashboard/1.0"},
        timeout=8,
    )
    response.raise_for_status()
    frame = pd.read_csv(StringIO(response.text), na_values=["."])
    if "observation_date" not in frame or series_id not in frame:
        raise ValueError(f"Respuesta FRED invalida para {series_id}")
    frame = frame.rename(columns={"observation_date": "fecha", series_id: "valor"})
    frame["fecha"] = pd.to_datetime(frame["fecha"], errors="coerce")
    frame["valor"] = pd.to_numeric(frame["valor"], errors="coerce")
    return frame.dropna(subset=["fecha", "valor"]).sort_values("fecha").reset_index(drop=True)


def _fred_valor_anterior(frame: pd.DataFrame, fecha: pd.Timestamp) -> float | None:
    anteriores = frame.loc[frame["fecha"] <= fecha, "valor"]
    return float(anteriores.iloc[-1]) if not anteriores.empty else None


def _fred_metrica(frame: pd.DataFrame, transformacion: str) -> tuple[float, float] | None:
    """Devuelve (valor actual, valor de la publicación anterior) ya normalizados."""
    if len(frame) < 2:
        return None
    actual, anterior = frame.iloc[-1], frame.iloc[-2]

    if transformacion == "pct":
        return float(actual["valor"]), float(anterior["valor"])

    if transformacion == "pct_yoy":
        actual_base = _fred_valor_anterior(frame, actual["fecha"] - timedelta(days=365))
        anterior_base = _fred_valor_anterior(frame, anterior["fecha"] - timedelta(days=365))
        if actual_base in (None, 0) or anterior_base in (None, 0):
            return None
        return (
            (float(actual["valor"]) / actual_base - 1) * 100,
            (float(anterior["valor"]) / anterior_base - 1) * 100,
        )

    if len(frame) < 3:
        return None
    previo = frame.iloc[-3]
    if transformacion == "pct_mom":
        if anterior["valor"] == 0 or previo["valor"] == 0:
            return None
        return (
            (float(actual["valor"]) / float(anterior["valor"]) - 1) * 100,
            (float(anterior["valor"]) / float(previo["valor"]) - 1) * 100,
        )
    if transformacion == "change_thousands":
        return (
            float(actual["valor"]) - float(anterior["valor"]),
            float(anterior["valor"]) - float(previo["valor"]),
        )
    raise ValueError(f"Transformacion FRED desconocida: {transformacion}")


def _fred_formatear_metrica(nombre: str, transformacion: str, metrica: tuple[float, float]) -> str:
    actual, anterior = metrica
    if transformacion == "change_thousands":
        return f"{nombre} | Actual: {actual:+.0f} mil | Anterior: {anterior:+.0f} mil"
    return f"{nombre} | Actual: {actual:.2f}% | Anterior: {anterior:.2f}% | Cambio: {actual - anterior:+.2f} pp"


def obtener_calendario_economico():
    """Obtiene publicaciones macro recientes de FRED sin credenciales.

    FRED no expone pronósticos en su CSV público; por eso se compara cada dato
    publicado con la observación anterior en vez de inventar una "sorpresa".
    """
    def cargar(item):
        series_id, nombre, transformacion = item
        try:
            frame = _fred_observaciones(series_id)
            metrica = _fred_metrica(frame, transformacion)
            if metrica is None:
                return None
            return frame.iloc[-1]["fecha"], _fred_formatear_metrica(nombre, transformacion, metrica)
        except Exception as error:
            print(f"FRED {series_id} fallo: {error}")
            return None

    with ThreadPoolExecutor(max_workers=len(FRED_SERIES_CALENDARIO)) as executor:
        resultados = list(executor.map(cargar, FRED_SERIES_CALENDARIO))
    resultados = [resultado for resultado in resultados if resultado is not None]
    if not resultados:
        return "No se pudieron obtener datos macro recientes desde FRED.", False

    resultados.sort(key=lambda resultado: resultado[0], reverse=True)
    lineas = ["DATOS MACRO OBSERVADOS RECIENTES (EE.UU., fuente: FRED sin key):"]
    for fecha, detalle in resultados:
        lineas.append(f"- {fecha:%d-%m-%Y} | {detalle}")
    return "\n".join(lineas), True


def calcular_puntuacion_finbert(noticias: list) -> float:
    """Promedio ponderado por recencia (vida media 24h)."""
    if not noticias or classifier_finbert is None:
        return 0.0
    try:
        titulares = [n["titulo"] for n in noticias]
        resultados = classifier_finbert(titulares, truncation=True, batch_size=16)
        ahora = time.time()
        num, den = 0.0, 0.0
        for n, res in zip(noticias, resultados):
            s = {x["label"].lower(): x["score"] for x in res}
            edad_h = max(0.0, (ahora - n["ts"]) / 3600) if n["ts"] else 24.0
            w = 0.5 ** (edad_h / 24)
            num += w * (s.get("positive", 0.0) - s.get("negative", 0.0))
            den += w
        return round(num / den, 3) if den > 0 else 0.0
    except Exception as e:
        print(f"Error FinBERT: {e}")
        return 0.0


def zona_por_reglas(barometro, sesgo_barometro, score_finbert):
    """Zona macro DETERMINISTA: misma entrada -> misma salida."""
    pts = {"ALCISTA": 1, "BAJISTA": -1}.get(sesgo_barometro, 0)
    pts += barometro.get("SPY", {}).get("ema_dir", 0)
    if score_finbert > 0.15:
        pts += 1
    elif score_finbert < -0.15:
        pts -= 1
    zona = "ALCISTA" if pts >= 2 else "BAJISTA" if pts <= -2 else "MIXTA"
    return zona, pts


def analizar_macro_integral(noticias, calendario, cal_ok, barometro, sesgo_barometro):
    score_finbert = calcular_puntuacion_finbert(noticias)
    zona, pts = zona_por_reglas(barometro, sesgo_barometro, score_finbert)
    confianza = float(np.clip(0.35 + 0.18 * abs(pts), 0.35, 0.9))
    if not cal_ok:
        confianza = max(0.3, confianza - 0.05)

    justificacion = (f"Zona {zona} por reglas: VIX {barometro.get('VIX', {}).get('precio')}, "
                     f"SPY {'sobre' if barometro.get('SPY', {}).get('ema_dir', 0) > 0 else 'bajo'} su EMA50, "
                     f"DXY {barometro.get('DXY', {}).get('cambio_pct')}% y sentimiento {score_finbert:+.2f}.")
    favoritos, origen = [], "reglas"

    if noticias or cal_ok:
        texto = "\n".join(f"{i}. [{n['fuente']}] {n['titulo']}" for i, n in enumerate(noticias[:10], 1))
        sistema = f"""Eres un Gestor Global Macro. La zona ya fue decidida por reglas cuantitativas: {zona}.
NO la cambies. Tu tarea es solo redactar y sugerir tickers coherentes con esa zona.
Datos: VIX {barometro.get('VIX', {}).get('precio')}, 10Y {barometro.get('BONO_10A', {}).get('precio')}%,
DXY {barometro.get('DXY', {}).get('precio')} ({barometro.get('DXY', {}).get('cambio_pct')}%),
SPY {barometro.get('SPY', {}).get('cambio_pct')}%, FinBERT {score_finbert}.
{calendario}
Titulares:
{texto}
Responde SOLO un JSON válido con: "justificacion" (2 líneas) y "activos_favoritos" (lista de tickers)."""
        resp = invocar_llm([("system", sistema), ("human", "Emite el JSON:")])
        if resp is not None:
            r = extraer_json(resp.content)
            if r:
                justificacion = str(r.get("justificacion", justificacion))
                favoritos = r.get("activos_favoritos", []) or []
                origen = "reglas + LLM (redacción)"

    return {
        "zona": zona, "justificacion": justificacion, "nivel_confianza": confianza,
        "activos_favoritos": favoritos, "origen": origen,
        "score_finbert": score_finbert, "puntos": pts
    }


@st.cache_data(ttl=900, show_spinner=False)
def obtener_analisis_macro_completo():
    barometro, regimen, color, sesgo = obtener_barometro_mercado()
    noticias, not_ok = obtener_noticias()
    calendario, cal_ok = obtener_calendario_economico()
    sentimiento = analizar_macro_integral(noticias, calendario, cal_ok, barometro, sesgo)
    return {
        "barometro": barometro, "regimen": regimen, "color_regimen": color,
        "noticias": noticias, "noticias_ok": not_ok,
        "calendario": calendario, "calendario_ok": cal_ok,
        "sentimiento": sentimiento,
        "dxy_dir": barometro.get("DXY", {}).get("ema_dir", 0),
        "dxy_fuerza": 0.5 * barometro.get("DXY", {}).get("ema_dir", 0) + 0.5 * barometro.get("DXY", {}).get("ema_slope_dir", 0)
    }


# ==========================================
# INDICADORES
# ==========================================
def rango_verdadero(df):
    pc = df["Close"].shift(1)
    return pd.concat([df["High"] - df["Low"], (df["High"] - pc).abs(), (df["Low"] - pc).abs()], axis=1).max(axis=1)


def calcular_rsi(df, p=14):
    d = df["Close"].diff()
    g = d.clip(lower=0).ewm(alpha=1 / p, min_periods=p).mean()
    l = (-d.clip(upper=0)).ewm(alpha=1 / p, min_periods=p).mean()
    rsi = 100 - (100 / (1 + (g / l.replace(0, np.nan))))
    rsi = rsi.where(l > 0, 100.0)
    rsi = rsi.where((g > 0) | (l > 0), 50.0)
    return rsi.fillna(50.0)


def calcular_ema(df, p):
    return df["Close"].ewm(span=p, adjust=False).mean()


def calcular_macd(df):
    macd = calcular_ema(df, 12) - calcular_ema(df, 26)
    signal = macd.ewm(span=9, adjust=False).mean()
    return macd, signal, macd - signal


def calcular_atr(df, p=14):
    return rango_verdadero(df).ewm(alpha=1 / p, min_periods=p).mean()


def calcular_adx(df, p=14, atr=None):
    up, down = df["High"].diff(), -df["Low"].diff()
    plus_dm = up.where((up > down) & (up > 0), 0.0)
    minus_dm = down.where((down > up) & (down > 0), 0.0)
    a = 1 / p
    if atr is None:
        atr_serie = rango_verdadero(df).ewm(alpha=a, min_periods=p).mean()
    else:
        atr_serie = atr
    atr_norm = atr_serie.replace(0, np.nan)
    plus_di = 100 * plus_dm.ewm(alpha=a, min_periods=p).mean() / atr_norm
    minus_di = 100 * minus_dm.ewm(alpha=a, min_periods=p).mean() / atr_norm
    den = (plus_di + minus_di).replace(0, np.nan)
    dx = 100 * (plus_di - minus_di).abs() / den
    return dx.ewm(alpha=a, min_periods=p).mean(), plus_di.fillna(0), minus_di.fillna(0)


def calcular_mfi(df, p=14):
    tp = (df["High"] + df["Low"] + df["Close"]) / 3
    mf = tp * df["Volume"]
    pos = mf.where(tp > tp.shift(1), 0.0).rolling(p).sum()
    neg = mf.where(tp < tp.shift(1), 0.0).rolling(p).sum()
    mfi = 100 - (100 / (1 + (pos / neg.replace(0, np.nan))))
    mfi = mfi.where(neg > 0, 100.0)
    mfi[(neg == 0) & (pos == 0)] = 50.0
    return mfi.fillna(50.0)


def calcular_obv(df):
    direccion = np.sign(df["Close"].diff()).fillna(0.0)
    return (direccion * df["Volume"].fillna(0.0)).cumsum()


def calcular_bollinger(df, p=20, num_std=2.0):
    sma = df["Close"].rolling(p).mean()
    std = df["Close"].rolling(p).std()
    upper, lower = sma + std * num_std, sma - std * num_std
    bandwidth = (upper - lower) / sma.replace(0, np.nan) * 100
    min_bw = bandwidth.rolling(20).min()
    squeeze = bandwidth <= (min_bw * 1.08)
    return upper, lower, bandwidth, squeeze


def calcular_rvol(df, p=20):
    vol_sma = df["Volume"].rolling(p).mean().replace(0, np.nan)
    return (df["Volume"] / vol_sma).fillna(1.0)


# ------------------------------------------
# PENDIENTES ROBUSTAS (regresión lineal multi-vela, normalizadas)
# ------------------------------------------
# Zona muerta ("pendiente plana"). Calíbralas con el backtest de universo.
EPS_EMA20 = 0.040   # ATR/vela
EPS_EMA50 = 0.020   # ATR/vela
EPS_MACD = 0.010    # histograma MACD, ATR/vela
EPS_RSI = 0.50      # puntos/vela
EPS_ADX = 0.20      # puntos/vela
EPS_MFI = 1.00      # puntos/vela
EPS_OBV = 0.10      # volumen medio/vela
EPS_VOLAT = 0.010   # ATR y ancho de Bollinger, fracción por vela (1%)
EPS_EMA50_1D = 0.02  # ATR diario/día: zona muerta de la pendiente de la EMA50 diaria (filtro 1D graduado)


def pendiente_rolling(s, n=5):
    """Pendiente OLS de los últimos n puntos (unidades de s por vela), vectorizada."""
    x = np.arange(n, dtype=float)
    w = x - x.mean()
    w /= (w ** 2).sum()
    y = s.to_numpy(dtype=float)
    out = np.full(len(y), np.nan)
    if len(y) >= n:
        out[n - 1:] = np.convolve(y, w[::-1], mode="valid")
    return pd.Series(out, index=s.index)


def calcular_pendientes(df):
    atr = df["ATR"].replace(0, np.nan)
    bbw = df["BB_WIDTH"].replace(0, np.nan)
    df["S_EMA20"] = pendiente_rolling(df["EMA20"], 5) / atr
    df["S_EMA50"] = pendiente_rolling(df["EMA50"], 8) / atr
    df["S_MACD"] = pendiente_rolling(df["MACD_HIST"], 3) / atr
    df["S_RSI"] = pendiente_rolling(df["RSI"], 3)
    df["S_ADX"] = pendiente_rolling(df["ADX"], 3)
    df["S_MFI"] = pendiente_rolling(df["MFI"], 3)
    vol_med = df["Volume"].rolling(20, min_periods=5).mean().replace(0, np.nan)
    df["S_OBV"] = (pendiente_rolling(df["OBV"], 5) / vol_med).fillna(0.0)
    df["S_ATR"] = pendiente_rolling(df["ATR"], 3) / atr
    df["S_BBW"] = pendiente_rolling(df["BB_WIDTH"], 3) / bbw
    return df


COLS_PEND = ["S_EMA20", "S_EMA50", "S_MACD", "S_RSI", "S_ADX", "S_MFI", "S_OBV", "S_ATR", "S_BBW"]


def features_pendiente(u):
    """Misma función para análisis en vivo (fila de DataFrame) y backtest (dict)."""
    return {
        "s_ema20": float(u["S_EMA20"]), "s_ema50": float(u["S_EMA50"]), "s_macd": float(u["S_MACD"]),
        "s_rsi": float(u["S_RSI"]), "s_adx": float(u["S_ADX"]), "s_mfi": float(u["S_MFI"]),
        "s_atr": float(u["S_ATR"]), "s_bbw": float(u["S_BBW"]), "s_obv": float(u["S_OBV"]),
    }


def _pivot_points(valores: np.ndarray, tipo: str, ventana: int = 3) -> list:
    """Devuelve índices de máximos o mínimos locales (pivotes) en una serie numérica."""
    indices = []
    n = len(valores)
    for i in range(ventana, n - ventana):
        segmento = valores[i - ventana : i + ventana + 1]
        if (tipo == "min" and valores[i] == np.nanmin(segmento)) or (
            tipo == "max" and valores[i] == np.nanmax(segmento)
        ):
            indices.append(i)
    return indices


def detectar_divergencias(df, ventana=3, lookback=60):
    d = df.tail(lookback)
    if len(d) < (2 * ventana + 10):
        return []

    resultados = []

    for columna, nombre in (
        ("RSI", "RSI"), ("MACD_HIST", "MACD"), ("MFI", "MFI"), ("OBV", "OBV")
    ):
        if columna not in d:
            continue
        oscilador = d[columna].to_numpy(dtype=float)
        for tipo, direccion, regular, oculta in (
            ("min", "ALCISTA", lambda p1, p2, o1, o2: p2 < p1 and o2 > o1,
             lambda p1, p2, o1, o2: p2 > p1 and o2 < o1),
            ("max", "BAJISTA", lambda p1, p2, o1, o2: p2 > p1 and o2 < o1,
             lambda p1, p2, o1, o2: p2 < p1 and o2 > o1),
        ):
            columna_precio = "Low" if tipo == "min" else "High"
            precio = d[columna_precio].to_numpy(dtype=float)
            piv = _pivot_points(precio, tipo, ventana)
            if len(piv) < 2 or piv[-1] - piv[-2] < 4:
                continue
            a, b = piv[-2], piv[-1]
            clase = "regular" if regular(precio[a], precio[b], oscilador[a], oscilador[b]) else (
                "oculta" if oculta(precio[a], precio[b], oscilador[a], oscilador[b]) else None
            )
            if not clase:
                continue
            posterior = d.iloc[b + ventana + 1:]
            nivel = float(precio[b])
            if direccion == "ALCISTA":
                invalida = bool((posterior["Close"] < nivel).any())
                confirma = bool((posterior["Close"] > posterior["EMA20"]).any()) if len(posterior) else False
            else:
                invalida = bool((posterior["Close"] > nivel).any())
                confirma = bool((posterior["Close"] < posterior["EMA20"]).any()) if len(posterior) else False
            estado = "invalidada" if invalida else "confirmada" if confirma else "pendiente"
            resultados.append({
                "indicador": nombre, "direccion": direccion, "tipo": clase,
                "estado": estado, "velas": len(d) - 1 - b
            })
    return resultados


def nivel_confluencia(score):
    puntos = abs(float(score))
    if puntos < 40:
        return "Débil"
    if puntos < 60:
        return "Neutral"
    if puntos < 75:
        return "Favorable"
    if puntos < 90:
        return "Alta confluencia"
    return "Confluencia excepcional"


def clasificar_regimen(df, tendencia_1h, tendencia_1d, adx):
    if df is None or df.empty:
        return "Sin datos suficientes"
    volatilidad = (df["ATR"] / df["Close"]).dropna().tail(120)
    if len(volatilidad) >= 30:
        percentil = float(volatilidad.rank(pct=True).iloc[-1])
        if percentil >= 0.80:
            return "Alta volatilidad"
        if percentil <= 0.20:
            return "Baja volatilidad"
    if tendencia_1h != "NEUTRAL" and tendencia_1d != "NEUTRAL" and tendencia_1h != tendencia_1d:
        return "Transición de régimen"
    if adx >= 20 and tendencia_1h in ("ALCISTA", "BAJISTA"):
        return f"Tendencia {tendencia_1h.lower()}"
    return "Lateral"


# ==========================================
# SESIONES DE MERCADO (calendario y antigüedad correcta de la vela)
# ==========================================
TZ_USUARIO = "America/Santiago"   # zona en la que se muestra la hora de reapertura
NY = ZoneInfo("America/New_York")

# (zona horaria, [(apertura, cierre), ...]) en hora LOCAL de la bolsa
SESIONES = {
    "US": ("America/New_York", [(dtime(9, 30), dtime(16, 0))]),
    "MADRID": ("Europe/Madrid", [(dtime(9, 0), dtime(17, 30))]),
    "FRANKFURT": ("Europe/Berlin", [(dtime(9, 0), dtime(17, 30))]),
    "MILAN": ("Europe/Rome", [(dtime(9, 0), dtime(17, 30))]),
    "LONDRES": ("Europe/London", [(dtime(8, 0), dtime(16, 30))]),
    "TOKIO": ("Asia/Tokyo", [(dtime(9, 0), dtime(11, 30)), (dtime(12, 30), dtime(15, 30))]),
    "HK": ("Asia/Hong_Kong", [(dtime(9, 30), dtime(12, 0)), (dtime(13, 0), dtime(16, 0))]),
}
SESION_INDICE = {
    "^IBEX": "MADRID", "^FTSE": "LONDRES", "^N225": "TOKIO",
    "^GDAXI": "FRANKFURT", "^HSI": "HK", "FTSEMIB.MI": "MILAN",
}
# Índice de contado -> futuro equivalente (casi 24h). Solo EE.UU.: son los símbolos fiables en yfinance.
FUTUROS_INDICE = {"^GSPC": "ES=F", "^NDX": "NQ=F", "^RUT": "RTY=F"}


def mapear_activo(t, usar_futuros=False):
    return FUTUROS_INDICE.get(t, t) if usar_futuros else t


def sesion_de(ticker):
    if ticker.endswith("-USD"):
        return "24_7"
    if ticker.endswith("=F"):
        return "FUT_US"         # futuros CME: dom 18:00 ET -> vie 17:00 ET, pausa 17:00-18:00 ET
    if ticker.endswith("=X") or ticker == "DX-Y.NYB":
        return "FOREX"          # domingo 17:00 NY -> viernes 17:00 NY
    if ticker in SESION_INDICE:
        return SESION_INDICE[ticker]
    if ticker.endswith(".DE"):
        return "FRANKFURT"
    if ticker.endswith(".MI"):
        return "MILAN"
    if ticker.endswith(".MC"):
        return "MADRID"
    if ticker.endswith(".HK"):
        return "HK"
    return "US"                 # acciones/ETFs/índices de EE.UU.


def _tramos_del_dia(sesion, fecha):
    tz = ZoneInfo(SESIONES[sesion][0])
    return [(datetime.combine(fecha, a, tzinfo=tz), datetime.combine(fecha, b, tzinfo=tz))
            for a, b in SESIONES[sesion][1]]


def mercado_abierto(ticker, ahora=None):
    ahora = ahora or datetime.now(timezone.utc)
    s = sesion_de(ticker)
    if s == "24_7":
        return True
    if s == "FOREX":
        ny = ahora.astimezone(NY)
        wd = ny.weekday()
        if wd == 5:
            return False
        if wd == 4:
            return ny.time() < dtime(17, 0)
        if wd == 6:
            return ny.time() >= dtime(17, 0)
        return True
    if s == "FUT_US":
        ny = ahora.astimezone(NY)
        wd, t = ny.weekday(), ny.time()
        if wd == 5:
            return False
        if wd == 4:
            return t < dtime(17, 0)
        if wd == 6:
            return t >= dtime(18, 0)
        return not (dtime(17, 0) <= t < dtime(18, 0))
    loc = ahora.astimezone(ZoneInfo(SESIONES[s][0]))
    if loc.weekday() >= 5:
        return False
    return any(a <= ahora < b for a, b in _tramos_del_dia(s, loc.date()))


def proxima_apertura(ticker, ahora=None):
    """Próxima apertura (datetime con zona) o None si es 24/7. Pensada para mercado cerrado."""
    ahora = ahora or datetime.now(timezone.utc)
    s = sesion_de(ticker)
    if s == "24_7":
        return None
    if s == "FUT_US":
        ny = ahora.astimezone(NY)
        wd, t = ny.weekday(), ny.time()
        if wd == 5 or (wd == 4 and t >= dtime(17, 0)) or (wd == 6 and t < dtime(18, 0)):
            return datetime.combine(ny.date() + timedelta(days=(6 - wd) % 7), dtime(18, 0), tzinfo=NY)
        return datetime.combine(ny.date(), dtime(18, 0), tzinfo=NY)      # pausa diaria
    if s == "FOREX":
        ny = ahora.astimezone(NY)
        dias = (6 - ny.weekday()) % 7
        return datetime.combine(ny.date() + timedelta(days=dias), dtime(17, 0), tzinfo=NY)
    loc = ahora.astimezone(ZoneInfo(SESIONES[s][0]))
    for k in range(9):
        fecha = loc.date() + timedelta(days=k)
        if fecha.weekday() >= 5:
            continue
        for a, _ in _tramos_del_dia(s, fecha):
            if a > ahora:
                return a
    return None


def _inicio_primer_tramo_abierto(ticker, ahora):
    """Inicio de la sesión de hoy si estamos dentro del PRIMER tramo (o reapertura FX del domingo)."""
    s = sesion_de(ticker)
    if s == "24_7":
        return None
    if s == "FUT_US":
        ny = ahora.astimezone(NY)
        if ny.weekday() == 6 and ny.time() >= dtime(18, 0):
            return datetime.combine(ny.date(), dtime(18, 0), tzinfo=NY)
        return None
    if s == "FOREX":
        ny = ahora.astimezone(NY)
        if ny.weekday() == 6 and ny.time() >= dtime(17, 0):
            return datetime.combine(ny.date(), dtime(17, 0), tzinfo=NY)
        return None
    loc = ahora.astimezone(ZoneInfo(SESIONES[s][0]))
    if loc.weekday() >= 5:
        return None
    a, b = _tramos_del_dia(s, loc.date())[0]
    return a if a <= ahora < b else None


def _inicio_sesion_hoy(ticker, ahora):
    """Inicio de la sesión de hoy (primer tramo) en bolsas con horario; None en 24/7, forex y futuros."""
    s = sesion_de(ticker)
    if s in ("24_7", "FOREX", "FUT_US"):
        return None
    loc = ahora.astimezone(ZoneInfo(SESIONES[s][0]))
    if loc.weekday() >= 5:
        return None
    a, _ = _tramos_del_dia(s, loc.date())[0]
    return a if ahora >= a else None


def fin_vela(ticker, inicio):
    """Fin REAL de una vela 1H: la última vela de una sesión acaba al cierre (ej. 15:30-16:00)."""
    ini = pd.Timestamp(inicio)
    if ini.tzinfo is None:
        ini = ini.tz_localize("UTC")
    fin = ini + pd.Timedelta(hours=1)
    s = sesion_de(ticker)
    if s in ("24_7", "FOREX", "FUT_US"):
        return fin
    loc = ini.tz_convert(SESIONES[s][0]).to_pydatetime()
    for a, b in _tramos_del_dia(s, loc.date()):
        if a <= loc < b:
            return min(fin, pd.Timestamp(b))
    return fin


def estado_mercado(ticker, ultima_inicio, tol_h=1.0, ahora=None):
    """
    Compara la última vela disponible con la que DEBERÍA existir según el calendario.
      EN_SESION : mercado abierto y datos al día (retraso <= tol_h).
      RETRASO   : mercado abierto pero sin velas nuevas (fuente atrasada o feriado).
      APERTURA  : acaba de abrir; todavía no hay vela completa de la sesión (gap sin medir).
      CERRADO   : fuera de horario; la última vela es la del cierre.
    """
    ahora = ahora or datetime.now(timezone.utc)
    ahora_ts = pd.Timestamp(ahora)
    fin = fin_vela(ticker, ultima_inicio)
    edad_h = max(0.0, (ahora_ts - fin).total_seconds() / 3600)
    s = sesion_de(ticker)

    if not mercado_abierto(ticker, ahora):
        pa = proxima_apertura(ticker, ahora)
        reabre = pa.astimezone(ZoneInfo(TZ_USUARIO)).strftime("%a %d %H:%M") if pa else ""
        return {"estado": "CERRADO", "etiqueta": "🔒 Cerrado", "edad_h": round(edad_h, 1), "reabre": reabre,
                "detalle": f"Mercado cerrado ({s})" + (f"; reabre {reabre} (hora {TZ_USUARIO.split('/')[-1]})" if reabre else "")}

    ini_ses = _inicio_primer_tramo_abierto(ticker, ahora)
    if ini_ses is not None and fin <= pd.Timestamp(ini_ses):
        if (ahora_ts - pd.Timestamp(ini_ses)) <= pd.Timedelta(hours=1 + tol_h):
            return {"estado": "APERTURA", "etiqueta": "🟢 Mercado abierto (primera vela en curso)", "edad_h": round(edad_h, 1),
                    "reabre": "", "detalle": "Mercado ya abrió: todavía falta la primera vela completa de la sesión (gap de apertura sin medir)"}

    inicio_hoy = _inicio_sesion_hoy(ticker, ahora)
    if inicio_hoy is not None and fin <= pd.Timestamp(inicio_hoy) and (ahora_ts - pd.Timestamp(inicio_hoy)) > pd.Timedelta(hours=1 + tol_h):
        return {"estado": "FERIADO", "etiqueta": "🏖️ Sin sesión hoy (¿feriado?)", "edad_h": round(edad_h, 1), "reabre": "",
                "detalle": "Sin ninguna vela hoy pasada la hora de apertura: posible feriado bursátil"}

    retraso_h = max(0.0, edad_h - 1.0)          # una vela 1H completa tarda hasta 1h en aparecer
    if retraso_h > tol_h:
        return {"estado": "RETRASO", "etiqueta": "🟡 Datos con retraso", "edad_h": round(edad_h, 1), "reabre": "",
                "detalle": f"Mercado abierto pero la última vela terminó hace {edad_h:.1f}h "
                           f"(fuente atrasada o feriado)"}
    return {"estado": "EN_SESION", "etiqueta": "🟢 En sesión", "edad_h": round(edad_h, 1), "reabre": "", "detalle": ""}


@st.cache_data(ttl=300, show_spinner=False)
def obtener_confirmacion_15m(ticker, direccion_objetivo=None):
    """Confirmación 15m por confluencia técnica (100 puntos), coherente con los bloques 1H.
    No altera el score principal 1H: actúa como filtro independiente de calidad de entrada.
    """
    velas = _descargar_ticker(ticker, "5d", "15m")
    velas, error = validar_datos_ohlcv(velas, min_barras=80)
    if error:
        return {"direccion": "SIN_DATOS", "score": None, "detalle": error, "bloqueo": True}
    ahora = pd.Timestamp.now(tz=velas.index.tz) if velas.index.tz else pd.Timestamp.now()
    fin_ultima = pd.Timestamp(velas.index[-1]) + pd.Timedelta(minutes=15)
    if fin_ultima > ahora:
        velas = velas.iloc[:-1]
    if velas.empty:
        return {"direccion": "SIN_DATOS", "score": None, "detalle": "No hay velas 15m cerradas", "bloqueo": True}
    edad_min = (ahora - (pd.Timestamp(velas.index[-1]) + pd.Timedelta(minutes=15))).total_seconds() / 60
    if edad_min > 45:
        return {"direccion": "SIN_DATOS", "score": None, "detalle": f"Última vela 15m atrasada {edad_min:.0f} min", "bloqueo": True}

    # Los indicadores, pendientes y estructura se calculan con las mismas funciones que 1H.
    df15 = preparar_dataframe(velas, None)
    if df15 is None or len(df15) < 60:
        return {"direccion": "SIN_DATOS", "score": None, "detalle": "Historial 15m insuficiente tras calcular indicadores", "bloqueo": True}
    u = df15.iloc[-1]
    precio, e20, e50 = float(u["Close"]), float(u["EMA20"]), float(u["EMA50"])
    s20, s50 = float(u["S_EMA20"]), float(u["S_EMA50"])
    h, sh = float(u["MACD_HIST"]), float(u["S_MACD"])
    adx, pdi, mdi = float(u["ADX"]), float(u["PLUS_DI"]), float(u["MINUS_DI"])
    rsi, srsi = float(u["RSI"]), float(u["S_RSI"])
    mfi, smfi, sobv = float(u["MFI"]), float(u["S_MFI"]), float(u["S_OBV"])
    rvol = float(u["RVOL"])
    tiene_vol = bool(df15["Volume"].tail(30).sum() > 0)
    di_dir = 1 if pdi - mdi > 1 else -1 if mdi - pdi > 1 else 0
    ema_dir = 1 if precio > e20 > e50 and s20 > EPS_EMA20 and s50 > EPS_EMA50 else (
        -1 if precio < e20 < e50 and s20 < -EPS_EMA20 and s50 < -EPS_EMA50 else 0)
    macd_dir = 1 if h > 0 and sh > EPS_MACD else -1 if h < 0 and sh < -EPS_MACD else 0
    rsi_dir = 1 if srsi > EPS_RSI and rsi >= 50 else -1 if srsi < -EPS_RSI and rsi <= 50 else 0
    mfi_dir = 1 if (mfi >= 50 and smfi > EPS_MFI) else -1 if (mfi <= 50 and smfi < -EPS_MFI) else 0
    obv_dir = 1 if sobv > EPS_OBV else -1 if sobv < -EPS_OBV else 0
    vela_dir = 1 if float(u["Close"]) > float(u["Open"]) else -1 if float(u["Close"]) < float(u["Open"]) else 0
    rvol_ok = tiene_vol and rvol >= 1.2 and vela_dir != 0
    bos_up, bos_dn = bool(u["BOS_ALCISTA"]), bool(u["BOS_BAJISTA"])
    divergencias = detectar_divergencias(df15)
    div_rsi = [d for d in divergencias if d.get("indicador") == "RSI" and d.get("tipo") == "regular" and d.get("estado") == "confirmada"]
    div_dirs = {d.get("direccion") for d in div_rsi}
    div_conflictiva = len(div_dirs) > 1
    div_opuesta = ((direccion_objetivo == "ALCISTA" and div_dirs == {"BAJISTA"}) or
                   (direccion_objetivo == "BAJISTA" and div_dirs == {"ALCISTA"}))
    conflicto_flujo = tiene_vol and bool(mfi_dir and obv_dir and mfi_dir != obv_dir)

    # Puntaje orientado a la dirección evaluada: 20+15+15+10+10+10+10+10 = 100.
    def puntuar(d):
        pts = 0
        pts += 20 if ema_dir == d else 0
        pts += 15 if macd_dir == d else 0
        pts += 15 if adx >= 20 and di_dir == d else 0
        pts += 10 if rsi_dir == d else 0
        pts += 10 if tiene_vol and mfi_dir == d else 0
        pts += 10 if tiene_vol and obv_dir == d else 0
        pts += 10 if rvol_ok and vela_dir == d else 0
        pts += 6 if (d == 1 and bos_up) or (d == -1 and bos_dn) else 0
        if not div_conflictiva:
            if div_dirs == ({"ALCISTA"} if d == 1 else {"BAJISTA"}):
                pts += 4
        return pts

    if direccion_objetivo in ("ALCISTA", "BAJISTA"):
        d = 1 if direccion_objetivo == "ALCISTA" else -1
        score_bruto = puntuar(d)
        # Si el proveedor no entrega volumen fiable, se excluyen MFI/OBV/RVOL
        # del denominador y se reescala el resto; no se castiga por datos inexistentes.
        max_disponible = 100 if tiene_vol else 70
        score = int(round(score_bruto * 100 / max_disponible))
        bloqueos = []
        if div_conflictiva:
            bloqueos.append("divergencias RSI regulares alcista y bajista simultáneas")
        elif div_opuesta:
            bloqueos.append("divergencia RSI regular confirmada contra la operación")
        if conflicto_flujo:
            bloqueos.append("MFI y OBV en direcciones opuestas")
        if (d == 1 and bos_dn) or (d == -1 and bos_up):
            bloqueos.append("BOS contrario a la operación")
        if score < UMBRAL_CONFIRMACION_15M:
            estado = "ESPERAR"
        elif score >= 80:
            estado = "CONFIRMACION_FUERTE"
        else:
            estado = "CONFIRMACION_VALIDA"
        bloqueo = bool(bloqueos) or score < UMBRAL_CONFIRMACION_15M
        direccion = direccion_objetivo if not bloqueo else "CONFLICTO" if bloqueos else "INSUFICIENTE"
        detalle = (f"Score 15m {score}/100 ({estado}); EMA {'✓' if ema_dir == d else '—'}, "
                   f"MACD {'✓' if macd_dir == d else '—'}, ADX/DI {'✓' if adx >= 20 and di_dir == d else '—'}, "
                   f"RSI {'✓' if rsi_dir == d else '—'}, MFI {'✓' if mfi_dir == d else '—'}, "
                   f"OBV {'✓' if obv_dir == d else '—'}, RVOL {'✓' if rvol_ok and vela_dir == d else '—'}, "
                   f"BOS {'✓' if (d == 1 and bos_up) or (d == -1 and bos_dn) else '—'}")
        if bloqueos:
            detalle += "; Bloqueos: " + ", ".join(bloqueos)
        return {"direccion": direccion, "score": int(score), "detalle": detalle, "bloqueo": bloqueo,
                "estado": estado, "bloqueos": bloqueos}

    # Compatibilidad informativa cuando se invoca sin dirección objetivo.
    max_disponible = 100 if tiene_vol else 70
    score_l = int(round(puntuar(1) * 100 / max_disponible))
    score_s = int(round(puntuar(-1) * 100 / max_disponible))
    mejor = "ALCISTA" if score_l > score_s else "BAJISTA" if score_s > score_l else "NEUTRAL"
    return {"direccion": mejor, "score": max(score_l, score_s),
            "detalle": f"Score LONG {score_l}/100 · SHORT {score_s}/100", "bloqueo": mejor == "NEUTRAL"}


# ==========================================
# FILTROS FOREX (noticias de alto impacto y rollover)
# ==========================================
PAIS_A_DIVISA = {"US": "USD", "EU": "EUR", "DE": "EUR", "FR": "EUR", "IT": "EUR", "ES": "EUR",
                 "GB": "GBP", "JP": "JPY", "AU": "AUD", "CA": "CAD"}
DIVISAS_PAR = {"EURUSD=X": ("EUR", "USD"), "GBPUSD=X": ("GBP", "USD"), "USDJPY=X": ("USD", "JPY"),
               "AUDUSD=X": ("AUD", "USD"), "USDCAD=X": ("USD", "CAD"), "DX-Y.NYB": ("USD",)}


def es_fx(ticker):
    return ticker.endswith("=X") or ticker == "DX-Y.NYB"


def _eventos_nfp(ahora):
    """Nonfarm Payrolls: primer viernes de cada mes, 8:30 NY (respaldo si no hay API de calendario)."""
    out = []
    for off in (0, 1):
        y, m = ahora.year, ahora.month + off
        if m > 12:
            y, m = y + 1, m - 12
        d = datetime(y, m, 1, tzinfo=NY)
        while d.weekday() != 4:
            d += timedelta(days=1)
        d = d.replace(hour=8, minute=30)
        out.append({"ts": d.astimezone(timezone.utc), "divisa": "USD", "evento": "Nonfarm Payrolls (calendario recurrente)"})
    return out


@st.cache_data(ttl=900, show_spinner=False)
def obtener_eventos_proximos(dias=3):
    """Eventos de ALTO impacto de los próximos días. Devuelve (lista, fuente)."""
    ahora = datetime.now(timezone.utc)
    eventos, fuente = _eventos_nfp(ahora), "recurrente (solo NFP)"
    key = get_secret("FMP_API_KEY").strip()
    if key:
        ini = ahora.date().isoformat()
        fin = (ahora.date() + timedelta(days=dias)).isoformat()
        for url in ["https://financialmodelingprep.com/stable/economic-calendar",
                    "https://financialmodelingprep.com/api/v3/economic_calendar"]:
            try:
                r = requests.get(url, params={"from": ini, "to": fin, "apikey": key}, timeout=8)
                data = r.json()
                if isinstance(data, list) and data:
                    for e in data:
                        div = PAIS_A_DIVISA.get(e.get("country"))
                        if div and e.get("impact") == "High":
                            ts = pd.Timestamp(e["date"])
                            ts = ts.tz_localize("UTC") if ts.tzinfo is None else ts.tz_convert("UTC")
                            eventos.append({"ts": ts.to_pydatetime(), "divisa": div, "evento": e.get("event", "Evento")})
                    fuente = "FMP"
                    break
            except Exception:
                continue
    eventos.sort(key=lambda x: x["ts"])
    return eventos, fuente


def bloqueo_por_noticias(ticker, eventos, antes_h, despues_h, ahora=None):
    ahora = ahora or datetime.now(timezone.utc)
    divisas = set(DIVISAS_PAR.get(ticker, ()))
    for e in eventos:
        if e["divisa"] in divisas:
            dh = (e["ts"] - ahora).total_seconds() / 3600
            if -despues_h <= dh <= antes_h:
                cuando = f"en {dh:.1f}h" if dh >= 0 else f"hace {-dh:.1f}h"
                return f"Noticia de alto impacto ({e['divisa']}: {e['evento']}) {cuando}"
    return None


def en_rollover(ticker, ahora=None):
    ahora = ahora or datetime.now(timezone.utc)
    ny = ahora.astimezone(NY)
    if ny.weekday() < 5 and dtime(16, 45) <= ny.time() < dtime(17, 30):
        return "Rollover diario (16:45-17:30 NY): spreads ensanchados"
    return None


def aviso_obsolescencia(res):
    """El resultado se guarda en sesión: muestra su hora y avisa si el estado de algún mercado cambió."""
    ts = res.get("ts")
    if not ts:
        return
    edad_min = (datetime.now(timezone.utc) - ts).total_seconds() / 60
    hora = ts.astimezone(ZoneInfo(TZ_USUARIO)).strftime("%a %H:%M")
    cambiados = []
    for s in res["senales"]:
        try:
            est = estado_mercado(s["activo"], pd.Timestamp(s["hora_iso"]), res["cfg"]["max_antig"])
            if est["estado"] != s.get("estado_mercado"):
                cambiados.append(s["activo"])
        except Exception:
            continue
    if cambiados:
        st.warning(f"⏱️ Análisis de las {hora} (Santiago), hace {edad_min:.0f} min. Desde entonces cambió el estado de mercado de "
                   f"{len(cambiados)} activo(s) ({', '.join(cambiados[:6])}{'…' if len(cambiados) > 6 else ''}). "
                   "Pulsa **Ejecutar Análisis** para refrescar estados y señales.")
    elif edad_min > 20:
        st.info(f"⏱️ Análisis de las {hora} (Santiago), hace {edad_min:.0f} min.")
    else:
        st.caption(f"Análisis de las {hora} (Santiago), hace {edad_min:.0f} min.")


# ==========================================
# DESCARGA DE DATOS
# ==========================================
def _descargar_ticker(ticker, periodo, intervalo, reintentos=2):
    for _ in range(reintentos):
        try:
            df = yf.Ticker(ticker).history(period=periodo, interval=intervalo, auto_adjust=True)
            if df is not None and not df.empty:
                cols = [c for c in ["Open", "High", "Low", "Close", "Volume"] if c in df.columns]
                out = df[cols].copy()
                if "Volume" not in out:
                    out["Volume"] = 0.0
                return out
        except Exception:
            time.sleep(0.3)
    return None


def validar_datos_ohlcv(df, min_barras=60):
    requeridas = ["Open", "High", "Low", "Close"]
    if df is None or df.empty:
        return None, "Fuente sin velas"
    if any(c not in df.columns for c in requeridas):
        return None, "Faltan columnas OHLC requeridas"
    limpio = df.copy().sort_index()
    limpio = limpio.loc[~limpio.index.duplicated(keep="last")]
    if "Volume" not in limpio:
        limpio["Volume"] = 0.0
    limpio[requeridas + ["Volume"]] = limpio[requeridas + ["Volume"]].apply(
        pd.to_numeric, errors="coerce"
    )
    limpio = limpio.dropna(subset=requeridas)
    valido = (
        (limpio[requeridas] > 0).all(axis=1)
        & (limpio["High"] >= limpio["Low"])
        & (limpio["High"] >= limpio[["Open", "Close"]].max(axis=1))
        & (limpio["Low"] <= limpio[["Open", "Close"]].min(axis=1))
    )
    limpio = limpio.loc[valido].copy()
    limpio["Volume"] = limpio["Volume"].fillna(0.0).clip(lower=0.0)
    if len(limpio) < min_barras:
        return None, f"Solo {len(limpio)} velas OHLC válidas; se requieren {min_barras}"
    return limpio, None


@st.cache_data(ttl=900, show_spinner=False)
def cargar_datos_lote(tickers: tuple):
    """Descarga 1H, 4H y 1D por activo. 4H es obligatorio para autorizar dirección."""
    def tarea(t):
        h = _descargar_ticker(t, "3mo", "1h")
        # Yahoo Finance no ofrece 4H de forma consistente: se construye desde
        # las velas 1H para mantener una única fuente y evitar intervalos inválidos.
        h4 = agrupar_velas_4h(h, t) if h is not None and not h.empty else None
        d = _descargar_ticker(t, "2y", "1d")
        return t, h, h4, d
    with ThreadPoolExecutor(max_workers=6) as ex:
        return {t: (h, h4, d) for t, h, h4, d in ex.map(tarea, tickers)}


def agrupar_velas_4h(df, ticker):
    """Agrupa velas 1H en intervalos anclados al inicio local de cada sesión."""
    sesion = sesion_de(ticker)
    if sesion in SESIONES:
        zona, tramos = SESIONES[sesion]
        apertura = tramos[0][0]
    elif sesion == "FUT_US":
        zona, apertura = "America/New_York", dtime(18, 0)
    elif sesion == "FOREX":
        zona, apertura = "America/New_York", dtime(17, 0)
    else:
        zona, apertura = "UTC", dtime(0, 0)

    local = df.tz_localize(zona) if df.index.tz is None else df.tz_convert(zona)
    datos = local.copy()
    datos["_ULTIMA_VELA"] = local.index
    offset = pd.Timedelta(hours=apertura.hour, minutes=apertura.minute)
    agrupadas = datos.resample(
        "4h", origin="start_day", offset=offset, label="left", closed="left"
    ).agg({
        "Open": "first", "High": "max", "Low": "min", "Close": "last",
        "Volume": "sum", "_ULTIMA_VELA": "last"
    }).dropna(subset=["Open", "High", "Low", "Close"])
    ultima_vela = agrupadas.pop("_ULTIMA_VELA")
    agrupadas["FIN"] = ultima_vela.map(lambda inicio: fin_vela(ticker, inicio))
    return agrupadas


@st.cache_data(ttl=300, show_spinner=False)
def obtener_filtro_4h(ticker, datos_4h):
    """Filtro estructural obligatorio 4H. Solo utiliza velas cerradas.

    ALCISTA/BAJISTA exige alineación EMA20/50, pendiente de ambas medias,
    ADX >= 18 y DI dominante. MACD y BOS contrarios bloquean la autorización.
    """
    df4, error = validar_datos_ohlcv(datos_4h, min_barras=80)
    if error:
        return {"direccion": "SIN_DATOS", "bloqueo": True,
                "detalle": f"Datos 4H no fiables: {error}"}

    ahora = pd.Timestamp.now(tz=df4.index.tz) if df4.index.tz else pd.Timestamp.now()
    ultima = pd.Timestamp(df4.index[-1])
    fin_ultima = (pd.Timestamp(df4["FIN"].iloc[-1]) if "FIN" in df4.columns
                  else ultima + pd.Timedelta(hours=4))
    if fin_ultima > ahora:
        df4 = df4.iloc[:-1]
    if len(df4) < 80:
        return {"direccion": "SIN_DATOS", "bloqueo": True,
                "detalle": "Menos de 80 velas 4H cerradas"}

    # Se calculan las mismas variables técnicas y estructurales que en 1H.
    df4 = preparar_dataframe(df4.drop(columns=["FIN"], errors="ignore"), None)
    if df4 is None or len(df4) < 60:
        return {"direccion": "SIN_DATOS", "bloqueo": True,
                "detalle": "Historial 4H insuficiente tras calcular indicadores"}

    u = df4.iloc[-1]
    precio, e20, e50 = float(u["Close"]), float(u["EMA20"]), float(u["EMA50"])
    s20, s50 = float(u["S_EMA20"]), float(u["S_EMA50"])
    adx, pdi, mdi = float(u["ADX"]), float(u["PLUS_DI"]), float(u["MINUS_DI"])
    adx_prev = float(df4.iloc[-2]["ADX"])
    adx_rising = adx > adx_prev + 0.25
    # ADX >= 25 autoriza tendencia consolidada; entre 18-25 exige ADX ascendente.
    fuerza_4h_ok = adx >= 25 or (adx >= 18 and adx_rising)
    macd = float(u["MACD_HIST"])
    bos_up, bos_dn = bool(u["BOS_ALCISTA"]), bool(u["BOS_BAJISTA"])

    ema_up = precio > e20 > e50 and s20 > EPS_EMA20 and s50 > EPS_EMA50
    ema_dn = precio < e20 < e50 and s20 < -EPS_EMA20 and s50 < -EPS_EMA50
    di_up = pdi - mdi > 1.0
    di_dn = mdi - pdi > 1.0
    if ema_up and fuerza_4h_ok and di_up and macd >= 0 and not bos_dn:
        direccion = "ALCISTA"
    elif ema_dn and fuerza_4h_ok and di_dn and macd <= 0 and not bos_up:
        direccion = "BAJISTA"
    else:
        direccion = "LATERAL/NO_CONFIRMADA"

    detalle = (f"4H {direccion}; EMA20/50={'alcista' if ema_up else 'bajista' if ema_dn else 'sin alineación'}, "
               f"ADX {adx:.1f} ({'subiendo' if adx_rising else 'no sube'}), +DI {pdi:.1f}, -DI {mdi:.1f}, MACD hist {macd:.4g}, "
               f"BOS={'alcista' if bos_up else 'bajista' if bos_dn else 'sin ruptura'}")
    return {"direccion": direccion, "bloqueo": direccion not in ("ALCISTA", "BAJISTA"),
            "detalle": detalle, "adx": round(adx, 1), "plus_di": round(pdi, 1),
            "minus_di": round(mdi, 1), "adx_rising": bool(adx_rising), "hora_4h": df4.index[-1].isoformat()}


def quitar_vela_abierta(df, ticker=None):
    """Quita la última vela solo si de verdad sigue abierta (usa el cierre real de la sesión)."""
    if df is None or len(df) < 2:
        return df
    ahora = pd.Timestamp.now(tz=df.index.tz) if df.index.tz else pd.Timestamp.now()
    ini = df.index[-1]
    fin = fin_vela(ticker, ini) if (ticker and df.index.tz) else ini + pd.Timedelta(hours=1)
    return df.iloc[:-1] if fin > ahora else df


def calcular_tendencia_diaria(df_d):
    """
    Devuelve un DataFrame con:
      TREND : ALCISTA / BAJISTA / NEUTRAL (regla EMA50/EMA200 de siempre; no cambia).
      PESO  : -1..+1 = dirección x calidad de la pendiente de la EMA50 diaria.
              pendiente a favor   -> 1.00
              pendiente plana     -> 0.50
              pendiente en contra -> 0.25 (precio y medias ordenados, pero la EMA50 ya gira)
    Devuelve None si no hay al menos 50 velas diarias.
    """
    if df_d is None or len(df_d) < 50:
        return None
    c = df_d["Close"]
    e50 = c.ewm(span=50, adjust=False).mean()
    e200 = c.ewm(span=200, adjust=False).mean() if len(c) >= 200 else e50
    atr_d = calcular_atr(df_d).replace(0, np.nan)
    s50 = pendiente_rolling(e50, 5) / atr_d            # ATR diario por día

    alc = (c > e50) & (e50 >= e200)
    baj = (c < e50) & (e50 <= e200)
    trend = pd.Series("NEUTRAL", index=df_d.index, dtype=object)
    trend[alc] = "ALCISTA"
    trend[baj] = "BAJISTA"

    direccion = alc.astype(float) - baj.astype(float)  # +1, -1, 0
    s_dir = s50 * direccion                            # > 0 si la pendiente acompaña la dirección
    factor = np.where(s_dir > EPS_EMA50_1D, 1.0,
                      np.where(s_dir < -EPS_EMA50_1D, 0.25, 0.5))   # NaN cae en 0.5
    peso = direccion * factor
    return pd.DataFrame({"TREND": trend, "PESO": peso}, index=df_d.index)


def alinear_tendencia_diaria(idx_h, df_d):
    """Devuelve (etiquetas, pesos) alineados a las velas 1H, con shift(1) para evitar look-ahead."""
    vacio = (np.array(["NEUTRAL"] * len(idx_h), dtype=object), np.zeros(len(idx_h)))
    feats = calcular_tendencia_diaria(df_d)
    if feats is None:
        return vacio
    feats = feats.shift(1)  # sin look-ahead: cada vela usa el día anterior ya cerrado
    feats.index = pd.DatetimeIndex(feats.index).tz_localize(None).normalize()
    feats = feats[~feats.index.duplicated(keep="last")]
    fechas = pd.DatetimeIndex(idx_h).tz_localize(None).normalize()
    feats = feats.reindex(fechas, method="ffill")
    return (feats["TREND"].fillna("NEUTRAL").values,
            feats["PESO"].fillna(0.0).to_numpy(dtype=float))


def preparar_dataframe(df_h, df_d):
    df = df_h.copy()
    df["RSI"] = calcular_rsi(df)
    df["EMA20"] = calcular_ema(df, 20)
    df["EMA50"] = calcular_ema(df, 50)
    df["ATR"] = calcular_atr(df)
    df["ADX"], df["PLUS_DI"], df["MINUS_DI"] = calcular_adx(df, atr=df["ATR"])
    df["MACD"], df["MACD_SIGNAL"], df["MACD_HIST"] = calcular_macd(df)
    df["MFI"] = calcular_mfi(df)
    df["OBV"] = calcular_obv(df)
    df["BB_UPPER"], df["BB_LOWER"], df["BB_WIDTH"], df["BB_SQUEEZE"] = calcular_bollinger(df)
    df["RVOL"] = calcular_rvol(df)
    df["TREND_1D"], df["TREND_1D_W"] = alinear_tendencia_diaria(df.index, df_d)
    nivel_max = df["High"].shift(1).rolling(20, min_periods=20).max()
    nivel_min = df["Low"].shift(1).rolling(20, min_periods=20).min()
    max_previo, min_previo = nivel_max.shift(1), nivel_min.shift(1)
    barrido_alcista = (df["Low"] < nivel_min) & (df["Close"] > nivel_min)
    barrido_bajista = (df["High"] > nivel_max) & (df["Close"] < nivel_max)
    df["BARRIDO_LIQUIDEZ"] = (barrido_alcista | barrido_bajista).fillna(False)
    df["BOS_ALCISTA"] = (df["Close"] > nivel_max).fillna(False)
    df["BOS_BAJISTA"] = (df["Close"] < nivel_min).fillna(False)
    df["FALSA_RUPTURA"] = (
        ((df["Close"].shift(1) > max_previo) & (df["Close"] <= max_previo))
        | ((df["Close"].shift(1) < min_previo) & (df["Close"] >= min_previo))
        | df["BARRIDO_LIQUIDEZ"]
    ).fillna(False)
    df["RUPTURA_DEBIL"] = (
        ((df["Close"] > nivel_max) | (df["Close"] < nivel_min))
        & ((df["RVOL"] < 1.2) | (df["ADX"] < 20))
    ).fillna(False)
    df = calcular_pendientes(df)
    return df.dropna(subset=["RSI", "EMA50", "ADX", "MACD_HIST", "ATR"] + COLS_PEND)


@st.cache_data(ttl=21600, show_spinner=False)
def dias_hasta_earnings(ticker):
    """Días hasta el próximo resultado trimestral (None si no se conoce)."""
    try:
        cal = yf.Ticker(ticker).calendar
        fechas = None
        if isinstance(cal, dict):
            fechas = cal.get("Earnings Date")
        elif cal is not None and hasattr(cal, "index") and "Earnings Date" in cal.index:
            fechas = list(cal.loc["Earnings Date"].dropna())
        if not fechas:
            return None
        if not isinstance(fechas, (list, tuple)):
            fechas = [fechas]
        hoy = datetime.now().date()
        futuras = [(pd.Timestamp(f).date() - hoy).days for f in fechas]
        futuras = [d for d in futuras if d >= 0]
        return min(futuras) if futuras else None
    except Exception:
        return None


# ==========================================
# MOTOR DE CONFLUENCIA
# ==========================================
def conflicto_mfi_obv(f):
    if not f.get("tiene_vol"):
        return False
    s_mfi, s_obv = f.get("s_mfi", 0.0), f.get("s_obv", 0.0)
    dir_mfi = np.sign(s_mfi) if abs(s_mfi) > EPS_MFI else 0
    dir_obv = np.sign(s_obv) if abs(s_obv) > EPS_OBV else 0
    return bool(dir_mfi and dir_obv and dir_mfi != dir_obv)


def conflicto_divergencias(f):
    # Las divergencias regulares sugieren giro; las ocultas sugieren continuación.
    # Por eso una regular alcista y una oculta bajista pueden coexistir sin ser un
    # conflicto directo: normalmente provienen de pares de pivotes distintos.
    #
    # El RSI regular confirmado se neutraliza en su propio bloque, sin bloquear
    # automáticamente la señal global. Para MFI/OBV, solo divergencias regulares
    # confirmadas en sentidos opuestos constituyen un veto técnico.
    direcciones = {
        d["direccion"] for d in f.get("divergencias", [])
        if d.get("indicador") != "RSI"
        and d.get("tipo") == "regular"
        and d.get("estado") == "confirmada"
    }
    return len(direcciones) > 1


def evaluar_confluencia(f, bias_macro, umbral, permitir_shorts=True):
    """Score -100..+100. El máximo alcanzable se acumula POR BLOQUE (sin números mágicos):
    15+20+15+12+10+6+3+18+10 = 109. Todas las pendientes puntúan en la dirección del indicador.
    Devuelve además el aporte bruto de cada bloque en out["bloques"]."""
    score, maximo = 0.0, 0.0
    razones = []
    por_bloque = {}
    actual = ""

    def sumar(pts, desc):
        nonlocal score
        score += pts
        por_bloque[actual] = por_bloque.get(actual, 0.0) + pts
        razones.append(f"{desc} ({pts:+.1f})")

    def bloque(max_pts, nombre=""):
        nonlocal maximo, actual
        maximo += max_pts
        actual = nombre
        por_bloque.setdefault(nombre, 0.0)

    s_ema20, s_ema50 = f.get("s_ema20", 0.0), f.get("s_ema50", 0.0)
    s_macd, s_rsi, s_adx = f.get("s_macd", 0.0), f.get("s_rsi", 0.0), f.get("s_adx", 0.0)
    s_mfi, s_atr, s_bbw = f.get("s_mfi", 0.0), f.get("s_atr", 0.0), f.get("s_bbw", 0.0)
    di_diff = float(f["plus_di"]) - float(f["minus_di"])
    d = 1 if di_diff > 1.0 else -1 if di_diff < -1.0 else 0

    # 1) Macro (15)
    bloque(15, "macro")  # macro neutral no reduce el denominador
    if bias_macro != 0:
        sumar(15 * bias_macro, "Macro favorable a " + ("LARGO" if bias_macro > 0 else "SHORT"))

    # 2) Tendencia diaria (20): graduada por la pendiente de la EMA50 diaria
    bloque(20, "tendencia_1d")
    w = f.get("trend_1d_w")
    if w is None:  # compatibilidad si falta el peso
        w = {"ALCISTA": 1.0, "BAJISTA": -1.0}.get(f["trend_1d"], 0.0)
    if w != 0:
        lado = "Alcista" if w > 0 else "Bajista"
        calidad = ("pendiente a favor" if abs(w) > 0.9 else
                   "EMA50 plana" if abs(w) > 0.4 else "EMA50 girando en contra")
        sumar(20 * w, f"Tendencia 1D {lado} ({calidad}, EMA50/200)")

    # 3) Estructura 1H (15): el orden de EMAs puntúa completo solo si la EMA50 tiene pendiente
    bloque(15, "estructura_1h")
    if f["dir_1h"] == "ALCISTA":
        if s_ema50 > EPS_EMA50 and s_ema20 > EPS_EMA20:
            sumar(15, f"1H Alcista con EMAs ascendentes (EMA50 {s_ema50:+.3f} ATR/vela)")
        else:
            sumar(8, "1H Alcista pero EMAs planas/sin impulso")
    elif f["dir_1h"] == "BAJISTA":
        if s_ema50 < -EPS_EMA50 and s_ema20 < -EPS_EMA20:
            sumar(-15, f"1H Bajista con EMAs descendentes (EMA50 {s_ema50:+.3f} ATR/vela)")
        else:
            sumar(-8, "1H Bajista pero EMAs planas/sin impulso")

    # 4) MACD (12): aceleración = pendiente de 3 velas del histograma
    bloque(12, "macd")
    h = f["macd_hist"]
    if h > 0:
        pts, txt = (12, "acelerando") if s_macd > EPS_MACD else (4, "frenando") if s_macd < -EPS_MACD else (8, "estable")
        sumar(pts, f"MACD Alcista {txt} ({s_macd:+.3f} ATR/vela)")
    elif h < 0:
        pts, txt = (-12, "acelerando") if s_macd < -EPS_MACD else (-4, "frenando") if s_macd > EPS_MACD else (-8, "estable")
        sumar(pts, f"MACD Bajista {txt} ({s_macd:+.3f} ATR/vela)")

    # 5) ADX (10): fuerza modulada por pendiente y dirección DI.
    bloque(10, "adx")
    if f["adx"] >= 20 and d != 0:
        base = 10 if f["adx"] >= 25 else 5
        if s_adx > EPS_ADX:
            factor, estado = 1.0, "creciendo"
        elif s_adx < -EPS_ADX:
            factor, estado = 0.4, "cayendo"
        else:
            factor, estado = 0.75, "estable"
        sumar(base * factor * d, f"ADX {'Fuerte' if f['adx'] >= 25 else 'Moderado'} {estado} ({f['adx']:.0f}, {s_adx:+.2f}/vela)")

    # 6) Impulso: pendiente de EMA20 (4) y RSI (2), con zona muerta
    bloque(6, "impulso")
    if s_ema20 > EPS_EMA20:
        sumar(4, f"EMA20 ascendente ({s_ema20:+.3f} ATR/vela)")
    elif s_ema20 < -EPS_EMA20:
        sumar(-4, f"EMA20 descendente ({s_ema20:+.3f} ATR/vela)")
    else:
        razones.append("↔️ EMA20 plana: mercado lateral (0)")
    if s_rsi > EPS_RSI:
        sumar(2, f"RSI ganando fuerza ({s_rsi:+.1f} pts/vela)")
    elif s_rsi < -EPS_RSI:
        sumar(-2, f"RSI perdiendo fuerza ({s_rsi:+.1f} pts/vela)")

    # 7) Volatilidad en expansión (3): NO tiene dirección propia, confirma la del DI
    bloque(3, "volatilidad")
    if (s_bbw > EPS_VOLAT or s_atr > EPS_VOLAT) and not f["squeeze"]:
        sumar(3 * d, "Volatilidad expandiéndose a favor del movimiento")

    # 8) Volumen (18): RVOL, MFI y OBV. Peso fijo aunque falten datos fiables.
    bloque(18, "volumen")
    if f["tiene_vol"]:
        if f["rvol"] >= 1.4:
            if f["dir_1h"] == "ALCISTA":
                sumar(6, f"Volumen institucional RVOL ({f['rvol']:.1f}x)")
            elif f["dir_1h"] == "BAJISTA":
                sumar(-6, f"Volumen de venta RVOL ({f['rvol']:.1f}x)")
        if f["mfi"] < 100:
            if f["mfi"] > 55:
                sumar(4, f"MFI Acumulación ({f['mfi']:.0f})")
            elif f["mfi"] < 45:
                sumar(-4, f"MFI Distribución ({f['mfi']:.0f})")
        if s_mfi > EPS_MFI:
            sumar(2, f"MFI subiendo ({s_mfi:+.1f} pts/vela)")
        elif s_mfi < -EPS_MFI:
            sumar(-2, f"MFI bajando ({s_mfi:+.1f} pts/vela)")
        if f.get("s_obv", 0.0) > EPS_OBV:
            sumar(6, f"OBV acumulando ({f['s_obv']:+.2f} volúmenes medios/vela)")
        elif f.get("s_obv", 0.0) < -EPS_OBV:
            sumar(-6, f"OBV distribuyendo ({f['s_obv']:+.2f} volúmenes medios/vela)")

    # 9) Estructura (10): BOS/MSS + divergencia RSI regular confirmada.
    bloque(10, "bos_divergencia")   # ahora entra al denominador: máximo total = 109
    if f.get("bos_alcista"):
        sumar(6, "BOS/MSS alcista")
    elif f.get("bos_bajista"):
        sumar(-6, "BOS/MSS bajista")

    # Divergencias RSI opuestas confirmadas se neutralizan; no se suman ni compensan.
    div_rsi = [x for x in f.get("divergencias", [])
               if x.get("indicador") == "RSI" and x.get("tipo") == "regular"
               and x.get("estado") == "confirmada"]
    dirs_rsi = {x.get("direccion") for x in div_rsi}
    if dirs_rsi == {"ALCISTA", "BAJISTA"}:
        razones.append("⚠️ RSI: divergencias regulares alcista y bajista confirmadas; aporte neutral (0)")
    elif dirs_rsi == {"ALCISTA"}:
        sumar(4, "Divergencia RSI regular alcista confirmada")
    elif dirs_rsi == {"BAJISTA"}:
        sumar(-4, "Divergencia RSI regular bajista confirmada")

    if f["squeeze"]:
        razones.append("⚡ Compresión de Bollinger (Squeeze activo)")

    norm = (score / maximo) * 100 if maximo > 0 else 0.0

    if norm > 0 and f["rsi"] > 75 and s_macd < -EPS_MACD:
        norm -= 5
        razones.append("⚠️ Sobrecompra con MACD desacelerando (-5)")
    elif norm < 0 and f["rsi"] < 25 and s_macd > EPS_MACD:
        norm += 5
        razones.append("⚠️ Sobreventa con MACD recuperándose (+5)")

    bloques_out = {k: round(v, 1) for k, v in por_bloque.items()}
    familias = {
        "contexto_tendencia": por_bloque.get("macro", 0) + por_bloque.get("tendencia_1d", 0) + por_bloque.get("estructura_1h", 0),
        "momentum": por_bloque.get("macd", 0) + por_bloque.get("impulso", 0),
        "fuerza": por_bloque.get("adx", 0),
        "flujo": por_bloque.get("volumen", 0),
        "volatilidad": por_bloque.get("volatilidad", 0),
        "estructura_evento": por_bloque.get("bos_divergencia", 0),
    }
    out = {"score": round(norm, 1), "score_dir": round(norm, 1), "conviccion": round(abs(norm), 1),
           "senal": "ESPERA", "setup": "", "razones": razones, "maximo": maximo,
           "bloques": bloques_out, "familias_score": {k: round(v, 1) for k, v in familias.items()}}

    es_largo = norm >= umbral and f["adx"] >= 20
    es_corto = norm <= -umbral and f["adx"] >= 20 and permitir_shorts

    if es_largo:
        st_ = "RUPTURA / SQUEEZE" if f["squeeze"] or f["precio"] > f["bb_upper"] else "TENDENCIA (CONTINUACIÓN)"
        out.update(senal="COMPRA (LARGO)", setup=st_)
    elif es_corto:
        st_ = "RUPTURA / SQUEEZE" if f["squeeze"] or f["precio"] < f["bb_lower"] else "TENDENCIA (CONTINUACIÓN)"
        out.update(senal="SHORT (VENTA)", setup=st_)
    else:
        # Rebotes: giro = pendiente de MACD Y de RSI a favor durante 3 velas
        giro_alcista = s_macd > EPS_MACD and s_rsi > EPS_RSI
        giro_bajista = s_macd < -EPS_MACD and s_rsi < -EPS_RSI
        if (f["rsi"] < 32 and f["trend_1d"] != "BAJISTA" and bias_macro >= 0 and
                (f["div"] == "ALCISTA" or giro_alcista)):
            conv_rebote = 35 + (20 if f["div"] == "ALCISTA" else 0)
            conv_rebote += 15 if giro_alcista else 0
            conv_rebote += 10 if f["trend_1d"] == "ALCISTA" else 0
            conv_rebote += 10 if bias_macro > 0 else 0
            conv_rebote = min(float(umbral) - 1.0, float(conv_rebote))
            out.update(senal="COMPRA (LARGO)", setup="REBOTE / AGOTAMIENTO",
                       conviccion=round(max(0.0, conv_rebote), 1),
                       score_dir=round(max(0.0, conv_rebote), 1))
            razones.append(f"Rebote: RSI {f['rsi']:.0f} en soporte + divergencia/giro (MACD {s_macd:+.3f}, RSI {s_rsi:+.1f}/vela)")
        elif (permitir_shorts and f["rsi"] > 68 and f["trend_1d"] != "ALCISTA" and bias_macro <= 0 and
              (f["div"] == "BAJISTA" or giro_bajista)):
            conv_rebote = 35 + (20 if f["div"] == "BAJISTA" else 0)
            conv_rebote += 15 if giro_bajista else 0
            conv_rebote += 10 if f["trend_1d"] == "BAJISTA" else 0
            conv_rebote += 10 if bias_macro < 0 else 0
            conv_rebote = min(float(umbral) - 1.0, float(conv_rebote))
            out.update(senal="SHORT (VENTA)", setup="REBOTE / AGOTAMIENTO",
                       conviccion=round(max(0.0, conv_rebote), 1),
                       score_dir=round(-max(0.0, conv_rebote), 1))
            razones.append(f"Rebote: RSI {f['rsi']:.0f} en resistencia + divergencia/giro (MACD {s_macd:+.3f}, RSI {s_rsi:+.1f}/vela)")

    conflicto_volumen = f.get("conflicto_mfi_obv", conflicto_mfi_obv(f))
    conflicto_div = f.get("conflicto_divergencias", conflicto_divergencias(f))
    if (conflicto_volumen or conflicto_div) and out["senal"] != "ESPERA":
        motivo_conflicto = "Señal bloqueada: divergencias técnicas activas en direcciones opuestas" if conflicto_div else (
            "Señal bloqueada: MFI y OBV muestran flujos direccionales opuestos"
        )
        out.update(senal="ESPERA", setup="", conviccion=abs(out["score"]), score_dir=out["score"])
        razones.append(f"⚠️ {motivo_conflicto}")
    elif conflicto_volumen or conflicto_div:
        motivo_conflicto = "Conflicto técnico: divergencias activas en direcciones opuestas" if conflicto_div else (
            "Conflicto de flujo: MFI y OBV muestran direcciones opuestas"
        )
        razones.append(f"⚠️ {motivo_conflicto}")
    else:
        motivo_conflicto = ""

    if f.get("falsa_ruptura") and "RUPTURA" in out["setup"]:
        out.update(senal="ESPERA", setup="", conviccion=abs(out["score"]), score_dir=out["score"])
        motivo_conflicto = "Señal bloqueada: posible falsa ruptura, el precio volvió al rango"
        razones.append(f"⚠️ {motivo_conflicto}")
    elif f.get("ruptura_debil") and "RUPTURA" in out["setup"]:
        razones.append("⚠️ Ruptura sin confirmación suficiente: volumen relativo bajo o ADX débil")

    motivo_espera = ""
    if out["senal"] == "ESPERA":
        causas = []
        if motivo_conflicto:
            causas.append(motivo_conflicto)
        if abs(norm) < umbral:
            causas.append(f"score {norm:+.1f} no alcanza el umbral mínimo {umbral:.1f}")
        if abs(norm) >= umbral and f["adx"] < 20:
            causas.append(f"ADX {f['adx']:.1f} por debajo de 20")
        if norm <= -umbral and not permitir_shorts:
            causas.append("las operaciones SHORT están deshabilitadas")
        if not causas:
            causas.append("no se confirmó un setup de rebote")
        motivo_espera = "; ".join(causas)
        razones.append(f"⏸️ En espera: {motivo_espera}")

    out["motivo_espera"] = motivo_espera
    out["nivel_confluencia"] = nivel_confluencia(out["conviccion"])
    return out


def construir_alertas(f):
    alertas = []
    if f["cruce_macd"]:
        alertas.append(f"{'🟢' if f['cruce_macd'] == 'ALCISTA' else '🔴'} Cruce MACD {f['cruce_macd']}")
    if f["div"]:
        alertas.append(f"⚠️ Divergencia {f['div']}")
    if f.get("divergencias"):
        resumen = ", ".join(
            f"{d['indicador']} {d['direccion'].lower()} ({d['tipo']}, {d['estado']})"
            for d in f["divergencias"]
        )
        alertas.append(f"🧠 Divergencias: {resumen}")
    if f["cruce_rsi50"]:
        alertas.append(f"{'🚀' if f['cruce_rsi50'] == 'ALCISTA' else '📉'} RSI cruzó 50 ({f['cruce_rsi50']})")
    if f["squeeze"]:
        alertas.append("⚡ Bollinger Squeeze")
    if f.get("conflicto_mfi_obv"):
        alertas.append("⛔ Conflicto de flujo: MFI y OBV en direcciones opuestas")
    if f.get("conflicto_divergencias"):
        alertas.append("⛔ Divergencias técnicas en direcciones opuestas")
    if f.get("conflicto_divergencias_rsi"):
        alertas.append("⚠️ RSI: divergencias regulares alcista y bajista confirmadas; puntaje RSI neutralizado")
    if f["tiene_vol"] and f["rsi"] > 68 and f["mfi"] < 45:
        alertas.append("⚠️ Trampa: Subida sin volumen")
    if f["tiene_vol"] and f["rsi"] < 32 and f["mfi"] > 55:
        alertas.append("⚠️ Trampa: Bajada con absorción")
    if f.get("falsa_ruptura"):
        alertas.append("⛔ Posible falsa ruptura/barrido de liquidez: cierre de vuelta dentro del rango")
    elif f.get("ruptura_debil"):
        alertas.append("⚠️ Ruptura de rango sin confirmación de volumen o ADX")
    return alertas


def calcular_niveles_operacion(precio, atr, senal, sl_mult, rr):
    d = sl_mult * atr
    if "COMPRA" in senal:
        sl, tp = precio - d, precio + rr * d
    else:
        sl, tp = precio + d, precio - rr * d
    return ajustar_decimales(sl), ajustar_decimales(tp)


def determinar_estructura(f: dict) -> str:
    """Clasifica la estructura de mercado (BOS/MSS alcista/bajista o barrido de liquidez)."""
    if f.get("bos_alcista"):
        prefijo = "MSS" if f.get("dir_1h") == "BAJISTA" else "BOS"
        return f"{prefijo} alcista"
    if f.get("bos_bajista"):
        prefijo = "MSS" if f.get("dir_1h") == "ALCISTA" else "BOS"
        return f"{prefijo} bajista"
    if f.get("barrido_liquidez"):
        return "Barrido de liquidez"
    return "Sin ruptura estructural"


def analizar_activo(ticker, categoria, clase, df_h, df_4h, df_d, zona_macro, cfg):
    if df_h is None:
        return None
    df_h, _ = validar_datos_ohlcv(df_h)
    if df_h is None:
        return None
    df_h = quitar_vela_abierta(df_h, ticker)
    if df_h is None or len(df_h) < 60:
        return None

    tiene_vol = bool(df_h["Volume"].tail(30).sum() > 0)
    df = preparar_dataframe(df_h, df_d)
    if len(df) < 25:
        return None

    u, p = df.iloc[-1], df.iloc[-2]
    precio = float(u["Close"])
    e20, e50 = float(u["EMA20"]), float(u["EMA50"])
    h, hp = float(u["MACD_HIST"]), float(p["MACD_HIST"])
    rsi, rsi_prev = float(u["RSI"]), float(p["RSI"])

    f = {
        "precio": precio, "rsi": rsi, "rsi_prev": rsi_prev, "mfi": float(u["MFI"]),
        "adx": float(u["ADX"]), "plus_di": float(u["PLUS_DI"]), "minus_di": float(u["MINUS_DI"]),
        "macd_hist": h, "macd_hist_prev": hp, "atr": float(u["ATR"]),
        "bb_upper": float(u["BB_UPPER"]), "bb_lower": float(u["BB_LOWER"]),
        "squeeze": bool(u["BB_SQUEEZE"]),
        "rvol": float(u["RVOL"]) if tiene_vol else 1.0, "tiene_vol": tiene_vol,
        "trend_1d": u["TREND_1D"], "trend_1d_w": float(u["TREND_1D_W"]),
        "dir_1h": "ALCISTA" if precio > e20 > e50 else "BAJISTA" if precio < e20 < e50 else "NEUTRAL",
        "cruce_macd": "ALCISTA" if hp <= 0 < h else "BAJISTA" if hp >= 0 > h else None,
        "cruce_rsi50": "ALCISTA" if rsi_prev < 50 < rsi else "BAJISTA" if rsi_prev > 50 > rsi else None,
        "div": None,
        "divergencias": detectar_divergencias(df),
        "falsa_ruptura": bool(u["FALSA_RUPTURA"]),
        "barrido_liquidez": bool(u["BARRIDO_LIQUIDEZ"]),
        "bos_alcista": bool(u["BOS_ALCISTA"]),
        "bos_bajista": bool(u["BOS_BAJISTA"]),
        "ruptura_debil": bool(u["RUPTURA_DEBIL"])
    }
    f.update(features_pendiente(u))
    divergencias_regulares = {
        d["direccion"] for d in f["divergencias"]
        if d["tipo"] == "regular" and d["estado"] != "invalidada"
    }
    if len(divergencias_regulares) == 1:
        f["div"] = next(iter(divergencias_regulares))
    f["conflicto_mfi_obv"] = conflicto_mfi_obv(f)
    f["conflicto_divergencias"] = conflicto_divergencias(f)
    divergencias_rsi_confirmadas = [d for d in f["divergencias"]
        if d.get("indicador") == "RSI" and d.get("tipo") == "regular"
        and d.get("estado") == "confirmada"]
    f["conflicto_divergencias_rsi"] = len({d.get("direccion") for d in divergencias_rsi_confirmadas}) > 1
    estructura = determinar_estructura(f)

    # Filtro 4H obligatorio: no se permite que el score 1H/15m autorice
    # una operación si 4H no confirma la misma dirección.
    filtro_4h = obtener_filtro_4h(ticker, df_4h)
    motivo_filtro_4h = ""
    bias = sesgo_macro(clase, zona_macro, ticker, cfg.get("dxy_dir", 0), cfg.get("dxy_fuerza"))
    evaluacion = evaluar_confluencia(f, bias, cfg["umbral"], cfg["permitir_shorts"])
    if evaluacion["senal"] != "ESPERA":
        direccion_1h_obj = "ALCISTA" if "COMPRA" in evaluacion["senal"] else "BAJISTA"
        if filtro_4h.get("bloqueo", True):
            evaluacion.update(senal="ESPERA", setup="", conviccion=abs(evaluacion["score"]),
                              score_dir=evaluacion["score"])
            motivo_filtro_4h = f"Señal pausada: filtro 4H obligatorio no autoriza ({filtro_4h.get('detalle', 'sin datos')})"
        elif filtro_4h["direccion"] != direccion_1h_obj:
            evaluacion.update(senal="ESPERA", setup="", conviccion=abs(evaluacion["score"]),
                              score_dir=evaluacion["score"])
            motivo_filtro_4h = (f"Señal pausada: conflicto 4H ({filtro_4h['direccion']}) vs "
                                f"dirección 1H ({direccion_1h_obj})")
    alertas = construir_alertas(f)
    regimen_activo = clasificar_regimen(df, f["dir_1h"], f["trend_1d"], f["adx"])

    est = estado_mercado(ticker, df.index[-1], cfg["max_antig"])
    antiguedad_h = est["edad_h"]
    pre_apertura = False

    razones = list(evaluacion["razones"])
    motivo_espera = motivo_filtro_4h or evaluacion["motivo_espera"]
    if motivo_filtro_4h:
        razones.append(f"⏸️ {motivo_filtro_4h}")
    if evaluacion["senal"] != "ESPERA":
        pausar, motivo = False, ""
        if est["estado"] in ("RETRASO", "FERIADO"):
            pausar, motivo = True, f"Señal pausada: {est['detalle']}"
        elif est["estado"] == "APERTURA":
            razones.append("⚠️ Señal calculada con las últimas velas 1H cerradas; la vela de apertura aún está formándose")
        elif est["estado"] == "CERRADO":
            if cfg.get("permitir_pre_apertura"):
                pre_apertura = True
                razones.append(f"🌙 Plan pre-apertura: {est['detalle']}. Ejecutar al abrir; riesgo de gap sobre el SL")
            else:
                pausar, motivo = True, f"Señal pausada: {est['detalle']}"
        if pausar:
            evaluacion.update(senal="ESPERA", setup="", conviccion=abs(evaluacion["score"]),
                              score_dir=evaluacion["score"])
            motivo_espera = motivo
            razones.append(f"⏸️ {motivo_espera}")

    if evaluacion["senal"] != "ESPERA" and es_fx(ticker):
        bloqueo = en_rollover(ticker) if cfg.get("filtro_rollover") else None
        if not bloqueo and cfg.get("bloqueo_noticias"):
            bloqueo = bloqueo_por_noticias(ticker, cfg.get("eventos", []),
                                           cfg.get("noticias_antes_h", 4), cfg.get("noticias_despues_h", 1))
        if bloqueo:
            evaluacion.update(senal="ESPERA", setup="", conviccion=abs(evaluacion["score"]),
                              score_dir=evaluacion["score"])
            motivo_espera = f"Señal pausada: {bloqueo}"
            razones.append(f"⏸️ {motivo_espera}")

    # Calcular 15m para TODOS los activos: si 1H aún no da dirección,
    # se informa el mejor score LONG/SHORT sin autorizar ninguna operación.
    direccion_objetivo = None
    if evaluacion["senal"] != "ESPERA":
        direccion_objetivo = "ALCISTA" if "COMPRA" in evaluacion["senal"] else "BAJISTA"

    try:
        confirmacion_15m = obtener_confirmacion_15m(ticker, direccion_objetivo)
    except Exception as exc:
        confirmacion_15m = {
            "direccion": "SIN_DATOS", "score": None,
            "detalle": f"Error al calcular 15m: {type(exc).__name__}",
            "bloqueo": True
        }

    # 15m solo veta una señal que ya existe; nunca crea una señal por sí solo.
    if evaluacion["senal"] != "ESPERA" and cfg.get("requerir_15m"):
        if confirmacion_15m.get("bloqueo", True):
            evaluacion.update(senal="ESPERA", setup="", conviccion=abs(evaluacion["score"]),
                              score_dir=evaluacion["score"])
            motivo_espera = f"Señal pausada: confirmación 15m {confirmacion_15m['direccion']} "
            motivo_espera += f"({confirmacion_15m['detalle']})"
            razones.append(f"⏸️ {motivo_espera}")
        else:
            razones.append(f"✅ Confirmación 15m {direccion_objetivo}: {confirmacion_15m['detalle']}")
    elif evaluacion["senal"] != "ESPERA":
        razones.append(f"ℹ️ Score 15m informativo (filtro desactivado): {confirmacion_15m['detalle']}")

    sl = tp = 0.0
    if evaluacion["senal"] != "ESPERA":
        sl, tp = calcular_niveles_operacion(precio, f["atr"], evaluacion["senal"], cfg["sl_mult"], cfg["rr"])

    return {
        "categoria": categoria, "activo": ticker,
        "hora_señal": df.index[-1].strftime("%Y-%m-%d %H:%M"),
        "hora_iso": df.index[-1].isoformat(),
        "antiguedad_h": antiguedad_h,
        "mercado": est["etiqueta"], "estado_mercado": est["estado"], "reabre": est["reabre"],
        "pre_apertura": pre_apertura,
        "senal": evaluacion["senal"], "setup": evaluacion["setup"],
        "score": evaluacion["score"], "score_dir": evaluacion["score_dir"],
        "conviccion": evaluacion["conviccion"],
        "nivel_confluencia": evaluacion["nivel_confluencia"],
        "regimen_activo": regimen_activo,
        "filtro_4h": filtro_4h["direccion"],
        "filtro_4h_detalle": filtro_4h.get("detalle", ""),
        "filtro_4h_adx": filtro_4h.get("adx"),
        "confirmacion_15m": confirmacion_15m["direccion"],
        "confirmacion_15m_score": confirmacion_15m.get("score"),
        "confirmacion_15m_detalle": confirmacion_15m.get("detalle", ""),
        "divergencias": f["divergencias"],
        "ruptura": "Falsa" if f["falsa_ruptura"] else "Débil" if f["ruptura_debil"] else "—",
        "conflicto_mfi_obv": f["conflicto_mfi_obv"],
        "conflicto_divergencias": f["conflicto_divergencias"],
        "estructura": estructura,
        "trend_1d_w": f["trend_1d_w"],
        "bloques": evaluacion.get("bloques", {}),
        "familias_score": evaluacion.get("familias_score", {}),
        "motivo_espera": motivo_espera,
        "tendencia_1h": f["dir_1h"], "tendencia_1d": f["trend_1d"],
        "precio": ajustar_decimales(precio), "rsi": round(rsi, 1),
        "macd": ajustar_decimales(float(u["MACD"])),
        "macd_hist": ajustar_decimales(h),
        "mfi": round(f["mfi"], 1) if tiene_vol else None,
        "obv": round(float(u["OBV"]), 0) if tiene_vol else None,
        "plus_di": round(f["plus_di"], 1), "minus_di": round(f["minus_di"], 1),
        "pend_obv": round(f["s_obv"], 3) if tiene_vol else None,
        "adx": round(f["adx"], 1),
        "rvol": round(f["rvol"], 2) if tiene_vol else None,
        "squeeze": f["squeeze"], "atr": round(f["atr"], 4),
        "atr_pct": round(f["atr"] / precio * 100, 2),
        "stop_loss": sl, "take_profit": tp,
        "pend_ema20": round(f["s_ema20"], 3), "pend_macd": round(f["s_macd"], 3),
        "pend_rsi": round(f["s_rsi"], 2), "pend_adx": round(f["s_adx"], 2),
        "alertas": alertas,
        "razonamiento": " | ".join(razones + alertas),
        "df_reciente": df[["Close", "EMA20", "EMA50", "Volume"]].tail(50)
    }


def dimensionar_posicion(op, capital, riesgo_pct):
    """Riesgo/nocional en USD. En pares USD-base (USDJPY, USDCAD) el precio está en la divisa cotizada:
    1 unidad de precio = 1/precio USD, por eso las unidades (USD) = riesgo * precio / distancia."""
    riesgo_usd = capital * (riesgo_pct / 100)
    distancia_sl = abs(op["precio"] - op["stop_loss"])
    tk = op.get("activo", "")
    fac = 1.0 / op["precio"] if (tk.endswith("=X") and tk.startswith("USD") and op["precio"] > 0) else 1.0
    valor_usd = distancia_sl * fac                      # USD que se pierden por unidad al tocar el SL
    unidades = (riesgo_usd / valor_usd) if valor_usd > 0 else 0.0
    nocional = unidades * op["precio"] * fac
    ganancia = unidades * abs(op["take_profit"] - op["precio"]) * fac
    return {
        "riesgo_usd": riesgo_usd, "unidades": unidades, "nocional": nocional,
        "ganancia_potencial": ganancia,
        "ratio_rr": (ganancia / riesgo_usd) if riesgo_usd > 0 else 0.0,
        "apalancamiento": (nocional / capital) if capital > 0 else 0.0,
        "lotes": (unidades / 100000) if tk.endswith("=X") else None
    }


# ==========================================
# CORRELACIÓN (sin sesgo de fines de semana)
# ==========================================
def calcular_matriz_correlacion(datos: dict, tickers: list, dias: int = 60):
    """Solo días hábiles + correlación por pares completos (sin ffill)."""
    series = {}
    for t in tickers:
        par = datos.get(t)
        if par and len(par) == 2 and par[1] is not None and not par[1].empty:
            df_d = par[1]
            if "Close" in df_d.columns and len(df_d) >= 15:
                s = df_d["Close"].tail(dias + 5).copy()
                s.index = pd.DatetimeIndex(s.index).tz_localize(None).normalize()
                s = s[~s.index.duplicated(keep="last")]
                s = s[s.index.dayofweek < 5]          # cripto también en días hábiles
                series[t] = s.tail(dias)

    if len(series) < 2:
        return None, [], [], 0, 0.0

    df_precios = pd.DataFrame(series)
    rend = df_precios.pct_change(fill_method=None)
    corr_df = rend.corr(min_periods=15).round(2)
    if corr_df.empty:
        return None, [], [], 0, 0.0

    altas, coberturas, valores = [], [], []
    cols = list(corr_df.columns)
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            r = corr_df.loc[cols[i], cols[j]]
            if np.isnan(r):
                continue
            valores.append(r)
            item = {"par": f"{cols[i]} ↔ {cols[j]}", "corr": r, "t1": cols[i], "t2": cols[j]}
            if r >= 0.70:
                altas.append(item)
            elif r <= -0.25:
                coberturas.append(item)

    altas.sort(key=lambda x: x["corr"], reverse=True)
    coberturas.sort(key=lambda x: x["corr"])
    corr_media = float(np.mean(valores)) if valores else 0.0
    div_score = int(np.clip((0.85 - corr_media) / 0.85 * 100, 0, 100))
    return corr_df, altas, coberturas, div_score, corr_media


def estilo_correlacion(val):
    if pd.isna(val):
        return ""
    if val >= 0.75:
        return "background-color: rgba(255, 82, 82, 0.45); color: #ffffff; font-weight: bold;"
    if val >= 0.45:
        return "background-color: rgba(255, 167, 38, 0.35); color: #ffffff;"
    if val <= -0.40:
        return "background-color: rgba(0, 200, 83, 0.45); color: #ffffff; font-weight: bold;"
    if val <= -0.20:
        return "background-color: rgba(41, 182, 246, 0.35); color: #ffffff;"
    return "background-color: rgba(120, 144, 156, 0.15);"


def mostrar_matriz_correlacion(res):
    datos = res.get("datos", {})
    if not datos:
        st.info("Sin datos descargados para calcular correlaciones.")
        return

    st.markdown("### 🔗 Matriz de Correlación de Cartera")
    st.caption("Rendimientos diarios en días hábiles, correlación por pares completos. "
               "Ojo: un largo y un short correlacionados NO es concentración, es cobertura; "
               "la selección de operaciones ya lo tiene en cuenta usando la correlación efectiva.")

    ops_activas = [s["activo"] for s in res["senales"] if s["senal"] != "ESPERA"]
    todos = list(datos.keys())

    c1, c2 = st.columns([2, 1])
    with c1:
        opciones = []
        if len(ops_activas) >= 2:
            opciones.append("🎯 Señales Aprobadas (Cartera Activa)")
        opciones.extend(["📂 Todos los Activos Escaneados", "⚙️ Selección Personalizada"])
        conjunto = st.radio("Conjunto de Activos a Comparar:", opciones, horizontal=True)
    with c2:
        dias_corr = st.selectbox("Ventana de cálculo (días):", [30, 60, 90, 180, 365], index=1)

    if "Cartera Activa" in conjunto:
        tickers = ops_activas
    elif "Personalizada" in conjunto:
        tickers = st.multiselect("Elige activos a comparar:", todos, default=todos[:min(8, len(todos))])
    else:
        tickers = todos

    if len(tickers) < 2:
        st.warning("Selecciona al menos 2 activos.")
        return

    corr_df, altas, coberturas, div_score, corr_media = calcular_matriz_correlacion(datos, tickers, dias_corr)
    if corr_df is None or corr_df.empty:
        st.warning("Datos históricos insuficientes para calcular la correlación.")
        return

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Salud de Diversificación", f"{div_score}%")
    m2.metric("Correlación Promedio", f"{corr_media:+.2f}")
    m3.metric("Pares en Riesgo (r ≥ 0.70)", len(altas))
    m4.metric("Pares de Cobertura (r ≤ -0.25)", len(coberturas))

    if altas:
        st.warning(f"⚠️ {len(altas)} pares con correlación ≥ 0.70. Operar ambos en la misma dirección duplica el riesgo:")
        for a in altas[:6]:
            st.markdown(f"- **{a['par']}**: `{a['corr']:+.2f}`")
    if coberturas:
        with st.expander(f"🛡️ {len(coberturas)} coberturas naturales (correlación inversa)"):
            for cob in coberturas:
                st.markdown(f"- **{cob['par']}**: `{cob['corr']:+.2f}`")

    try:
        styler = corr_df.style
        styler = styler.map(estilo_correlacion) if hasattr(styler, "map") else styler.applymap(estilo_correlacion)
        st.dataframe(styler.format("{:+.2f}", na_rep="–"), width="stretch")
    except Exception:
        st.dataframe(corr_df, width="stretch")
    st.caption("🔴 Alta correlación (riesgo redundante) | 🟢 Negativa (cobertura) | ⚪ Descorrelacionado")


# ==========================================
# SELECCIÓN DE OPERACIONES (riesgo, correlación, filtros)
# ==========================================
def seleccionar_operaciones(oportunidades, datos, cfg, whitelist):
    """
    Devuelve (activas, cola, descartadas). cola/descartadas = lista de (op, motivo).
    Orden por convicción; correlación efectiva = corr * dir_i * dir_j.
    """
    riesgo_op = cfg["capital"] * cfg["riesgo_pct"] / 100
    riesgo_total = cfg["capital"] * cfg["riesgo_total_max"] / 100
    max_ops = int(riesgo_total // riesgo_op) if riesgo_op > 0 else 0

    corr_df = None
    if len(oportunidades) >= 2:
        corr_df, *_ = calcular_matriz_correlacion(datos, [o["activo"] for o in oportunidades], 60)

    activas, cola, descartadas = [], [], []
    for op in sorted(oportunidades, key=lambda x: x["conviccion"], reverse=True):
        if op["setup"] not in cfg["setups_ok"]:
            descartadas.append((op, f"Setup deshabilitado ({op['setup']})"))
            continue
        if whitelist is not None and op["activo"] not in whitelist:
            descartadas.append((op, "Fuera de la lista blanca (sin ventaja validada en backtest)"))
            continue
        if cfg["filtro_earnings"] and es_accion(op["activo"]):
            d = dias_hasta_earnings(op["activo"])
            if d is not None and d <= 2:
                descartadas.append((op, f"Resultados trimestrales en {d} día(s): riesgo de gap"))
                continue
        dim = dimensionar_posicion(op, cfg["capital"], cfg["riesgo_pct"])
        lev_max = cfg.get("max_lev_forex", cfg["max_lev"]) if tipo_instrumento(op["activo"]) == "forex" else cfg["max_lev"]
        if dim["apalancamiento"] > lev_max:
            descartadas.append((op, f"Requiere apalancamiento x{dim['apalancamiento']:.1f} (máx. x{lev_max:.1f})"))
            continue

        di = -1 if "SHORT" in op["senal"] else 1
        choque = None
        if corr_df is not None and op["activo"] in corr_df.index:
            for e in activas:
                if e["activo"] in corr_df.columns:
                    r = corr_df.loc[op["activo"], e["activo"]]
                    de = -1 if "SHORT" in e["senal"] else 1
                    if not np.isnan(r) and r * di * de >= cfg["umbral_corr"]:
                        choque = f"Correlación efectiva {r * di * de:+.2f} con {e['activo']} (mismo factor de riesgo)"
                        break
        if choque:
            cola.append((op, choque))
        elif len(activas) >= max_ops:
            cola.append((op, f"Límite de riesgo total ({max_ops} posiciones)"))
        else:
            activas.append(op)
    return activas, cola, descartadas


# ==========================================
# BACKTEST HONESTO
# ==========================================
def _filtro_4h_historico(df_h, ticker):
    """Devuelve la dirección 4H disponible en cada cierre de vela 1H.

    Solo usa velas 4H ya cerradas en cada instante; así el backtest aplica el
    mismo filtro estructural obligatorio que el análisis en vivo sin mirar al
    futuro.
    """
    vacio = pd.Series("SIN_DATOS", index=df_h.index, dtype=object)
    if df_h is None or df_h.empty:
        return vacio
    try:
        h4 = agrupar_velas_4h(df_h, ticker)
        if h4 is None or h4.empty:
            return vacio
        base = preparar_dataframe(h4.drop(columns=["FIN"], errors="ignore"), None)
        if base is None or base.empty:
            return vacio
        fines = pd.DatetimeIndex(h4.loc[base.index, "FIN"])
        direcciones = pd.Series("SIN_DATOS", index=df_h.index, dtype=object)
        for i, inicio in enumerate(df_h.index):
            cierre_1h = pd.Timestamp(inicio) + pd.Timedelta(hours=1)
            j = int(fines.searchsorted(cierre_1h, side="right") - 1)
            if j < 0:
                continue
            u = base.iloc[j]
            precio, e20, e50 = float(u["Close"]), float(u["EMA20"]), float(u["EMA50"])
            s20, s50 = float(u["S_EMA20"]), float(u["S_EMA50"])
            adx = float(u["ADX"])
            adx_prev = float(base.iloc[j-1]["ADX"]) if j > 0 else adx
            adx_rising = adx > adx_prev + 0.25
            fuerza_4h_ok = adx >= 25 or (adx >= 18 and adx_rising)
            pdi, mdi = float(u["PLUS_DI"]), float(u["MINUS_DI"])
            macd = float(u["MACD_HIST"])
            ema_up = precio > e20 > e50 and s20 > EPS_EMA20 and s50 > EPS_EMA50
            ema_dn = precio < e20 < e50 and s20 < -EPS_EMA20 and s50 < -EPS_EMA50
            di_up, di_dn = pdi - mdi > 1.0, mdi - pdi > 1.0
            if ema_up and fuerza_4h_ok and di_up and macd >= 0 and not bool(u["BOS_BAJISTA"]):
                direcciones.iloc[i] = "ALCISTA"
            elif ema_dn and fuerza_4h_ok and di_dn and macd <= 0 and not bool(u["BOS_ALCISTA"]):
                direcciones.iloc[i] = "BAJISTA"
        return direcciones
    except Exception as exc:
        print(f"Backtest 4H: error calculando filtro histórico para {ticker}: {exc}")
        return vacio


def _resolver_trade(largo, entrada, sl, tp, rr, riesgo, op_, hi, lo, cl, j_ini, j_max):
    """
    Resuelve un trade barra a barra.
    - Gap en la apertura más allá del SL => se llena en la apertura (pérdida > 1R).
    - SL y TP en la misma barra => se asume SL (conservador).
    """
    if j_max <= j_ini:
        return None
    for j in range(j_ini, j_max):
        if largo:
            if op_[j] <= sl:
                return (op_[j] - entrada) / riesgo, j, "SL"
            if lo[j] <= sl:
                return -1.0, j, "SL"
            if op_[j] >= tp:
                return (op_[j] - entrada) / riesgo, j, "TP"
            if hi[j] >= tp:
                return float(rr), j, "TP"
        else:
            if op_[j] >= sl:
                return (entrada - op_[j]) / riesgo, j, "SL"
            if hi[j] >= sl:
                return -1.0, j, "SL"
            if op_[j] <= tp:
                return (entrada - op_[j]) / riesgo, j, "TP"
            if lo[j] <= tp:
                return float(rr), j, "TP"
    j = j_max - 1
    r = ((cl[j] - entrada) if largo else (entrada - cl[j])) / riesgo
    return r, j, "TIEMPO"


def _confirmacion_15m_historica(df15, instante, direccion):
    """Filtro 15m causal: solo usa velas cerradas disponibles en instante.
    Score técnico simple y explícito; devuelve None si no hay historial suficiente.
    """
    if df15 is None or df15.empty:
        return None
    ts = pd.Timestamp(instante)
    ix = df15.index
    try:
        if ix.tz is not None and ts.tzinfo is None:
            ts = ts.tz_localize(ix.tz)
        elif ix.tz is None and ts.tzinfo is not None:
            ts = ts.tz_localize(None)
    except Exception:
        return None
    # Se resta un intervalo para excluir la vela 15m que aún pudiera estar abierta.
    j = int(ix.searchsorted(ts - pd.Timedelta(minutes=15), side="right") - 1)
    if j < 60:
        return None
    u, prev = df15.iloc[j], df15.iloc[j-1]
    d = 1 if direccion == "ALCISTA" else -1
    score = 0
    close, e20, e50 = float(u.Close), float(u.EMA20), float(u.EMA50)
    s20, s50 = float(u.S_EMA20), float(u.S_EMA50)
    ema_dir = 1 if close > e20 > e50 and s20 > EPS_EMA20 and s50 > EPS_EMA50 else -1 if close < e20 < e50 and s20 < -EPS_EMA20 and s50 < -EPS_EMA50 else 0
    di = float(u.PLUS_DI) - float(u.MINUS_DI)
    di_dir = 1 if di > 1 else -1 if di < -1 else 0
    macd_dir = 1 if float(u.MACD_HIST) > 0 and float(u.S_MACD) > EPS_MACD else -1 if float(u.MACD_HIST) < 0 and float(u.S_MACD) < -EPS_MACD else 0
    rsi_dir = 1 if float(u.RSI) >= 50 and float(u.S_RSI) > EPS_RSI else -1 if float(u.RSI) <= 50 and float(u.S_RSI) < -EPS_RSI else 0
    score += 25 if ema_dir == d else 0
    score += 20 if macd_dir == d else 0
    score += 20 if float(u.ADX) >= 20 and di_dir == d else 0
    score += 10 if rsi_dir == d else 0
    has_vol = float(df15.Volume.tail(30).sum()) > 0
    if has_vol:
        score += 10 if (float(u.MFI) >= 50 if d == 1 else float(u.MFI) <= 50) else 0
        score += 5 if (float(u.S_OBV) > EPS_OBV if d == 1 else float(u.S_OBV) < -EPS_OBV) else 0
        score += 5 if float(u.RVOL) >= 1.2 else 0
    opposing_bos = bool(u.BOS_BAJISTA) if d == 1 else bool(u.BOS_ALCISTA)
    if opposing_bos:
        return 0
    return int(score)


def estadisticas_walk_forward(trades):
    """Separación temporal 60/20/20 sin barajar operaciones."""
    if trades is None or len(trades) < 30:
        return None
    t = trades.sort_values("fecha").reset_index(drop=True)
    n = len(t); a=int(n*0.60); b=int(n*0.80)
    parts = [("Calibración 60%", t.iloc[:a]), ("Validación 20%", t.iloc[a:b]), ("Test final 20%", t.iloc[b:])]
    return pd.DataFrame([{"Periodo":name, **(estadisticas_R(g["R"]) or {})} for name,g in parts])


def tabla_calibracion_score(trades):
    """Tasa histórica de acierto por bandas de score; no se etiqueta como probabilidad predictiva."""
    if trades is None or trades.empty or "conviccion" not in trades:
        return pd.DataFrame()
    t=trades.copy()
    t["Banda score"] = pd.cut(t["conviccion"], bins=[0,50,60,70,80,90,100],
                              labels=["<50","50-60","60-70","70-80","80-90","90-100"], include_lowest=True)
    rows=[]
    for band,g in t.groupby("Banda score", observed=False):
        if len(g): rows.append({"Banda score":str(band),"Trades":len(g),"Acierto observado %":round(float((g.R>0).mean()*100),1),"Expectativa R":round(float(g.R.mean()),3)})
    return pd.DataFrame(rows)


def _backtest_core(ticker, umbral, sl_mult, rr, permitir_shorts, max_horas=96):
    """
    Sin st.* (apto para hilos). Usa datos 1H/4H y confirmación 15m causal.
    Limitaciones: macro histórico = 0; divergencias no simuladas; ventana 15m ~60 días.
    Coste proporcional al precio según tipo de instrumento, convertido a R.
    """
    h = _descargar_ticker(ticker, "1y", "1h")
    d = _descargar_ticker(ticker, "2y", "1d")
    # yfinance limita intradía 15m aproximadamente a 60 días: el backtest de precisión
    # se restringe a la ventana común para no simular confirmaciones inexistentes.
    raw15 = _descargar_ticker(ticker, "60d", "15m")
    if h is None or len(h) < 300 or raw15 is None or len(raw15) < 300:
        return None
    h, _ = validar_datos_ohlcv(h, min_barras=300)
    if h is None:
        return None
    h = quitar_vela_abierta(h, ticker)
    tiene_vol = bool(h["Volume"].sum() > 0)
    filtro_4h_h = _filtro_4h_historico(h, ticker)
    df15 = preparar_dataframe(raw15, None)
    if df15 is None or len(df15) < 100:
        return None
    df = preparar_dataframe(h, d)
    filtro_4h = filtro_4h_h.reindex(df.index, fill_value="SIN_DATOS")
    n = len(df)
    if n < 120:
        return None

    cols = ["Close", "RSI", "EMA20", "EMA50", "ADX", "PLUS_DI", "MINUS_DI", "MACD_HIST",
            "ATR", "MFI", "BB_UPPER", "BB_LOWER", "BB_SQUEEZE", "RVOL", "TREND_1D", "TREND_1D_W",
            "FALSA_RUPTURA", "BARRIDO_LIQUIDEZ", "BOS_ALCISTA", "BOS_BAJISTA",
            "RUPTURA_DEBIL"] + COLS_PEND
    rec = df[cols].to_dict("records")
    idx = df.index
    hi, lo, cl, op_ = df["High"].values, df["Low"].values, df["Close"].values, df["Open"].values
    coste_pct = COSTE_PCT[tipo_instrumento(ticker)]
    limite = timedelta(hours=max_horas)

    trades = []
    i = 50
    while i < n - 2:
        u, p = rec[i], rec[i - 1]
        precio = float(u["Close"])
        e20, e50 = float(u["EMA20"]), float(u["EMA50"])
        f = {
            "precio": precio, "rsi": float(u["RSI"]), "rsi_prev": float(p["RSI"]),
            "mfi": float(u["MFI"]), "adx": float(u["ADX"]),
            "plus_di": float(u["PLUS_DI"]), "minus_di": float(u["MINUS_DI"]),
            "macd_hist": float(u["MACD_HIST"]), "macd_hist_prev": float(p["MACD_HIST"]),
            "atr": float(u["ATR"]), "bb_upper": float(u["BB_UPPER"]), "bb_lower": float(u["BB_LOWER"]),
            "squeeze": bool(u["BB_SQUEEZE"]),
            "rvol": float(u["RVOL"]) if tiene_vol else 1.0, "tiene_vol": tiene_vol,
            "trend_1d": u["TREND_1D"], "trend_1d_w": float(u["TREND_1D_W"]),
            "dir_1h": "ALCISTA" if precio > e20 > e50 else "BAJISTA" if precio < e20 < e50 else "NEUTRAL",
            "cruce_macd": None, "cruce_rsi50": None, "div": None,
            "falsa_ruptura": bool(u["FALSA_RUPTURA"]),
            "barrido_liquidez": bool(u["BARRIDO_LIQUIDEZ"]),
            "bos_alcista": bool(u["BOS_ALCISTA"]),
            "bos_bajista": bool(u["BOS_BAJISTA"]),
            "ruptura_debil": bool(u["RUPTURA_DEBIL"])
        }
        f.update(features_pendiente(u))
        res = evaluar_confluencia(f, 0, umbral, permitir_shorts)
        if res["senal"] == "ESPERA":
            i += 1
            continue

        direccion = "ALCISTA" if "COMPRA" in res["senal"] else "BAJISTA"
        if filtro_4h_h.iloc[i] != direccion:
            i += 1
            continue
        conf15 = _confirmacion_15m_historica(df15, idx[i] + pd.Timedelta(hours=1), direccion)
        if conf15 is None or conf15 < UMBRAL_CONFIRMACION_15M:
            i += 1
            continue

        largo = "COMPRA" in res["senal"]
        entrada = float(op_[i + 1])
        riesgo = sl_mult * f["atr"]
        if riesgo <= 0:
            i += 1
            continue
        sl = entrada - riesgo if largo else entrada + riesgo
        tp = entrada + rr * riesgo if largo else entrada - rr * riesgo

        j_max = min(n, int(idx.searchsorted(idx[i + 1] + limite, side="right")))
        out = _resolver_trade(largo, entrada, sl, tp, rr, riesgo, op_, hi, lo, cl, i + 1, j_max)
        if out is None:
            i += 1
            continue
        r_res, j_fin, motivo = out
        coste_r = (coste_pct / 100 * entrada) / riesgo
        trades.append({
            "fecha": idx[i + 1], "activo": ticker, "senal": res["senal"], "setup": res["setup"],
            "conviccion": res["conviccion"], "score_15m": conf15,
            "score_dir": res.get("score_dir", res.get("score", 0)),
            "R": r_res - coste_r, "salida": motivo
        })
        i = j_fin + 1

    return pd.DataFrame(trades)


@st.cache_data(ttl=3600, show_spinner=False)
def simular_backtest(ticker, umbral, sl_mult, rr, permitir_shorts, max_horas=96):
    return _backtest_core(ticker, umbral, sl_mult, rr, permitir_shorts, max_horas)


def estadisticas_R(R):
    R = pd.Series(R).dropna()
    n = len(R)
    if n == 0:
        return None
    media = float(R.mean())
    sd = float(R.std(ddof=1)) if n > 1 else 0.0
    ic = 1.96 * sd / np.sqrt(n) if n > 1 else np.nan
    gan, per = R[R > 0].sum(), abs(R[R < 0].sum())
    curva = R.cumsum()
    return {
        "n": n, "win": float((R > 0).mean() * 100), "exp": media,
        "ic_inf": media - ic if not np.isnan(ic) else np.nan,
        "ic_sup": media + ic if not np.isnan(ic) else np.nan,
        "pf": float(gan / per) if per > 0 else 99.0,
        "dd": float((curva.cummax() - curva).max()), "total": float(R.sum())
    }


def veredicto(s):
    if s is None or s["n"] < 30:
        return "⚠️ Muestra insuficiente (<30 trades): no concluyente."
    if s["ic_inf"] > 0:
        return "✅ Ventaja estadísticamente significativa (IC95% > 0)."
    if s["exp"] > 0:
        return "🟡 Expectativa positiva pero NO significativa (el IC95% incluye 0)."
    return "🔴 Sin ventaja: expectativa ≤ 0 tras costes."


def tabla_por(bt, col):
    filas = []
    for k, g in bt.groupby(col, observed=True):
        s = estadisticas_R(g["R"])
        if s:
            filas.append({
                col: str(k), "Trades": s["n"], "Acierto %": round(s["win"], 1),
                "Expectativa (R)": round(s["exp"], 3),
                "IC95 inf": round(s["ic_inf"], 3) if not np.isnan(s["ic_inf"]) else None,
                "Profit Factor": round(s["pf"], 2), "Total R": round(s["total"], 1)
            })
    return pd.DataFrame(filas)


def tabla_por_bloque(df):
    """Expectativa (R) cuando el bloque puntuaba A FAVOR de la operación vs el resto."""
    d = df[df["bloques"].notna()].copy() if "bloques" in df else pd.DataFrame()
    if d.empty:
        return pd.DataFrame()
    parsed = d["bloques"].apply(lambda x: json.loads(x) if isinstance(x, str) and x else {})
    direccion = np.where(d["senal"].str.contains("SHORT"), -1.0, 1.0)
    R = d["R"].to_numpy(dtype=float)
    filas = []
    for nombre in sorted({k for p in parsed for k in p}):
        pts = np.array([p.get(nombre, 0.0) for p in parsed]) * direccion
        a = pts > 0
        filas.append({
            "Bloque": nombre,
            "N a favor": int(a.sum()),
            "Exp. a favor (R)": round(float(R[a].mean()), 3) if a.any() else None,
            "N resto": int((~a).sum()),
            "Exp. resto (R)": round(float(R[~a].mean()), 3) if (~a).any() else None,
        })
    return pd.DataFrame(filas)


def anadir_bucket(bt):
    bt = bt.copy()
    bt["bucket"] = pd.cut(
        bt["conviccion"], [0, 40, 60, 75, 90, 101],
        labels=["Débil (0-39)", "Neutral (40-59)", "Favorable (60-74)",
                "Alta confluencia (75-89)", "Excepcional (90-100)"],
        right=False
    )
    return bt


def mostrar_metricas(s):
    b1, b2, b3, b4, b5 = st.columns(5)
    b1.metric("Operaciones", s["n"])
    b2.metric("Tasa de Acierto", f"{s['win']:.1f}%")
    b3.metric("Expectativa", f"{s['exp']:+.3f}R")
    b4.metric("Profit Factor", f"{s['pf']:.2f}")
    b5.metric("Máx. Drawdown", f"{s['dd']:.1f}R")
    if not np.isnan(s["ic_inf"]):
        st.caption(f"IC 95% de la expectativa: [{s['ic_inf']:+.3f}R, {s['ic_sup']:+.3f}R]")
    st.info(veredicto(s))


def mostrar_desgloses(bt):
    bt = anadir_bucket(bt).sort_values("fecha")
    st.markdown("##### 🎚️ Rendimiento por banda de confluencia (no es probabilidad de éxito)")
    st.dataframe(tabla_por(bt, "bucket"), width="stretch", hide_index=True)
    st.markdown("##### 🧩 Rendimiento por tipo de setup")
    st.dataframe(tabla_por(bt, "setup"), width="stretch", hide_index=True)
    st.markdown("##### ↕️ Largos vs Shorts")
    st.dataframe(tabla_por(bt, "senal"), width="stretch", hide_index=True)
    if len(bt) >= 20:
        corte = int(len(bt) * 0.6)
        s_is, s_oos = estadisticas_R(bt["R"].iloc[:corte]), estadisticas_R(bt["R"].iloc[corte:])
        st.markdown("##### 🔬 Consistencia temporal (primer 60% vs último 40% de los trades)")
        ca, cb = st.columns(2)
        ca.metric("En muestra (60%)", f"{s_is['exp']:+.3f}R", f"{s_is['n']} trades", delta_color="off")
        cb.metric("Fuera de muestra (40%)", f"{s_oos['exp']:+.3f}R", f"{s_oos['n']} trades", delta_color="off")
        st.caption("Si la expectativa se desploma o cambia de signo en el tramo final, es señal de sobreajuste/ruido. "
                   "Esto no sustituye un walk-forward con re-optimización.")


# ==========================================
# DIARIO DE SEÑALES (SQLite)
# ==========================================
# Columnas añadidas sobre la tabla base. Se migran solas con ALTER TABLE.
COLUMNAS_DIARIO_NUEVAS = {
    "regimen": "TEXT",
    "version_modelo": "TEXT",
    "trend_1d": "TEXT",
    "trend_1d_w": "REAL",
    "filtro_4h": "TEXT",
    "conf_15m": "REAL",
    "estructura": "TEXT",
    "score": "REAL",
    "bloques": "TEXT",          # JSON {bloque: puntos brutos}
    "atr_pct": "REAL",
    "estado_mercado": "TEXT",
    "pre_apertura": "INTEGER",
}


def abrir_diario():
    """Abre SQLite con espera y WAL para evitar bloqueos entre sesiones."""
    con = sqlite3.connect(DB_PATH, timeout=SQLITE_TIMEOUT_S)
    con.execute(f"PRAGMA busy_timeout={SQLITE_TIMEOUT_S * 1000}")
    con.execute("PRAGMA journal_mode=WAL")
    return con


def diario_init():
    con = abrir_diario()
    con.execute("""CREATE TABLE IF NOT EXISTS senales (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        registrado TEXT, activo TEXT, categoria TEXT, senal TEXT, setup TEXT,
        conviccion REAL, hora_iso TEXT, precio REAL, stop_loss REAL, take_profit REAL, rr REAL,
        estado TEXT DEFAULT 'ABIERTA', r_resultado REAL, cierre TEXT,
        UNIQUE(activo, hora_iso, senal))""")
    existentes = {fila[1] for fila in con.execute("PRAGMA table_info(senales)").fetchall()}
    for col, tipo in COLUMNAS_DIARIO_NUEVAS.items():
        if col not in existentes:
            con.execute(f"ALTER TABLE senales ADD COLUMN {col} {tipo}")
    # Las señales anteriores a v3.11 quedan etiquetadas para poder separarlas en el análisis.
    con.execute("UPDATE senales SET version_modelo='legacy' WHERE version_modelo IS NULL")
    con.commit()
    con.close()


def diario_guardar(ops, rr):
    diario_init()
    con = abrir_diario()
    nuevos = 0
    for o in ops:
        fila = {
            "registrado": datetime.now().isoformat(timespec="minutes"),
            "activo": o["activo"], "categoria": o["categoria"],
            "senal": o["senal"], "setup": o["setup"], "conviccion": o["conviccion"],
            "hora_iso": o["hora_iso"], "precio": o["precio"],
            "stop_loss": o["stop_loss"], "take_profit": o["take_profit"], "rr": rr,
            "regimen": o.get("regimen_activo"),
            "version_modelo": VERSION_MODELO,
            "trend_1d": o.get("tendencia_1d"),
            "trend_1d_w": o.get("trend_1d_w"),
            "filtro_4h": o.get("filtro_4h"),
            "conf_15m": o.get("confirmacion_15m_score"),
            "estructura": o.get("estructura"),
            "score": o.get("score"),
            "bloques": json.dumps(o.get("bloques", {})),
            "atr_pct": o.get("atr_pct"),
            "estado_mercado": o.get("estado_mercado"),
            "pre_apertura": int(bool(o.get("pre_apertura"))),
        }
        cols = ", ".join(fila)
        marcas = ", ".join("?" * len(fila))
        cur = con.execute(f"INSERT OR IGNORE INTO senales ({cols}) VALUES ({marcas})",
                          tuple(fila.values()))
        nuevos += cur.rowcount
    con.commit()
    con.close()
    return nuevos


def diario_leer():
    diario_init()
    con = abrir_diario()
    df = pd.read_sql_query("SELECT * FROM senales ORDER BY id DESC", con)
    con.close()
    return df


def diario_resolver(max_horas):
    """Resuelve señales ABIERTAS con datos 1H posteriores a la señal. Devuelve nº resueltas."""
    diario_init()
    con = abrir_diario()
    abiertas = con.execute(
        "SELECT id, activo, senal, hora_iso, precio, stop_loss, take_profit, rr FROM senales WHERE estado='ABIERTA'"
    ).fetchall()
    resueltas = 0
    cache = {}
    for (sid, activo, senal, hora_iso, precio, sl, tp, rr) in abiertas:
        try:
            if activo not in cache:
                cache[activo] = quitar_vela_abierta(_descargar_ticker(activo, "3mo", "1h"), activo)
            df = cache[activo]
            if df is None or df.empty:
                continue
            t0 = pd.Timestamp(hora_iso)
            post = df[df.index > t0]
            if post.empty:
                continue
            riesgo = abs(precio - sl)
            if riesgo <= 0:
                continue
            largo = "COMPRA" in senal
            idx = post.index
            j_max = int(idx.searchsorted(t0 + timedelta(hours=max_horas), side="right"))
            j_max = min(j_max, len(post))
            out = _resolver_trade(largo, precio, sl, tp, rr or 2.0, riesgo,
                                  post["Open"].values, post["High"].values, post["Low"].values,
                                  post["Close"].values, 0, j_max)
            if out is None:
                continue
            r, j_fin, motivo = out
            ventana_cumplida = pd.Timestamp.now(tz=idx.tz) >= t0 + timedelta(hours=max_horas) if idx.tz \
                else pd.Timestamp.now() >= t0 + timedelta(hours=max_horas)
            if motivo == "TIEMPO" and not ventana_cumplida:
                continue
            r -= (COSTE_PCT[tipo_instrumento(activo)] / 100 * precio) / riesgo
            con.execute("UPDATE senales SET estado=?, r_resultado=?, cierre=? WHERE id=?",
                        (motivo, float(r), idx[j_fin].isoformat(), sid))
            resueltas += 1
        except Exception as e:
            print(f"Diario: error resolviendo {activo}: {e}")
            continue
    con.commit()
    con.close()
    return resueltas


# ==========================================
# BARRA LATERAL
# ==========================================
with st.sidebar:
    st.markdown("### ⚙️ Parámetros de Trading")
    capital = st.number_input("💰 Capital Total ($)", min_value=10.0, value=100.0, step=50.0)
    riesgo_pct = st.number_input("⚠️ Riesgo por Operación (%)", 0.1, 10.0, 2.0, 0.5)
    riesgo_total_max = st.number_input("🧯 Riesgo Total Máx. Abierto (%)", 1.0, 30.0, 6.0, 1.0)
    max_lev = st.number_input("🏦 Apalancamiento máx. permitido (x)", 1.0, 20.0, 3.0, 0.5,
                              help="Las señales que exijan más se descartan por inviables con tu capital.")
    max_lev_forex = st.number_input("💱 Apalancamiento máx. Forex (x)", 1.0, 100.0, 20.0, 1.0,
                                    help="El SL de 1H en forex es muy corto (~0.1% del precio), así que el apalancamiento "
                                         "resultante es ~riesgo% / SL%. Con 2% de riesgo ronda 15-25x.")

    st.markdown("---")
    st.markdown("### 🎯 Reglas de Entrada")
    st.info("Filtro 4H obligatorio activo: bloquea señales si 4H está lateral, sin datos fiables o contradice la dirección 1H. Las velas 4H se construyen desde los datos 1H.")
    umbral = st.slider("Umbral Confluencia (Score)", 40, 90, 55, 5,
                       help="Score normalizado contra el máximo alcanzable (109 puntos, calculado por bloques). Calibra con el backtest.")
    sl_mult = st.slider("Stop Loss (× ATR)", 1.0, 3.5, 1.5, 0.25)
    rr = st.slider("Ratio R:B Objetivo (1:X)", 1.0, 4.0, 2.0, 0.5)
    permitir_shorts = st.checkbox("Permitir Operaciones SHORT", value=True)
    max_antig = st.slider("Retraso máx. de datos en sesión (h)", 0.5, 6.0, 1.0, 0.5,
                          help="Con el mercado ABIERTO, horas de retraso tolerado respecto a la vela esperada. "
                               "Con el mercado cerrado no aplica: se usa el calendario de sesiones.")
    permitir_pre_apertura = st.checkbox("Permitir plan pre-apertura (mercado cerrado)", value=False,
                                        help="Mantiene señales calculadas con el cierre para ejecutarlas al abrir. "
                                             "Riesgo: el gap de apertura puede saltarse el SL.")
    requerir_15m = st.checkbox("Exigir confirmación 15m para habilitar señales", value=True,
                              help="Exige confirmación 15m por score de 100 puntos: EMA20/50, MACD, ADX/DI, RSI, MFI, OBV, RVOL y BOS/MSS/divergencias. "
                                   "Requiere al menos 65 puntos; el backtest usa el mismo umbral. Bloquea conflictos técnicos fuertes.")
    max_horas = st.slider("Duración máx. de una operación (horas)", 24, 240, 96, 24,
                          help="Salida por tiempo en backtest y diario.")
    setups_ok = st.multiselect("Setups habilitados", SETUPS, default=SETUPS,
                               help="Desactiva los que el backtest muestre con expectativa negativa.")

    st.markdown("---")
    st.markdown("### 🛡️ Filtros de Riesgo")
    umbral_corr = st.slider("Correlación efectiva máx. entre posiciones", 0.5, 0.95, 0.70, 0.05)
    filtro_earnings = st.checkbox("Evitar acciones con resultados en ≤2 días", value=True)
    hay_wl = bool(st.session_state.get("whitelist"))
    usar_whitelist = st.checkbox("Solo activos validados en backtest (lista blanca)", value=False, disabled=not hay_wl,
                                 help="Se genera en la pestaña Backtest → 'Backtest de universo'.")
    autolog = st.checkbox("📓 Registrar señales aprobadas en el diario", value=True)
    usar_futuros = st.checkbox("📈 Índices EE.UU. con futuros (casi 24h)", value=False,
                               help="Sustituye ^GSPC, ^NDX y ^RUT por ES=F, NQ=F y RTY=F (CME: dom 18:00 ET a vie 17:00 ET, "
                                    "pausa 17:00-18:00 ET). Evita que aparezcan 'cerrados' fuera del horario de la bolsa. "
                                    "IBEX, FTSE y Nikkei siguen con su horario de contado.")

    st.markdown("---")
    st.markdown("### 💱 Filtros Forex")
    bloqueo_noticias = st.checkbox("Bloquear cerca de noticias de alto impacto", value=True,
                                   help="Usa FMP_API_KEY cuando está disponible; sin ella conserva el NFP recurrente.")
    noticias_antes_h = st.slider("Horas ANTES de la noticia", 0.0, 12.0, 4.0, 0.5, disabled=not bloqueo_noticias)
    noticias_despues_h = st.slider("Horas DESPUÉS de la noticia", 0.0, 6.0, 1.0, 0.5, disabled=not bloqueo_noticias)
    filtro_rollover = st.checkbox("Evitar rollover (16:45-17:30 NY)", value=True,
                                  help="Spreads ensanchados: un SL de 1H se activa en falso.")

    st.markdown("---")
    st.markdown("### 📂 Categorías de Activos")
    categorias_seleccionadas = st.multiselect("Filtrar universos:", list(CATEGORIAS.keys()),
                                              default=list(CATEGORIAS.keys()))

    st.markdown("---")
    st.markdown("### 🔌 Diagnóstico del Sistema")
    st.caption(f"{'🟢' if get_secret('GROQ_API_KEY') else '🟡'} LLM Groq (solo redacción macro)  \n"
               f"{'🟢' if classifier_finbert else '🟡'} FinBERT NLP  \n"
               "🟢 Calendario macro FRED (sin key)  \n"
               f"🏷️ Modelo: {VERSION_MODELO}")

cfg = {
    "capital": capital, "riesgo_pct": riesgo_pct, "riesgo_total_max": riesgo_total_max,
    "umbral": umbral, "sl_mult": sl_mult, "rr": rr, "permitir_shorts": permitir_shorts,
    "max_antig": max_antig, "max_horas": max_horas, "max_lev": max_lev,
    "setups_ok": setups_ok, "umbral_corr": umbral_corr, "filtro_earnings": filtro_earnings,
    "usar_whitelist": usar_whitelist, "autolog": autolog,
    "permitir_pre_apertura": permitir_pre_apertura,
    "requerir_15m": requerir_15m,
    "max_lev_forex": max_lev_forex, "bloqueo_noticias": bloqueo_noticias,
    "noticias_antes_h": noticias_antes_h, "noticias_despues_h": noticias_despues_h,
    "filtro_rollover": filtro_rollover, "usar_futuros": usar_futuros
}

# ==========================================
# INTERFAZ PRINCIPAL
# ==========================================
st.markdown('<p class="main-header">⚡ Agente de Trading Macro Pro</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Macro Cuantitativo + Confluencia Multi-Temporal (1D + 4H + 1H + 15m) + Pendientes de Indicadores + Gestión de Riesgo</p>',
            unsafe_allow_html=True)

macro_data = obtener_analisis_macro_completo()
barometro = macro_data["barometro"]
regimen = macro_data["regimen"]
color_regimen = macro_data["color_regimen"]
sentimiento = macro_data["sentimiento"]
cfg["dxy_dir"] = macro_data["dxy_dir"]
cfg["dxy_fuerza"] = macro_data["dxy_fuerza"]
cfg["eventos"], fuente_eventos = obtener_eventos_proximos()

def _formatear_cambio(val, sufijo=" hoy", es_bps=False):
    if val is None or pd.isna(val) or np.isnan(val):
        return f"0.0 pb{sufijo}" if es_bps else f"0.00%{sufijo}"
    try:
        fval = float(val)
        if np.isnan(fval):
            return f"0.0 pb{sufijo}" if es_bps else f"0.00%{sufijo}"
        return f"{fval:+0.1f} pb{sufijo}" if es_bps else f"{fval:+0.2f}%{sufijo}"
    except Exception:
        return f"0.0 pb{sufijo}" if es_bps else f"0.00%{sufijo}"

c1, c2, c3, c4, c5, c6 = st.columns(6)
with c1:
    vix = barometro.get("VIX", {})
    vix_precio = html.escape(str(vix.get('precio', 'N/A')))
    st.markdown(f"""<div class="barometer-card">
        <div class="barometer-title">VIX (Miedo / Volatilidad)</div>
        <div class="barometer-value" style="color:{'#ff5252' if vix.get('precio', 0) > 22 else '#00e676'};">{vix_precio}</div>
        <small>{html.escape(_formatear_cambio(vix.get('cambio_pct')))}</small></div>""", unsafe_allow_html=True)
with c2:
    tnx = barometro.get("BONO_10A", {})
    tnx_precio = html.escape(str(tnx.get('precio', 'N/A')))
    st.markdown(f"""<div class="barometer-card">
        <div class="barometer-title">Bono EE.UU. 10Y (Yield)</div>
        <div class="barometer-value" style="color:#ffa726;">{tnx_precio}%</div>
        <small>{html.escape(_formatear_cambio(tnx.get('cambio_bps'), es_bps=True))}</small></div>""", unsafe_allow_html=True)
with c3:
    dxy = barometro.get("DXY", {})
    dxy_sufijo = " hoy · " + ("USD fuerte" if dxy.get("ema_dir", 0) > 0 else "USD débil")
    dxy_precio = html.escape(str(dxy.get('precio', 'N/A')))
    st.markdown(f"""<div class="barometer-card">
        <div class="barometer-title">Dólar DXY</div>
        <div class="barometer-value" style="color:#42a5f5;">{dxy_precio}</div>
        <small>{html.escape(_formatear_cambio(dxy.get('cambio_pct'), sufijo=dxy_sufijo))}</small></div>""",
                unsafe_allow_html=True)
with c4:
    spy = barometro.get("SPY", {})
    spy_precio = html.escape(str(spy.get('precio', 'N/A')))
    st.markdown(f"""<div class="barometer-card">
        <div class="barometer-title">S&P 500 (SPY)</div>
        <div class="barometer-value" style="color:{'#00e676' if spy.get('cambio_pct', 0) >= 0 else '#ff5252'};">{USD}{spy_precio}</div>
        <small>{html.escape(_formatear_cambio(spy.get('cambio_pct')))}</small></div>""", unsafe_allow_html=True)
with c5:
    credito = barometro.get("CREDITO_LIQUIDEZ", {})
    cred_pct = credito.get("cambio_pct")
    credito_valor = f"{float(cred_pct):+0.2f}%" if (credito.get("ok") and cred_pct is not None and not pd.isna(cred_pct) and not np.isnan(cred_pct)) else "N/D"
    st.markdown(f"""<div class="barometer-card">
        <div class="barometer-title">Crédito (proxy HYG−IEF)</div>
        <div class="barometer-value" style="color:{'#bdbdbd' if not credito.get('ok') else '#00e676' if credito.get('cambio_pct', 0) >= 0 else '#ff5252'};">
            {html.escape(str(credito_valor))}</div>
        <small>Retorno relativo · proxy, no mide liquidez directamente</small></div>""", unsafe_allow_html=True)
with c6:
    score_fb = sentimiento.get("score_finbert", 0.0)
    score_fb_val = 0.0 if (score_fb is None or pd.isna(score_fb) or np.isnan(score_fb)) else float(score_fb)
    st.markdown(f"""<div class="barometer-card">
        <div class="barometer-title">FinBERT Sentimiento</div>
        <div class="barometer-value" style="color:{'#00e676' if score_fb_val > 0.05 else '#ff5252' if score_fb_val < -0.05 else '#bdbdbd'};">{score_fb_val:+0.3f}</div>
        <small>Ponderado por recencia</small></div>""", unsafe_allow_html=True)

st.markdown(f"""<div style="background: rgba(30, 34, 45, 0.7); border-radius: 8px; padding: 10px 18px; margin: 12px 0; border-left: 5px solid {color_regimen}; display: flex; justify-content: space-between; align-items: center;">
    <div><strong>🏛️ RÉGIMEN MACRO:</strong> <span style="color:{color_regimen}; font-weight:bold;">{html.escape(str(regimen))}</span> &nbsp;|&nbsp; <strong>Zona (reglas):</strong> {html.escape(str(sentimiento['zona']))} (Confianza: {sentimiento['nivel_confianza'] * 100:.0f}%)</div>
    <div style="font-size:0.85rem; color:#90a4ae;">Caché Macro: 15 min</div>
</div>""", unsafe_allow_html=True)

# ==========================================
# DISPARADOR
# ==========================================
activos_unicos = list(dict.fromkeys(mapear_activo(a, usar_futuros) for c in categorias_seleccionadas for a in CATEGORIAS[c]["activos"]))

col_btn, col_info = st.columns([2, 5])
with col_btn:
    btn_ejecutar = st.button("🚀 Ejecutar Análisis Técnico Completo", type="primary",
                             width="stretch", disabled=not activos_unicos)
with col_info:
    st.markdown(
        f"<div style='padding-top:8px; color:#90a4ae;'>🎯 <strong>{len(activos_unicos)}</strong> activos en "
        f"<strong>{len(categorias_seleccionadas)}</strong> universos listos para escanear (1D + 4H obligatorio + 1H + 15m + Pendientes).</div>",
        unsafe_allow_html=True,
    )

if btn_ejecutar:
    with st.status("Analizando mercado cuantitativo...", expanded=True) as status:
        st.write("📡 Descargando datos 4H, 1H y 1D en paralelo...")
        datos_mercado = cargar_datos_lote(tuple(activos_unicos))

        st.write("📊 Calculando indicadores, pendientes, squeeze, divergencias y confluencia...")
        senales_detectadas, fallidos = [], []
        zona_macro = sentimiento["zona"]
        for cat in categorias_seleccionadas:
            clase_cat = CATEGORIAS[cat]["clase"]
            for ticker in dict.fromkeys(mapear_activo(a, usar_futuros) for a in CATEGORIAS[cat]["activos"]):
                h, h4, d = datos_mercado.get(ticker, (None, None, None))
                h, error_calidad = validar_datos_ohlcv(h)
                if error_calidad:
                    fallidos.append({"activo": ticker, "motivo": error_calidad})
                    continue
                s = analizar_activo(ticker, cat, clase_de(ticker, clase_cat), h, h4, d, zona_macro, cfg)
                if s:
                    senales_detectadas.append(s)
                else:
                    fallidos.append({"activo": ticker, "motivo": "Datos insuficientes para calcular indicadores"})
        status.update(label=f"¡Análisis completo! ({len(senales_detectadas)} activos procesados)",
                      state="complete", expanded=False)

    st.session_state["resultado_analisis"] = {
        "senales": senales_detectadas, "fallidos": fallidos, "cfg": cfg,
        "hora": datetime.now().strftime("%Y-%m-%d %H:%M"), "datos": datos_mercado,
        "ts": datetime.now(timezone.utc)
    }

resultado = st.session_state.get("resultado_analisis")

tab_ops, tab_radar, tab_corr, tab_detalle, tab_macro, tab_bt, tab_diario = st.tabs([
    "🎯 Oportunidades Clave", "📊 Radar Multi-Activo", "🔗 Matriz de Correlación",
    "🔍 Radiografía de Activo", "🏛️ Régimen Macro & Noticias", "🧪 Backtest Cuantitativo", "📓 Diario de Señales"
])

# ------------------------------------------
# TAB 1: OPORTUNIDADES
# ------------------------------------------
with tab_ops:
    if not resultado:
        st.info("💡 Pulsa **'Ejecutar Análisis Técnico Completo'** para identificar oportunidades.")
    else:
        aviso_obsolescencia(resultado)
        todas = resultado["senales"]
        c = resultado["cfg"]
        oportunidades = [s for s in todas if s["senal"] != "ESPERA"]
        wl = st.session_state.get("whitelist") if c.get("usar_whitelist") else None
        activas, en_cola, descartadas = seleccionar_operaciones(oportunidades, resultado["datos"], c, wl)

        riesgo_op = c["capital"] * (c["riesgo_pct"] / 100)
        col_m1, col_m2, col_m3 = st.columns(3)
        col_m1.metric("Señales brutas", len(oportunidades))
        col_m2.metric("Operaciones aprobadas", len(activas))
        col_m3.metric("Riesgo Total Asignado",
                      f"${riesgo_op * len(activas):.2f} ({riesgo_op * len(activas) / c['capital'] * 100:.1f}%)")

        if c.get("autolog") and activas:
            clave = f"logged_{resultado['hora']}"
            if not st.session_state.get(clave):
                nuevos = diario_guardar(activas, c["rr"])
                st.session_state[clave] = True
                if nuevos:
                    st.caption(f"📓 {nuevos} señal(es) registradas en el diario.")

        if not activas:
            st.warning("⚖️ Ninguna operación cumple confluencia + filtros de riesgo. La paciencia preserva el capital.")
        else:
            st.markdown("### 🏆 Operaciones Aprobadas (por Convicción)")
            st.caption("Las bandas describen confluencia de indicadores, no probabilidad de éxito; esa métrica requiere calibración fuera de muestra.")
            for op in activas:
                dim = dimensionar_posicion(op, c["capital"], c["riesgo_pct"])
                es_short = "SHORT" in op["senal"]
                es_rebote = "REBOTE" in op["setup"]
                es_squeeze = "SQUEEZE" in op["setup"]
                clase_css = "card-trade " + ("card-rebote" if es_rebote else "card-squeeze" if es_squeeze
                                             else "card-short" if es_short else "card-long")
                badge_css = "badge " + ("badge-rebote" if es_rebote else "badge-squeeze" if es_squeeze
                                        else "badge-short" if es_short else "badge-long")
                icono = "📉" if es_short else "📈"
                lotes_txt = f" · {dim['lotes']:.3f} lotes" if dim.get("lotes") else ""
                apal = (f"<div style='color:#ffa726; font-size:0.85rem; margin-top:4px;'>⚠️ Apalancamiento estimado: "
                        f"<strong>x{dim['apalancamiento']:.1f}</strong></div>") if dim["apalancamiento"] > 1.0 else ""
                tags_text = " • ".join(
                    part.strip() for part in op["razonamiento"].split(" | ") if part and part.strip()
                )
                nivel = op.get("nivel_confluencia", nivel_confluencia(op["conviccion"]))

                p_val = op.get('precio')
                p_float = float(p_val) if (p_val is not None and not pd.isna(p_val) and not np.isnan(p_val) and p_val > 0) else None

                sl_val = op.get('stop_loss')
                sl_float = float(sl_val) if (sl_val is not None and not pd.isna(sl_val) and not np.isnan(sl_val) and sl_val > 0) else None

                tp_val = op.get('take_profit')
                tp_float = float(tp_val) if (tp_val is not None and not pd.isna(tp_val) and not np.isnan(tp_val) and tp_val > 0) else None

                sl_txt = f"{USD}{sl_float:.4g}" if sl_float else f"{USD}0.0"
                if p_float and sl_float:
                    dist_sl_pct = abs(p_float - sl_float) / p_float * 100
                    if not np.isnan(dist_sl_pct):
                        sl_txt += f" (-{dist_sl_pct:.2f}%)"

                tp_txt = f"{USD}{tp_float:.4g}" if tp_float else f"{USD}0.0"
                if p_float and tp_float:
                    dist_tp_pct = abs(tp_float - p_float) / p_float * 100
                    if not np.isnan(dist_tp_pct):
                        tp_txt += f" (+{dist_tp_pct:.2f}%)"

                st.markdown(f"""
                <div style="padding: 1rem 1.1rem; border-radius: 10px; margin-bottom: 1rem; border: 1px solid #2d3345; background: #1a1f2e; border-left: 6px solid {'#00e676' if op['score_dir'] > 0 else '#ff5252'};">
                  <div style="display:flex; justify-content:space-between; align-items:center; gap:0.75rem; flex-wrap:wrap; margin-bottom: 0.55rem;">
                    <div>
                      <span style="display:inline-block; padding:0.2rem 0.5rem; border-radius:4px; font-size:0.75rem; font-weight:700; text-transform:uppercase; background: {'rgba(0,230,118,0.15)' if op['score_dir'] > 0 else 'rgba(255,82,82,0.14)'}; color: {'#00e676' if op['score_dir'] > 0 else '#ff5252'}; border:1px solid {'#00c853' if op['score_dir'] > 0 else '#ff1744'};">{html.escape(op['senal'])}</span>
                      <span style="display:inline-block; padding:0.2rem 0.5rem; border-radius:4px; font-size:0.75rem; font-weight:700; text-transform:uppercase; background:#252a38; color:#cfd8dc; border:1px solid #374151; margin-left:0.35rem;">{html.escape(op['setup'])}</span>
                      <span style="font-size:1.25rem; font-weight:800; color:#fff; margin-left:0.45rem;">{icono} {html.escape(op['activo'])}</span>
                      <span style="color:#90a4ae; font-size:0.85rem; margin-left:0.45rem;">({html.escape(op['categoria'])})</span>
                    </div>
                    <div style="font-size:1.1rem; font-weight:700; color:{'#00e676' if op['score_dir'] > 0 else '#ff5252'};">
                      Confluencia: {op['conviccion']:.1f} · {html.escape(nivel)}
                    </div>
                  </div>
                  <div style="margin: 0.5rem 0; font-size:0.95rem; color:#eceff1;">
                    <strong>Entrada:</strong> {USD}{op['precio']} &nbsp;|&nbsp;
                    <strong>Stop Loss:</strong> <span style="color:#ff5252;">{sl_txt}</span> &nbsp;|&nbsp;
                    <strong>Take Profit:</strong> <span style="color:#00e676;">{tp_txt}</span>
                  </div>
                  <div style="margin: 0.4rem 0; font-size:0.88rem; color:#b0bec5; background:#202634; padding:8px 12px; border-radius:6px;">
                    <strong>Riesgo:</strong> {USD}{dim['riesgo_usd']:.2f} &nbsp;|&nbsp;
                    <strong>Ganancia potencial:</strong> {USD}{dim['ganancia_potencial']:.2f} &nbsp;|&nbsp;
                    <strong>R:B</strong> 1:{dim['ratio_rr']:.2f} &nbsp;|&nbsp;
                    <strong>Tamaño:</strong> {dim['unidades']:.4g} uds{lotes_txt} ({USD}{dim['nocional']:.2f} nocional)
                    {apal}
                  </div>
                  <div style="margin-top:0.65rem; color:#dfe7ef; font-size:0.82rem;">{html.escape(tags_text)}</div>
                </div>
                """, unsafe_allow_html=True)

        if en_cola:
            with st.expander(f"📦 En cola ({len(en_cola)}): correlación o límite de riesgo"):
                for op, motivo in en_cola:
                    st.markdown(
                        f"**{html.escape(str(op['activo']))}** — {html.escape(str(op['senal']))} "
                        f"(convicción {op['conviccion']:.1f}) | SL: {USD}{op['stop_loss']} | TP: {USD}{op['take_profit']}  \n"
                        f"<small>↳ {html.escape(str(motivo))}</small>",
                        unsafe_allow_html=True,
                    )
        if descartadas:
            with st.expander(f"🚫 Descartadas por filtros ({len(descartadas)})"):
                for op, motivo in descartadas:
                    st.markdown(
                        f"**{html.escape(str(op['activo']))}** — {html.escape(str(op['senal']))} · {html.escape(str(op['setup']))}  \n"
                        f"<small>↳ {html.escape(str(motivo))}</small>",
                        unsafe_allow_html=True,
                    )

        vigilancia = [s for s in todas if s["senal"] == "ESPERA" and s["alertas"]]
        if vigilancia:
            st.markdown("---")
            st.markdown("### 👀 Radar de Vigilancia (ESPERA con alertas)")
            cols_v = st.columns(min(len(vigilancia), 3))
            for i, v in enumerate(vigilancia[:6]):
                with cols_v[i % len(cols_v)]:
                    st.markdown(
                        f"""
                        <div style="background:#1e222d; padding:10px; border-radius:6px; border:1px solid #2d3345; margin-bottom:8px;">
                            <strong>{html.escape(str(v['activo']))}</strong> (Score: {v['score']:+0.1f}) {html.escape(str(v['mercado']))}<br>
                            <small style="color:#ffcc80;"><strong>Motivo:</strong> {html.escape(str(v['motivo_espera']))}</small><br>
                            <small style="color:#ffa726;">{html.escape(' · '.join(map(str, v['alertas'])) if v.get('alertas') else '')}</small><br>
                            <small style="color:#90a4ae;">1D: {html.escape(str(v['tendencia_1d']))} | 1H: {html.escape(str(v['tendencia_1h']))}</small>
                        </div>""",
                        unsafe_allow_html=True,
                    )

# ------------------------------------------
# TAB 2: RADAR — interfaz visual mejorada
# ------------------------------------------
with tab_radar:
    if not resultado:
        st.info("💡 Ejecuta el análisis para ver el radar multi-activo.")
    else:
        aviso_obsolescencia(resultado)
        df_radar = pd.DataFrame(resultado.get("senales", []))
        if df_radar.empty:
            st.warning("El análisis no devolvió señales para mostrar.")
        else:
            # Normalizar columnas esperadas sin modificar la lógica de señales.
            for col in ["categoria", "activo", "mercado", "senal", "setup", "score", "conviccion",
                        "tendencia_1d", "tendencia_1h", "filtro_4h", "confirmacion_15m",
                        "confirmacion_15m_score", "precio", "adx", "rsi", "mfi", "atr_pct",
                        "reabre", "antiguedad_h"]:
                if col not in df_radar.columns:
                    df_radar[col] = np.nan if col in ("score", "conviccion", "precio", "adx", "rsi", "mfi", "atr_pct", "antiguedad_h", "confirmacion_15m_score") else "—"
            if "alertas" not in df_radar.columns:
                df_radar["alertas"] = [[] for _ in range(len(df_radar))]

            def _radar_heat_class(value):
                number = pd.to_numeric(pd.Series([value]), errors="coerce").iloc[0]
                if pd.isna(number) or abs(float(number)) < 5:
                    return "flat"
                return "pos" if float(number) > 0 else "neg"

            def _radar_direction(value):
                text = str(value).upper()
                if "COMPRA" in text or "LONG" in text:
                    return "LONG", "long"
                if "SHORT" in text or "VENTA" in text:
                    return "SHORT", "short"
                return "ESPERA", "wait"

            def _radar_alignment(row):
                values = [
                    row.get("tendencia_1d", ""), row.get("filtro_4h", ""),
                    row.get("tendencia_1h", ""), row.get("confirmacion_15m", "")
                ]
                arrows = []
                for value in values:
                    text = str(value).upper()
                    arrows.append("▼" if any(token in text for token in ("BAJISTA", "SHORT", "VENTA")) else
                                  "▲" if any(token in text for token in ("ALCISTA", "LONG", "COMPRA")) else "•")
                return " ".join(arrows)

            st.markdown("<div class='radar-section-label'>Vista general del mercado</div>", unsafe_allow_html=True)
            st.caption(f"Actualizado: {resultado.get('hora', '—')} · Los filtros solo cambian la lectura visual del radar.")
            n_long = int(df_radar["senal"].astype(str).str.contains("COMPRA|LONG", case=False, regex=True).sum())
            n_short = int(df_radar["senal"].astype(str).str.contains("SHORT|VENTA", case=False, regex=True).sum())
            n_wait = int(df_radar["senal"].astype(str).str.contains("ESPERA", case=False, regex=True).sum())
            score_medio = pd.to_numeric(df_radar["score"], errors="coerce").mean()
            score_medio_text = "—" if pd.isna(score_medio) else f"{score_medio:+.1f}"
            score_medio_class = "green" if score_medio > 0 else "red" if score_medio < 0 else "orange"
            st.markdown(
                "<div class='radar-shell'><div class='radar-stat-grid'>"
                f"<div class='radar-stat'><div class='radar-stat-label'>Activos</div><div class='radar-stat-value'>{len(df_radar)}</div></div>"
                f"<div class='radar-stat'><div class='radar-stat-label'>Long</div><div class='radar-stat-value green'>{n_long}</div></div>"
                f"<div class='radar-stat'><div class='radar-stat-label'>Short</div><div class='radar-stat-value red'>{n_short}</div></div>"
                f"<div class='radar-stat'><div class='radar-stat-label'>En espera</div><div class='radar-stat-value orange'>{n_wait}</div></div>"
                f"<div class='radar-stat'><div class='radar-stat-label'>Sesgo medio</div><div class='radar-stat-value {score_medio_class}'>{score_medio_text}</div></div>"
                "</div></div>", unsafe_allow_html=True,
            )

            st.markdown("<div class='radar-section-label'>Filtros del radar</div>", unsafe_allow_html=True)
            with st.form("radar_filters_v314", border=False):
                f1, f2, f3 = st.columns([1.5, 1.1, 1.1])
                with f1:
                    categorias_radar = st.multiselect(
                        "Universo", list(CATEGORIAS.keys()),
                        default=list(CATEGORIAS.keys()), key="radar_cat_v314"
                    )
                with f2:
                    dir_radar = st.segmented_control(
                        "Dirección", ["Todas", "LONG", "SHORT", "ESPERA"],
                        default="Todas", required=True, key="radar_dir_segmented_v314", width="stretch"
                    )
                with f3:
                    orden_radar = st.selectbox(
                        "Ordenar por", ["Convicción", "Score", "Activo", "ADX"],
                        key="radar_sort_v314"
                    )
                f4, f5, f6 = st.columns([1.2, 1.2, 1.2])
                with f4:
                    min_conv_radar = st.slider(
                        "Convicción mínima", 0, 100, 0, 5, key="radar_min_conv_v314"
                    )
                with f5:
                    solo_sesion_radar = st.toggle(
                        "Solo en sesión", value=False, key="radar_session_toggle_v314"
                    )
                with f6:
                    solo_alertas_radar = st.toggle(
                        "Solo con alertas", value=False, key="radar_alerts_v314"
                    )
                st.form_submit_button("Aplicar filtros", type="primary", width="stretch")

            df_f = df_radar[df_radar["categoria"].isin(categorias_radar)].copy()
            if dir_radar != "Todas":
                if dir_radar == "LONG":
                    df_f = df_f[df_f["senal"].astype(str).str.contains("COMPRA|LONG", case=False, regex=True)]
                elif dir_radar == "SHORT":
                    df_f = df_f[df_f["senal"].astype(str).str.contains("SHORT|VENTA", case=False, regex=True)]
                else:
                    df_f = df_f[df_f["senal"].astype(str).str.contains("ESPERA", case=False, regex=True)]
            if solo_sesion_radar:
                df_f = df_f[df_f["mercado"].astype(str).str.contains("En sesión", case=False, na=False)]
            if min_conv_radar > 0:
                conviccion_num = pd.to_numeric(df_f["conviccion"], errors="coerce")
                df_f = df_f[conviccion_num.ge(min_conv_radar).fillna(False)]
            if solo_alertas_radar and "alertas" in df_f.columns:
                df_f = df_f[df_f["alertas"].map(
                    lambda value: bool(value) if isinstance(value, (list, tuple, set))
                    else str(value).strip() not in ("", "—", "nan", "None")
                )]

            if orden_radar == "Convicción":
                df_f = df_f.sort_values("conviccion", ascending=False, na_position="last")
            elif orden_radar == "Score":
                df_f = df_f.sort_values("score", ascending=False, na_position="last")
            elif orden_radar == "ADX":
                df_f = df_f.sort_values("adx", ascending=False, na_position="last")
            else:
                df_f = df_f.sort_values("activo", ascending=True, na_position="last")

            # Resumen de alineación y estado; se presenta como lectura visual, no como nueva señal.
            def _radar_estado(row):
                sen = str(row.get("senal", ""))
                c15 = str(row.get("confirmacion_15m", ""))
                f4h = str(row.get("filtro_4h", ""))
                if "ESPERA" in sen.upper():
                    return "⏸️ ESPERAR"
                if "BLOQ" in c15.upper() or "CONFLICT" in c15.upper() or "BLOQ" in f4h.upper():
                    return "⛔ REVISAR FILTRO"
                return "👀 VIGILAR / VALIDAR"

            df_f["Estado visual"] = df_f.apply(_radar_estado, axis=1)
            df_f["Dirección"] = df_f["senal"].map(lambda x: "🟢 LONG" if "COMPRA" in str(x).upper() or "LONG" in str(x).upper() else "🔴 SHORT" if "SHORT" in str(x).upper() or "VENTA" in str(x).upper() else "🟡 ESPERA")
            df_f["Score contexto"] = df_f["score"]
            df_f["Score 15m"] = df_f["confirmacion_15m_score"]

            st.caption(f"Mostrando {len(df_f)} de {len(df_radar)} activos · lectura orientativa, no una señal nueva.")

            heatmap_rows = []
            for categoria in categorias_radar:
                grupo = df_f[df_f["categoria"] == categoria].sort_values("score", ascending=False, na_position="last")
                if grupo.empty:
                    continue
                tiles = []
                for _, row in grupo.iterrows():
                    score = pd.to_numeric(pd.Series([row.get("score")]), errors="coerce").iloc[0]
                    score_text = "—" if pd.isna(score) else f"{float(score):+.0f}"
                    ticker = html.escape(str(row.get("activo", "—")))
                    tiles.append(
                        f"<div class='radar-tile {_radar_heat_class(score)}' title='Score {score_text}'>"
                        f"<strong>{ticker}</strong><span>{score_text}</span></div>"
                    )
                categoria_corta = html.escape(str(categoria).split(" ", 1)[-1])
                heatmap_rows.append(
                    f"<div class='radar-heatmap-row'><div class='radar-heatmap-label'>{categoria_corta}</div>"
                    f"<div class='radar-tiles'>{''.join(tiles)}</div></div>"
                )
            st.markdown(
                "<div class='radar-shell'><div class='radar-section-label'>Mapa de calor por universo (score de -100 a +100)</div>"
                f"<div class='radar-heatmap'>{''.join(heatmap_rows)}</div>"
                "<div class='radar-scale'><span>-100</span><span>score contextual</span><span>+100</span></div></div>",
                unsafe_allow_html=True,
            )

            activas = df_f[~df_f["senal"].astype(str).str.contains("ESPERA", case=False, na=False)].copy()
            if activas.empty:
                activas = df_f.copy()
            activas = activas.sort_values("conviccion", ascending=False, na_position="last").head(4)
            strength_cards = []
            for _, row in activas.iterrows():
                direction, badge_class = _radar_direction(row.get("senal", ""))
                conviction = pd.to_numeric(pd.Series([row.get("conviccion")]), errors="coerce").iloc[0]
                conviction_text = "—" if pd.isna(conviction) else f"{float(conviction):.0f}"
                alignment = _radar_alignment(row)
                alignment_class = "down" if alignment.count("▼") > alignment.count("▲") else ""
                strength_cards.append(
                    f"<div class='radar-strength-card'><div class='radar-strength-head'>"
                    f"<strong>{html.escape(str(row.get('activo', '—')))}</strong>"
                    f"<span class='radar-badge {badge_class}'>{direction.title()}</span></div>"
                    f"<div class='radar-strength-score'>{conviction_text}</div>"
                    f"<div class='radar-strength-meta'>convicción</div>"
                    f"<div class='radar-alignment {alignment_class}'>{alignment}</div></div>"
                )
            st.markdown(
                "<div class='radar-shell'><div class='radar-section-label'>Señales activas más fuertes</div>"
                f"<div class='radar-strength-grid'>{''.join(strength_cards)}</div></div>",
                unsafe_allow_html=True,
            )

            vista_radar = st.segmented_control(
                "Vista de la tabla", ["Operativa", "Diagnóstico"],
                default="Operativa", key="radar_view_v314", width="stretch"
            )
            if vista_radar == "Diagnóstico":
                cols_radar = ["activo", "categoria", "Dirección", "Estado visual", "conviccion", "Score contexto",
                              "tendencia_1d", "filtro_4h", "tendencia_1h", "confirmacion_15m", "Score 15m",
                              "precio", "adx", "rsi", "mfi", "atr_pct", "mercado", "reabre", "antiguedad_h"]
            else:
                cols_radar = ["activo", "Dirección", "Estado visual", "conviccion", "Score contexto",
                              "tendencia_1d", "filtro_4h", "tendencia_1h", "confirmacion_15m", "precio"]
            cols_radar = [c for c in cols_radar if c in df_f.columns]
            st.dataframe(df_f[cols_radar], width="stretch", height=520, row_height=36, hide_index=True,
                         alt="Radar multi-activo filtrado",
                         column_config={
                             "activo": st.column_config.TextColumn("Activo", help="Símbolo del instrumento", pinned=True),
                             "conviccion": st.column_config.ProgressColumn("Convicción", format="%.1f", min_value=0, max_value=100, color="auto"),
                             "Score contexto": st.column_config.NumberColumn("Score", format="%.1f"),
                             "Score 15m": st.column_config.NumberColumn("Confirmación 15m", format="%.0f"),
                             "precio": st.column_config.NumberColumn("Precio", format="%.4f"),
                             "adx": st.column_config.NumberColumn("ADX", format="%.1f"),
                             "rsi": st.column_config.NumberColumn("RSI", format="%.1f"),
                             "mfi": st.column_config.NumberColumn("MFI", format="%.1f"),
                             "atr_pct": st.column_config.NumberColumn("ATR %", format="%.2f%%"),
                             "antiguedad_h": st.column_config.NumberColumn("Edad datos (h)", format="%.1f"),
                         })

            st.caption("🟢 LONG | 🔴 SHORT | 🟡 ESPERA. Score y convicción representan confluencia técnica, no probabilidad de éxito. La columna Estado visual es orientativa y no altera la señal original.")

            with st.expander("📌 Detalle de un activo"):
                lista_activos = sorted(df_f["activo"].dropna().astype(str).unique().tolist())
                if lista_activos:
                    activo_sel = st.selectbox("Selecciona activo", lista_activos, key="radar_detail_v314")
                    detalle = df_f[df_f["activo"].astype(str) == activo_sel].iloc[0]
                    d1, d2, d3, d4 = st.columns(4)
                    d1.metric("Señal", str(detalle.get("senal", "—")), border=True)
                    d2.metric("Score", "—" if pd.isna(detalle.get("score")) else f"{float(detalle.get('score')):.1f}", border=True)
                    d3.metric("ADX", "—" if pd.isna(detalle.get("adx")) else f"{float(detalle.get('adx')):.1f}", border=True)
                    d4.metric("Confirmación 15m", str(detalle.get("confirmacion_15m", "—")), border=True)
                    st.markdown("**Lectura rápida**")
                    st.caption(str(detalle.get("motivo_espera", "Sin motivo de espera registrado.")))
                    if detalle.get("alertas"):
                        st.warning(" · ".join(map(str, detalle.get("alertas", []))), title="Alertas del activo")

            st.download_button("⬇️ Descargar radar filtrado (CSV)", df_f.to_csv(index=False).encode("utf-8-sig"),
                               f"radar_multi_activo_{datetime.now():%Y%m%d_%H%M}.csv", "text/csv", key="radar_csv_v314")
            if resultado.get("fallidos"):
                with st.expander(f"⚠️ Activos omitidos ({len(resultado['fallidos'])})"):
                    st.dataframe(pd.DataFrame(resultado["fallidos"]), hide_index=True, width="stretch")

# ------------------------------------------

# TAB 3: CORRELACIÓN
# ------------------------------------------
with tab_corr:
    if not resultado:
        st.info("💡 Ejecuta el análisis para calcular la matriz.")
    else:
        mostrar_matriz_correlacion(resultado)

# ------------------------------------------
# TAB 4: RADIOGRAFÍA
# ------------------------------------------
with tab_detalle:
    if not resultado:
        st.info("💡 Ejecuta el análisis primero.")
    else:
        disponibles = [s["activo"] for s in resultado["senales"]]
        sel = st.selectbox("Activo:", disponibles)
        item = next((s for s in resultado["senales"] if s["activo"] == sel), None)
        if item:
            d1, d2, d3, d4 = st.columns(4)
            d1.metric("Precio", f"${item['precio']}")
            d2.metric("Score / Convicción", f"{item['score']:+0.1f} / {item['conviccion']:.1f}")
            d3.metric("RSI (14)", f"{item['rsi']}", f"{item['pend_rsi']:+.2f} pts/vela", delta_color="off")
            d4.metric("ADX", f"{item['adx']}", f"{item['pend_adx']:+.2f} pts/vela", delta_color="off")
            p1, p2, p3 = st.columns(3)
            p1.metric("Pendiente EMA20", f"{item['pend_ema20']:+.3f} ATR/vela")
            p2.metric("Pendiente MACD (hist.)", f"{item['pend_macd']:+.3f} ATR/vela")
            pend_obv = item.get("pend_obv")
            p3.metric("Pendiente OBV", f"{pend_obv:+.3f} volúmenes medios/vela"
                      if pend_obv is not None else "N/D")
            i1, i2, i3, i4, i5 = st.columns(5)
            macd = item.get("macd")
            macd_hist = item.get("macd_hist")
            i1.metric(
                "MACD",
                f"{macd:+.4f}" if macd is not None else "N/D",
                f"Hist. {macd_hist:+.4f}" if macd_hist is not None else None,
                delta_color="off",
            )
            mfi = item.get("mfi")
            i2.metric("MFI (14)", f"{mfi:.1f}" if mfi is not None else "N/D")
            obv = item.get("obv")
            i3.metric("OBV", f"{obv:,.0f}" if obv is not None else "N/D")
            plus_di = item.get("plus_di")
            i4.metric("DI+", f"{plus_di:.1f}" if plus_di is not None else "N/D")
            minus_di = item.get("minus_di")
            i5.metric("DI-", f"{minus_di:.1f}" if minus_di is not None else "N/D")
            st.markdown(f"**Veredicto:** `{item['senal']}` | **Setup:** `{item['setup'] or 'Ninguno'}` | "
                        f"**Categoría:** `{item['categoria']}` | **Mercado:** {item['mercado']}")
            st.markdown(f"**Estructura:** 1D `{item['tendencia_1d']}` (peso {item.get('trend_1d_w', 0.0):+.2f}) | "
                        f"4H `{item.get('filtro_4h', '—')}` | 1H `{item['tendencia_1h']}` | "
                        f"**Régimen:** `{item.get('regimen_activo', 'No calculado')}`")
            st.caption(f"Confluencia: **{item.get('nivel_confluencia', nivel_confluencia(item['conviccion']))}**. "
                       "No representa probabilidad de éxito; requiere calibración con datos fuera de muestra.")
            st.caption(f"Filtro 4H: {item.get('filtro_4h_detalle', 'No evaluado')} · Confirmación 15m: {item.get('confirmacion_15m', 'No evaluada')} "
                       f"({item.get('confirmacion_15m_score', '—')}/100) · "
                       f"Lectura de ruptura: {item.get('ruptura', '—')}")
            st.caption(f"Estructura de precio: {item.get('estructura', 'No evaluada')}")
            bloques_item = item.get("bloques") or {}
            if bloques_item:
                st.markdown("#### 🧱 Aporte por bloque (puntos brutos, máximo 109)")
                st.dataframe(pd.DataFrame([bloques_item]), hide_index=True, width="stretch")
            if item.get("divergencias"):
                st.markdown("#### 🧠 Divergencias detectadas")
                st.dataframe(pd.DataFrame(item["divergencias"]), hide_index=True)
            if item["df_reciente"] is not None and not item["df_reciente"].empty:
                st.markdown("#### 📈 Precio, EMAs y Niveles (últimas 50 velas 1H)")
                df_chart = item["df_reciente"][["Close", "EMA20", "EMA50"]].copy()
                if item.get("stop_loss") and item["stop_loss"] > 0:
                    df_chart["Stop Loss"] = item["stop_loss"]
                if item.get("take_profit") and item["take_profit"] > 0:
                    df_chart["Take Profit"] = item["take_profit"]
                st.line_chart(df_chart, height=280)
                if "Volume" in item["df_reciente"].columns and (item["df_reciente"]["Volume"] > 0).any():
                    st.caption("📊 Volumen (1H)")
                    st.bar_chart(item["df_reciente"]["Volume"], height=120)
            st.markdown("#### 🔍 Factores de la señal (incluye pendientes)")
            for r in item["razonamiento"].split(" | "):
                st.write(f"- {r}")

# ------------------------------------------
# TAB 5: MACRO
# ------------------------------------------
with tab_macro:
    st.markdown("### 🏛️ Síntesis Macro y Económica")
    m1, m2 = st.columns(2)
    with m1:
        st.markdown(f"""
        <div style="background:#1e222d; padding:16px; border-radius:8px; border:1px solid #2a2e39;">
            <h4 style="color:#64b5f6; margin-top:0;">Veredicto Macro</h4>
            <p><strong>Zona (determinista):</strong> <span style="font-size:1.2rem; color:{color_regimen};">{html.escape(str(sentimiento['zona']))}</span>
               <small>(puntos: {sentimiento.get('puntos', 0):+d})</small></p>
            <p><strong>Confianza:</strong> {sentimiento['nivel_confianza'] * 100:.0f}%</p>
            <p><strong>Justificación:</strong> {html.escape(str(sentimiento['justificacion']))}</p>
            <p><strong>Activos favorecidos:</strong> {html.escape(', '.join(map(str, sentimiento.get('activos_favoritos', []))) or 'Neutral')}</p>
            <small style="color:#90a4ae;">Motor: {html.escape(str(sentimiento.get('origen', 'reglas')))}</small>
        </div>""", unsafe_allow_html=True)
    with m2:
        st.markdown("#### 📊 Calendario Económico")
        st.code(macro_data["calendario"], language=None)

    st.markdown("---")
    st.markdown(f"#### 📅 Próximos eventos de alto impacto (fuente: {fuente_eventos})")
    _ahora = datetime.now(timezone.utc)
    prox = [e for e in cfg["eventos"] if e["ts"] >= _ahora - timedelta(hours=2)][:8]
    if prox:
        for e in prox:
            st.write(f"- {e['ts'].astimezone(ZoneInfo(TZ_USUARIO)):%a %d %H:%M} · **{e['divisa']}** · {e['evento']}")
    else:
        st.caption("Sin eventos de alto impacto en los próximos días.")
    st.caption("Horas en zona de Santiago. Los datos macro observados provienen de FRED sin key; los próximos eventos usan FMP si FMP_API_KEY está configurada y, si no, el NFP recurrente.")

    st.markdown("---")
    st.markdown("#### 📰 Titulares analizados por FinBERT")
    if macro_data["noticias"]:
        for i, n in enumerate(macro_data["noticias"][:10], 1):
            st.write(f"{i}. **[{n['fuente']}]** {n['titulo']}")
    else:
        st.info("No se pudieron cargar titulares.")

# ------------------------------------------
# TAB 6: BACKTEST
# ------------------------------------------
with tab_bt:
    st.markdown("### 🧪 Backtest con confirmación 15m (ventana intradía de 60 días)")
    st.caption("Incluye gaps (el SL se llena a la apertura si hay salto), costes por tipo de activo en R, "
               "SL antes que TP en la misma vela y salida por tiempo. Comparte las reglas 1H de confluencia, "
               "OBV, filtro 1D graduado y veto de falsas rupturas. **Limitaciones:** el sesgo macro se asume 0, no se evalúan divergencias "
               "y confirmación 15m histórica obligatoria (score ≥65). Por límite de datos intradía, la muestra se restringe a ~60 días; no comparar directamente con el backtest anual anterior.")
    st.caption(f"Modelo evaluado: **{VERSION_MODELO}**. Si cambias reglas, actualiza VERSION_MODELO y repite el backtest de universo.")

    activos_bt = [s["activo"] for s in resultado["senales"]] if resultado else activos_unicos
    ticker_bt = st.selectbox("Activo a simular:", activos_bt, index=0)

    if st.button("Ejecutar backtest de este activo", type="secondary"):
        with st.spinner(f"Simulando {ticker_bt}..."):
            bt = simular_backtest(ticker_bt, umbral, sl_mult, rr, permitir_shorts, max_horas)
        st.session_state["bt_single"] = (ticker_bt, bt)

    bt_single = st.session_state.get("bt_single")
    if bt_single:
        t_, bt_ = bt_single
        st.markdown(f"#### Resultado: {t_}")
        if bt_ is None or bt_.empty:
            st.warning("No hay suficientes datos u operaciones con estos parámetros.")
        else:
            mostrar_metricas(estadisticas_R(bt_["R"]))
            wf = estadisticas_walk_forward(bt_)
            if wf is not None:
                st.markdown("##### Walk-forward temporal (60/20/20)")
                st.dataframe(wf, width="stretch", hide_index=True)
            cal = tabla_calibracion_score(bt_)
            if not cal.empty:
                st.markdown("##### Acierto observado por banda de score")
                st.dataframe(cal, width="stretch", hide_index=True)
                st.caption("Frecuencia histórica descriptiva, no probabilidad calibrada ni garantía de resultado.")
            st.markdown("##### 📈 Curva de capital (R acumulado)")
            st.line_chart(bt_["R"].cumsum().reset_index(drop=True), height=220)
            mostrar_desgloses(bt_)
            with st.expander("📜 Registro de operaciones"):
                st.dataframe(bt_, width="stretch", hide_index=True)

    st.markdown("---")
    st.markdown("### 🌐 Backtest de universo (calibración y lista blanca)")
    st.caption("Corre todos los activos seleccionados con la misma configuración. Es la forma correcta de "
               "saber qué convicción, qué setup y qué activos tienen ventaja real.")
    min_trades = st.slider("Mínimo de trades para validar un activo", 10, 60, 20, 5)

    if st.button("🚀 Ejecutar backtest de todo el universo"):
        with st.status("Simulando universo completo...", expanded=False) as stt:
            def _tarea(t):
                try:
                    return _backtest_core(t, umbral, sl_mult, rr, permitir_shorts, max_horas)
                except Exception as e:
                    print(f"BT {t}: {e}")
                    return None
            with ThreadPoolExecutor(max_workers=6) as ex:
                res_all = list(ex.map(_tarea, activos_unicos))
            frames = [r for r in res_all if r is not None and not r.empty]
            stt.update(label=f"Listo: {len(frames)} activos con operaciones", state="complete")
        if frames:
            st.session_state["bt_uni"] = {
                "trades": pd.concat(frames, ignore_index=True),
                "hora": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "params": f"{VERSION_MODELO} · umbral {umbral} · SL {sl_mult}×ATR · R:B 1:{rr} · máx {max_horas}h"
            }
        else:
            st.warning("No se obtuvieron operaciones para ningún activo.")

    uni = st.session_state.get("bt_uni")
    if uni:
        trades = uni["trades"]
        st.markdown(f"#### Resultado del universo ({uni['hora']} · {uni['params']})")
        mostrar_metricas(estadisticas_R(trades["R"]))
        wf_uni = estadisticas_walk_forward(trades)
        if wf_uni is not None:
            st.markdown("##### Walk-forward del universo (60/20/20)")
            st.dataframe(wf_uni, width="stretch", hide_index=True)
        cal_uni = tabla_calibracion_score(trades)
        if not cal_uni.empty:
            st.markdown("##### Acierto observado por banda de score")
            st.dataframe(cal_uni, width="stretch", hide_index=True)
            st.caption("No usar estas tasas como probabilidad individual hasta validar estabilidad en el test final.")
        mostrar_desgloses(trades)

        st.markdown("##### 🏷️ Por activo")
        filas = []
        for t_, g in trades.groupby("activo"):
            s = estadisticas_R(g["R"])
            filas.append({
                "Activo": t_, "Trades": s["n"], "Acierto %": round(s["win"], 1),
                "Expectativa (R)": round(s["exp"], 3),
                "IC95 inf": round(s["ic_inf"], 3) if not np.isnan(s["ic_inf"]) else None,
                "Profit Factor": round(s["pf"], 2), "Total R": round(s["total"], 1),
                "Máx DD (R)": round(s["dd"], 1),
                "Validado": bool(s["n"] >= min_trades and s["exp"] > 0)
            })
        df_act = pd.DataFrame(filas).sort_values("Expectativa (R)", ascending=False)
        st.dataframe(df_act, width="stretch", hide_index=True)

        validados = set(df_act.loc[df_act["Validado"], "Activo"])
        cA, cB = st.columns([1, 2])
        with cA:
            if st.button(f"✅ Guardar lista blanca ({len(validados)} activos)"):
                st.session_state["whitelist"] = validados
                st.rerun()
        with cB:
            wl_actual = st.session_state.get("whitelist")
            if wl_actual:
                st.caption(f"Lista blanca activa: {', '.join(sorted(wl_actual))}. "
                           "Actívala en la barra lateral para filtrar las señales en vivo.")
        st.caption("⚠️ Seleccionar los mejores activos del mismo backtest introduce sesgo de selección. "
                   "Trata la lista blanca como un filtro de exclusión y confirma con el diario en vivo.")

# ------------------------------------------
# TAB 7: DIARIO
# ------------------------------------------
with tab_diario:
    st.markdown("### 📓 Diario de Señales en Vivo")
    st.caption("Cada señal aprobada se guarda con su entrada, SL, TP y el contexto de los filtros (1D, 4H, 15m, estructura, "
               "bloques y versión del modelo); después se resuelve con los datos posteriores. "
               "Tras 1-2 meses es la comprobación definitiva de si el sistema funciona fuera del backtest.")

    cd1, cd2 = st.columns([1, 1])
    with cd1:
        if st.button("🔄 Resolver señales abiertas"):
            with st.spinner("Resolviendo con datos posteriores..."):
                n_res = diario_resolver(max_horas)
            st.success(f"{n_res} señal(es) resueltas.")
    with cd2:
        if resultado and st.button("📝 Registrar señales aprobadas ahora"):
            ops_ = [s for s in resultado["senales"] if s["senal"] != "ESPERA"]
            act_, _, _ = seleccionar_operaciones(
                ops_, resultado["datos"], resultado["cfg"],
                st.session_state.get("whitelist") if resultado["cfg"].get("usar_whitelist") else None)
            st.success(f"{diario_guardar(act_, resultado['cfg']['rr'])} señal(es) nuevas registradas.")

    df_d = diario_leer()
    if df_d.empty:
        st.info("El diario está vacío. Ejecuta un análisis con el registro automático activado.")
    else:
        cerradas = df_d[df_d["estado"] != "ABIERTA"].dropna(subset=["r_resultado"])
        st.metric("Señales registradas", len(df_d), f"{len(df_d) - len(cerradas)} abiertas", delta_color="off")
        if len(cerradas):
            s = estadisticas_R(cerradas["r_resultado"])
            mostrar_metricas(s)
            tmp = cerradas.copy()
            tmp["R"] = tmp["r_resultado"]
            tmp["conviccion"] = tmp["conviccion"].astype(float)
            st.markdown("##### 📈 Curva en vivo (R acumulado)")
            st.line_chart(tmp.sort_values("hora_iso")["R"].cumsum().reset_index(drop=True), height=200)
            st.markdown("##### 🧩 Por setup (en vivo)")
            st.dataframe(tabla_por(tmp, "setup"), width="stretch", hide_index=True)
            st.markdown("##### 🏷️ Por activo (en vivo)")
            st.dataframe(tabla_por(tmp, "activo"), width="stretch", hide_index=True)
            st.markdown("##### ↕️ Por dirección (en vivo)")
            st.dataframe(tabla_por(tmp, "senal"), width="stretch", hide_index=True)
            if "regimen" in tmp and tmp["regimen"].notna().any():
                st.markdown("##### 🏛️ Por régimen (en vivo)")
                st.dataframe(tabla_por(tmp, "regimen"), width="stretch", hide_index=True)

            # Desgloses con el contexto guardado desde v3.11 (las filas 'legacy' no tienen estos campos).
            tmp["tramo_1d"] = pd.to_numeric(tmp["trend_1d_w"], errors="coerce").abs().map(
                {1.0: "pendiente a favor", 0.5: "EMA50 plana", 0.25: "EMA50 en contra"})
            for col, titulo in [("version_modelo", "🏷️ Por versión del modelo"),
                                ("trend_1d", "📅 Por tendencia 1D"),
                                ("tramo_1d", "📐 Por calidad de la tendencia 1D"),
                                ("filtro_4h", "🕓 Por filtro 4H"),
                                ("estructura", "🏗️ Por estructura de precio")]:
                if col in tmp and tmp[col].notna().any():
                    st.markdown(f"##### {titulo} (en vivo)")
                    st.dataframe(tabla_por(tmp, col), width="stretch", hide_index=True)
            tb = tabla_por_bloque(tmp)
            if not tb.empty:
                st.markdown("##### 🧱 Rendimiento según el aporte de cada bloque (en vivo)")
                st.dataframe(tb, width="stretch", hide_index=True)
                st.caption("'A favor' = el bloque puntuó en la dirección de la operación. Solo hay señales que ya "
                           "superaron el umbral (sesgo de selección) y con pocas operaciones es ruido: úsalo con 30+ cierres.")
        st.markdown("##### 📜 Registro")
        st.dataframe(df_d, width="stretch", hide_index=True)
        st.download_button("⬇️ Exportar diario (CSV)", df_d.to_csv(index=False).encode("utf-8"),
                           f"diario_{datetime.now():%Y%m%d}.csv", "text/csv")

st.markdown("---")
st.caption("Herramienta cuantitativa de apoyo al análisis. No constituye asesoramiento financiero. "
           "Los resultados históricos no garantizan rendimientos futuros.")
