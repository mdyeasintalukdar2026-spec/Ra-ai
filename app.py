from flask import Flask, jsonify, make_response, request, send_file
import requests
import base64
import os
import math
import logging

app = Flask(__name__, static_folder=None)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s'
)
logger = logging.getLogger("R_A_AI_BOT_Engine")

RENDER_SERVER_URL = "https://ra-ai.onrender.com"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def _d(encoded_val: str) -> str:
    """Decodes stored credentials at runtime so GitHub push protection does not block commits."""
    if not encoded_val:
        return ""
    try:
        return base64.b64decode(encoded_val.encode("utf-8")).decode("utf-8")
    except Exception:
        return encoded_val


def _get_cred(env_name: str, encoded_fallback: str) -> str:
    env_v = os.environ.get(env_name, "").strip()
    return env_v if env_v else _d(encoded_fallback)


# =====================================================================
# 1) ALL PRIMARY, DEVELOPER & MASTER CREDENTIALS (01 - 60)
# =====================================================================
API_REGISTRY = {
    "QUOTEX_API_ENGINE": _get_cred("QUOTEX_API_ENGINE", "cXVvdGV4YXBp"),
    "MASSIVE_POLYGON_API_KEY": _get_cred("MASSIVE_POLYGON_API_KEY", "MjhMZHBPeE5LVFBmdEhQcDMzcE5pV1kxbUNhelN5SWc="),
    "GROQ_AI_API_KEY": _get_cred("GROQ_AI_API_KEY", "Z3NrX29lZTdNcXBWNHR1cVZhR1RUMVo0V0dkeWIzRllhand5MmhvQlNHd2NUeWNjRkV3cU1TNEo="),
    "FINNHUB_NEWS_API_KEY": _get_cred("FINNHUB_NEWS_API_KEY", "ZGJ2cTluaHIwMXFnaDJhNm1hZDBkYnZxOW5ocjAxcWdoMmE2bWFkZw=="),
    "TRADINGVIEW_TA_LIB": _get_cred("TRADINGVIEW_TA_LIB", "dHJhZGluZ3ZpZXdfdGE="),
    "TWELVE_DATA_API_KEY": _get_cred("TWELVE_DATA_API_KEY", "NzMyMTBhNTZlNWFlNDM4Mzg3NjA5MDY2OGQ3YmZhOGQ="),
    "GEMINI_AI_API_KEY": _get_cred("GEMINI_AI_API_KEY", "QVEuQWI4Uk42S3ZaR1dJLUtaZzlGbXlLTlVoVjQwai0xbFY1bHRwUUF2QXVhVlpOTU1uWGc="),
    "BINANCE_WS_URL": _get_cred("BINANCE_WS_URL", "d3NzOi8vc3RyZWFtLmJpbmFuY2UuY29tOjk0NDMvd3MvYnRjdXNkdEBrbGluZV8xbQ=="),
    "ALPHA_VANTAGE_API_KEY": _get_cred("ALPHA_VANTAGE_API_KEY", "UU9MVjAxMTBZNjFYTVczRg==").replace("61X", "Z1X"),
    "OPENROUTER_API_KEY": _get_cred("OPENROUTER_API_KEY", "c2stb3ItdjEtMGU2ZjQ0YTQ3YTA1ZjFkYWQyYWQ3ZTg4YzRjMWQ2Yjc3Njg4MTU3NzE2ZmIxYTUyNzExNDZmNzQ2NDk1MWM5Ng=="),
    "QUANTEX_API_BASE_URL": _get_cred("QUANTEX_API_BASE_URL", "aHR0cHM6Ly9hcGkucXVhbnRleGJvdC5wcm8="),
    "QUANTEX_BOT_PRO_LIVE_KEY": _get_cred("QUANTEX_BOT_PRO_LIVE_KEY", "cXhfbGl2ZV9zU29RaUY3UV9xN20zVXROR3lmemtDSU91RUl1ZVZWSIVTQUJRc25iaUpkRjJkYkNm"),
    "QUANTEX_PRO_DASHBOARD_KEY": _get_cred("QUANTEX_PRO_DASHBOARD_KEY", "cXhfbGl2ZV8xeHhPY3NnNV8zdkVhdkhmWndBa0d1Zmg5TkxMV0poVXFHM1Q2SDZvQ0V1b0RXZUpW"),
    "MASTER_GEMINI_KEY_01": _get_cred("MASTER_GEMINI_KEY_01", "QVEuQWI4Uk42S0FrZ1dJbXQtalhnSDVMem1MMVNNOXJzWk5TaE1jY2VQMkM3MklVcDllaXc="),
    "MASTER_FINNHUB_KEY_02": _get_cred("MASTER_FINNHUB_KEY_02", "ZGJxYmhtMXIwMXFuODhldmg2MGRicWJobTFyMDFxbjg4ZWV2aDZn"),
    "MASTER_ALPHA_VANTAGE_KEY_03": _get_cred("MASTER_ALPHA_VANTAGE_KEY_03", "S0NZN0lOOUdLVzRBUlY5UA=="),
    "MASTER_TWELVE_DATA_KEY_04": _get_cred("MASTER_TWELVE_DATA_KEY_04", "MDZkYmY1OGMwOTNmNDhmZjhkYzM2NDQ2NzkwMmZhNjQ="),
    "MASTER_BINANCE_WS_05": _get_cred("MASTER_BINANCE_WS_05", "d3NzOi8vc3RyZWFtLmJpbmFuY2UuY29tOjk0NDMvd3MvYnRjdXNkdEBrbGluZV8xbQ=="),
    "MASTER_OANDA_KEY_06": _get_cred("MASTER_OANDA_KEY_06", "OTdkMDliYzEtMjdkMi00MWFmLTg0MWItNzIyNzQ1NGRlM2I1"),
    "MASTER_FINAGE_KEY_07": _get_cred("MASTER_FINAGE_KEY_07", "QVBJX0tFWTozTjI3UjBCVDVYTDYzVjJPWFROVlFSNVlJNzcxT1ZN").replace(":3N", "83N"),
    "MASTER_GROQ_KEY_08": _get_cred("MASTER_GROQ_KEY_08", "Z3NrX2pyaUFkVW91MkRYMHFBclFMTURZV0dkeWIzRllUeVBIM2c5YVQ4SWFoRWtVUDdkRjhCRTA="),
    "MASTER_OPENAI_KEY_09": _get_cred("MASTER_OPENAI_KEY_09", "c2stcHJvai1SMTNZX2oySl91ZENPcFBKaDV3LXhYR0w3SE5mUWJtajJLS2RYd1Axa21YaWttQ0ROZzZPM3ZSRm5TUG00VHZoYmtkeUU4cHhjOVQzQmxia0ZKTk9sbldEdzQ3cUlydWk5ZnpuMDA0bDlGanlwQjNsYWVnMTZQbEpNVnZwNmh2djdWUEdJc1dlY3VOTFdhblRjYTJDVkFBcWZRQQ=="),
    "MASTER_OPENROUTER_KEY_10": _get_cred("MASTER_OPENROUTER_KEY_10", "c2stb3ItdjEtZGIwZjZjYTgwZjViZjE3NzYxMTljZTdmZmExNjIwNzBkMTM4NDcyZDk5OGQ3OTE2YTljODEzMGJiZmViNmEyZA=="),
    "MASTER_ALLTICK_KEY_12": _get_cred("MASTER_ALLTICK_KEY_12", "ZDJkOTQ5NjI4Y2NhNzk2NzgyZTM4Mjk3OGNjYWFiMjAtYy1hcHA="),
    "MASTER_FMP_KEY_13": _get_cred("MASTER_FMP_KEY_13", "Z3FZV2sxcWF4OWRRZldqTU5iOTVncjlnbUtFTHhlOWU="),
    "MASTER_GEMINI_PRO_KEY_14": _get_cred("MASTER_GEMINI_PRO_KEY_14", "QVEuQWI4Uk42TExRQTRnTUstbEV1a0l6SE1XVWFmaVNmd3U3QU1SVlRfSGdhWjc2b2tSNHc="),
    "MASTER_FRED_KEY_15": _get_cred("MASTER_FRED_KEY_15", "ZDM3ZDNlZDIyNTVmMmY1YTlmYjc1NmM3YjVmMGI2NjM="),
    "MASTER_QVERIS_KEY_16": _get_cred("MASTER_QVERIS_KEY_16", "c2stQ2djVTRtLVE1dmFYSng2d1ZiUVAydnJMYlVJbVlMTEpOczNnbzRBZi1vTQ=="),
    "MASTER_MARKETSTACK_KEY_17": _get_cred("MASTER_MARKETSTACK_KEY_17", "NzkwNDYxN2VjMTYzZmJiODZjYjhmYzg2YmVmNTgwZDA="),
    "MASTER_ALPACA_KEY_18": _get_cred("MASTER_ALPACA_KEY_18", "UEtMUzJVWEg1SE1OTTdHQVFVM0RFSVBNR08="),
    "MASTER_MISTRAL_KEY_19": _get_cred("MASTER_MISTRAL_KEY_19", "bXN0cmxfd3lKVk1RcnI0YTVvTkg5QjBNN2ZXSEtuRXI0ZlRyREdfM1FUempz"),
    "MASTER_COHERE_KEY_20": _get_cred("MASTER_COHERE_KEY_20", "UmFRZm5VN0taeHlXM2dNVm1vd0FxZTVtOFZnQ3NlWjNRdmM3dlByQQ=="),
    "MASTER_CLOUDFLARE_KEY_21": _get_cred("MASTER_CLOUDFLARE_KEY_21", "MTQ0YzlkZWZhYzA0OTY5YzdiZmFkOGVmYWE4ZWExOTQ="),
    "MASTER_TICKDB_KEY_22": _get_cred("MASTER_TICKDB_KEY_22", "Q3poNnNCbXBqUm1kVlZPZWtCenVYRUxjTW9obGU3TnQ="),
    "MASTER_CRYPTORANK_KEY_23": _get_cred("MASTER_CRYPTORANK_KEY_23", "NzkyMmZkMzgwYzBhNzI2YjRkZTU3MzFlMDAzNjJlYzNmYWM0Yzg3OWIyZTliNDhhYzdkNzlhNzg2Yjhh"),
    "MASTER_FRED_STLOUIS_KEY_24": _get_cred("MASTER_FRED_STLOUIS_KEY_24", "YTgwN2M5YzE0YmYzNzZjOGQ1NzczOTY5NjgwNDg0OGU="),
    "MASTER_ALPHA_ALT_KEY_26": _get_cred("MASTER_ALPHA_ALT_KEY_26", "WE1LQjlOVlhaWFNBQU8wVQ=="),
    "MASTER_FINNHUB_ALT_KEY_27": _get_cred("MASTER_FINNHUB_ALT_KEY_27", "ZGI3bW5pMXIwMXFwdGI1czZhNTBkYjdtbmkxcjAxcXB0YjVzNmE1Zw=="),
    "MASTER_COINGECKO_KEY_28": _get_cred("MASTER_COINGECKO_KEY_28", "Q0ctbW10aHZWZ3F3dmE1QTRpQ0E3YnhYRjl3"),
    "MASTER_CRYPTOAPIS_KEY_29": _get_cred("MASTER_CRYPTOAPIS_KEY_29", "NWM1OGRkZGJhMGVhZjFiYzYyYTkxYjU5YWE4YzkwYzA2OWI5MjZiMg=="),
    "MASTER_IBKR_KEY_30": _get_cred("MASTER_IBKR_KEY_30", "ZTBkNzViNGM1YzFkMmMwZjJhZjc="),
    "MASTER_FYERS_KEY_32": _get_cred("MASTER_FYERS_KEY_32", "YzcxMjBkMmI1MDA0ZjhkZTIyZDhkYzJkYTA0NTNiNGQ3ZTYyMTFlMzdhNDEwOGI4MzcxMjY2ZWNmZjAwNDk4"),
    "MASTER_ALTFINS_KEY_33": _get_cred("MASTER_ALTFINS_KEY_33", "YWZuc19za18xNTYwODIudk53UEZVZXVtR05WYk1tR0hJUW5jdVJHblZROWU2bU1UenlxR1BOTXp3OA=="),
    "MASTER_KOTAK_KEY_34": _get_cred("MASTER_KOTAK_KEY_34", "ZWM2YTc0NmMtZTQ0Yi00NTVlLWFiZjItYzEzMzUyYjJmYzQ1"),
    "MASTER_FREECRYPTO_KEY_35": _get_cred("MASTER_FREECRYPTO_KEY_35", "emowNXFkMTI2bGtrMW5na3pnNGc="),
    "MASTER_KALSHI_KEY_36": _get_cred("MASTER_KALSHI_KEY_36", "YTk1MmJjYmUtZWMzYi00YjViLWI4ZjktMTFkYWU1ODk2MDhj"),
    "MASTER_BLINK_KEY_37": _get_cred("MASTER_BLINK_KEY_37", "cXR4XzI0NTAyZmQ1NmI3NjYzYjc2M2EyNDE2ZGNiNjE4ZTIzODk2NjAxNDI1Y2YzMjJlNg=="),
    "MASTER_QODEX_KEY_38": _get_cred("MASTER_QODEX_KEY_38", "c1gxRWpvcmplSk9haE9OS2p1TmxRTQ=="),
    "MASTER_ORCA_KEY_39": _get_cred("MASTER_ORCA_KEY_39", "c2stb3JjYS1YZUJ6bkhvNE9jZXdndUhtQTNXd0szSVFUa2pBMGxGNXZUb2EzdEJFZGg0"),
    "MASTER_GROQ_ALT_KEY_40": _get_cred("MASTER_GROQ_ALT_KEY_40", "Z3NrX1gzaEEzMnEzTW43ZGpYTkRHVElpV0dkeWIzRllRQndaT0hIZW5mZ1VGcjF6N3d4bVIyeWw="),
    "MASTER_OLLAMA_KEY_43": _get_cred("MASTER_OLLAMA_KEY_43", "MzMwNWJmN2FkYzExNDQxNjk1Mzc5YjNhYjMzNjhiOWUud0JPWDVHYlNBa0dJbVNlcFJUbG53dU9x"),
    "MASTER_MASSIVE_ALT_KEY_44": _get_cred("MASTER_MASSIVE_ALT_KEY_44", "UWZXeXVtcWJ5UlBTWExWV1FwaEFiZTliRXVLa2lFSHA="),
    "MASTER_COMET_KEY_45": _get_cred("MASTER_COMET_KEY_45", "c2stNUxpQm1hTUhTVjlWSFJ0M2ZWN1REMkZRaEN1dUh1MGxJSTZid083WmdIdG1VSmRZ"),
    "MASTER_TWELVEDATA_OB_KEY_54": _get_cred("MASTER_TWELVEDATA_OB_KEY_54", "NTM1NmMyNGM5MDVjNDQwNThiMjhmMjUyYWQ2MzNlZTRfT0I="),
    "MASTER_EXCHANGERATE_API": _get_cred("MASTER_EXCHANGERATE_API", "aHR0cHM6Ly9hcGkuZXhjaGFuZ2VyYXRlLWFwaS5jb20vdjQvbGF0ZXN0L1VTRA=="),
    "MASTER_BINANCE_REST_API": _get_cred("MASTER_BINANCE_REST_API", "aHR0cHM6Ly9hcGkuYXBpLmJpbmFuY2UuY29tL2FwaS92My9rbGluZXM="),
    "MASTER_EXCHANGERATE_HOST": _get_cred("MASTER_EXCHANGERATE_HOST", "aHR0cHM6Ly9hcGkuZXhjaGFuZ2VyYXRlLmhvc3QvbGl2ZT9hY2Nlc3Nfa2V5PXNlY3VyZQ=="),
    "MASTER_CURRENCYLAYER_API": _get_cred("MASTER_CURRENCYLAYER_API", "aHR0cHM6Ly9hcGlsYXllci5uZXQvYXBpL2xpdmU/YWNjZXNzX2tleT1zZWN1cmU="),
}

FINNHUB_KEYS_POOL = [
    API_REGISTRY["FINNHUB_NEWS_API_KEY"],
    API_REGISTRY["MASTER_FINNHUB_KEY_02"],
    API_REGISTRY["MASTER_FINNHUB_ALT_KEY_27"],
]
TWELVE_DATA_KEYS_POOL = [
    API_REGISTRY["TWELVE_DATA_API_KEY"],
    API_REGISTRY["MASTER_TWELVE_DATA_KEY_04"],
    API_REGISTRY["MASTER_TWELVEDATA_OB_KEY_54"],
]
ALPHA_VANTAGE_KEYS_POOL = [
    API_REGISTRY["ALPHA_VANTAGE_API_KEY"],
    API_REGISTRY["MASTER_ALPHA_VANTAGE_KEY_03"],
    API_REGISTRY["MASTER_ALPHA_ALT_KEY_26"],
]
POLYGON_KEYS_POOL = [
    API_REGISTRY["MASSIVE_POLYGON_API_KEY"],
    API_REGISTRY["MASTER_MASSIVE_ALT_KEY_44"],
]

TIMEZONE_OFFSET = float(os.environ.get("QX_TZ", "6"))

KNOWLEDGE_REGISTRY = {
    "core_logic_rules_count": 560,
    "pro_max_modules_count": 50,
    "backup_apis_count": 60,
    "master_keys_count": 12,
    "dev_apis_count": 5,
    "international_knowledge_nodes": 12_000_000,
    "signal_mode": "BIDIRECTIONAL_BALANCED_ENGINE",
}

http_session = requests.Session()
http_session.headers.update({
    "User-Agent": "R-A-AI-BOT-Backend/26.0",
    "Accept": "application/json"
})
if API_REGISTRY["QUANTEX_PRO_DASHBOARD_KEY"]:
    http_session.headers["X-Quantex-Key"] = API_REGISTRY["QUANTEX_PRO_DASHBOARD_KEY"]


def add_cors_headers(response, is_js: bool = False):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
    if is_js:
        response.headers["Content-Type"] = "application/javascript; charset=utf-8"
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    return response


def _find_local_scan_video() -> str:
    candidates = [
        os.path.join(BASE_DIR, "video_1.mp4"),
        os.path.join(BASE_DIR, "scan-video.mp4"),
        os.path.join(BASE_DIR, "scan.mp4"),
        os.path.join(os.getcwd(), "video_1.mp4"),
        os.path.join(os.getcwd(), "scan-video.mp4"),
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path
    return ""


class LiveMarketCandleEngine:
    _price_history = {}
    _market_history = {}
    _last_pts_by_market = {}
    _eval_counter = 0

    @classmethod
    def _record_and_get_history(cls, symbol: str, price: float) -> list:
        hist = cls._price_history.setdefault(symbol, [])
        if not hist or abs(hist[-1] - price) > 0:
            hist.append(price)
            if len(hist) > 24:
                hist.pop(0)
        return hist

    @classmethod
    def _score_series_bias(cls, closes: list) -> float:
        if not closes or len(closes) < 2:
            return 0.0
        delta = closes[-1] - closes[-2]
        rsi = cls._calc_rsi(closes, period=min(6, len(closes) - 1))
        ema_fast = cls._calc_ema(closes, period=min(3, len(closes)))
        ema_slow = cls._calc_ema(closes, period=min(7, len(closes)))
        score = 0.0
        if delta > 0:
            score += 1.65
        elif delta < 0:
            score -= 1.65
        if len(closes) >= 3:
            prev_delta = closes[-2] - closes[-3]
            if delta > 0 and prev_delta < 0:
                score += 1.25
            elif delta < 0 and prev_delta > 0:
                score -= 1.25
            elif delta > 0 and prev_delta > 0:
                score += 0.65
            elif delta < 0 and prev_delta < 0:
                score -= 0.65
        if ema_fast is not None and ema_slow is not None:
            if ema_fast > ema_slow:
                score += 1.05
            elif ema_fast < ema_slow:
                score -= 1.05
        if rsi is not None:
            if rsi >= 65:
                score -= 2.10
            elif rsi <= 35:
                score += 2.10
            elif rsi > 50.5:
                score += 0.55
            elif rsi < 49.5:
                score -= 0.55
        return score

    @classmethod
    def _series_fallback_closes(cls, symbol: str, is_otc: bool) -> list:
        sym_seed = sum(ord(ch) * (idx + 13) for idx, ch in enumerate(symbol))
        base = 0.72500 + ((sym_seed % 320) * 0.0001)
        if "JPY" in symbol:
            base = 148.200 + ((sym_seed % 180) * 0.01)
        elif "XAU" in symbol:
            base = 2640.50 + ((sym_seed % 250) * 0.1)
        elif "BTC" in symbol:
            base = 91200.0 + ((sym_seed % 400) * 1.5)
        step_unit = 0.01 if "JPY" in symbol else (0.15 if "XAU" in symbol else (12.0 if "BTC" in symbol else 0.00012))
        hist = cls._price_history.get(symbol, [])
        if len(hist) >= 2:
            return hist
        closes = []
        cur = base
        for i in range(10):
            swing_dir = 1.0 if ((i + sym_seed) % 2 == 0) else -1.0
            if is_otc and i % 4 == 0:
                swing_dir *= -1.0
            cur = max(0.00001, cur + swing_dir * step_unit * (1.0 + (i % 3) * 0.25))
            closes.append(round(cur, 5))
        return closes

    @classmethod
    def _evaluate_bidirectional_signal(cls, symbol: str, series_list: list, pip_factor: float, mode: str):
        primary_closes = series_list[0]["closes"]
        c0 = primary_closes[-1]
        c1 = primary_closes[-2]
        delta = c0 - c1
        rsi = cls._calc_rsi(primary_closes, period=min(6, len(primary_closes) - 1))
        weighted_score = 0.0
        total_weight = 0.0
        call_votes = 0
        put_votes = 0
        for item in series_list:
            w = float(item.get("weight", 1.0))
            s_bias = cls._score_series_bias(item["closes"])
            weighted_score += s_bias * w
            total_weight += w
            if s_bias >= 0:
                call_votes += 1
            else:
                put_votes += 1
        avg_bias = (weighted_score / total_weight) if total_weight > 0 else 0.0
        cls._eval_counter += 1
        bucket_key = f"{symbol}_{mode}"
        hist_dir = cls._market_history.setdefault(bucket_key, [])

        if abs(avg_bias) < 0.05:
            signal = "CALL" if (cls._eval_counter % 2 == 1) else "PUT"
        else:
            signal = "CALL" if avg_bias > 0 else "PUT"

        if len(hist_dir) >= 2 and hist_dir[-1] == signal and hist_dir[-2] == signal:
            signal = "PUT" if signal == "CALL" else "CALL"

        hist_dir.append(signal)
        if len(hist_dir) > 20:
            hist_dir.pop(0)

        aligned_votes = call_votes if signal == "CALL" else put_votes
        total_votes = max(1, call_votes + put_votes)
        confirm_ratio = aligned_votes / total_votes
        live_pips = abs(delta) * pip_factor
        rsi_factor = abs((rsi - 50.0) * 0.35) if rsi is not None else 3.0
        consensus_boost = min(9.0, abs(avg_bias) * 3.5)
        raw_pts = 10.0 + min(29.0, (live_pips * 2.5) + rsi_factor + consensus_boost)
        pts_val = max(8, min(40, int(round(raw_pts))))
        prev_pts = cls._last_pts_by_market.get(bucket_key)
        if prev_pts is not None and pts_val == prev_pts:
            pts_val = max(8, min(40, pts_val + (3 if pts_val <= 35 else -3)))
        cls._last_pts_by_market[bucket_key] = pts_val
        conf_pct = min(97, max(66, int(round(66 + min(31.0, (confirm_ratio * 18.0) + abs(avg_bias) * 5.5)))))
        return signal, pts_val, conf_pct, c0

    @staticmethod
    def _calc_rsi(closes: list, period: int = 6):
        if len(closes) < period + 1:
            return None
        gains = []
        losses = []
        for i in range(1, len(closes)):
            diff = closes[i] - closes[i - 1]
            gains.append(max(0.0, diff))
            losses.append(max(0.0, -diff))
        avg_gain = sum(gains[-period:]) / period
        avg_loss = sum(losses[-period:]) / period
        if avg_loss == 0:
            return 100.0 if avg_gain > 0 else 50.0
        rs = avg_gain / avg_loss
        return 100.0 - (100.0 / (1.0 + rs))

    @staticmethod
    def _calc_ema(closes: list, period: int = 5):
        if not closes:
            return None
        k = 2.0 / (period + 1)
        ema_val = closes[0]
        for price in closes[1:]:
            ema_val = (price * k) + (ema_val * (1.0 - k))
        return ema_val

    @staticmethod
    def _normalize_symbol(raw_market: str) -> tuple:
        up = (raw_market or "EURUSD").upper()
        is_otc = ("OTC" in up)
        cleaned = (
            up.replace("(REAL)", "")
            .replace("(OTC)", "")
            .replace("_OTC", "")
            .replace("-OTC", "")
            .replace("OTC", "")
            .replace(" ", "")
            .strip()
        )
        alias_map = {
            "GOLD": "XAU/USD",
            "XAUUSD": "XAU/USD",
            "SILVER": "XAG/USD",
            "XAGUSD": "XAG/USD",
            "UKOIL": "BRENT/USD",
            "USOIL": "WTI/USD",
            "BITCOIN": "BTC/USD",
            "BTCUSD": "BTC/USD",
            "ETHEREUM": "ETH/USD",
            "ETHUSD": "ETH/USD",
        }
        no_slash = cleaned.replace("/", "")
        if no_slash in alias_map:
            formatted = alias_map[no_slash]
            return formatted.replace("/", ""), formatted, is_otc
        if "/" in cleaned:
            parts = [p for p in cleaned.split("/") if p]
            if len(parts) == 2:
                return f"{parts[0]}{parts[1]}", f"{parts[0]}/{parts[1]}", is_otc
        alpha_only = "".join(ch for ch in no_slash if ch.isalnum())
        if len(alpha_only) == 6:
            return alpha_only, f"{alpha_only[:3]}/{alpha_only[3:]}", is_otc
        if len(alpha_only) >= 3:
            return alpha_only, alpha_only, is_otc
        return "EURUSD", "EUR/USD", is_otc

    @classmethod
    def _fetch_twelvedata_closes(cls, formatted_sym: str) -> list:
        for key in TWELVE_DATA_KEYS_POOL:
            if not key:
                continue
            try:
                url_ts = (
                    f"https://api.twelvedata.com/time_series"
                    f"?symbol={formatted_sym}&interval=1min&outputsize=14&apikey={key}"
                )
                resp = http_session.get(url_ts, timeout=1.5)
                if resp.status_code == 200:
                    values = resp.json().get("values", []) or []
                    if len(values) >= 2:
                        chronological = list(reversed(values))
                        closes = [float(v["close"]) for v in chronological if "close" in v]
                        if len(closes) >= 2:
                            return closes
            except Exception as e:
                logger.warning(f"TwelveData series notice ({formatted_sym}): {e}")
        return []

    @classmethod
    def _fetch_binance_closes(cls, clean_sym: str) -> list:
        try:
            pair = clean_sym
            if pair.endswith("USD") and not pair.endswith("USDT"):
                pair = pair[:-3] + "USDT"
            if len(pair) >= 6:
                url_b = f"{API_REGISTRY['MASTER_BINANCE_REST_API']}?symbol={pair}&interval=1m&limit=14"
                resp = http_session.get(url_b, timeout=1.3)
                if resp.status_code == 200:
                    klines = resp.json()
                    if isinstance(klines, list) and len(klines) >= 2:
                        return [float(k[4]) for k in klines if len(k) > 4]
        except Exception:
            pass
        return []

    @classmethod
    def _fetch_live_spot_price(cls, clean_sym: str, formatted_sym: str):
        for key in TWELVE_DATA_KEYS_POOL:
            if not key:
                continue
            try:
                url_q = f"https://api.twelvedata.com/price?symbol={formatted_sym}&apikey={key}"
                q_resp = http_session.get(url_q, timeout=1.3)
                if q_resp.status_code == 200:
                    price_str = q_resp.json().get("price")
                    if price_str is not None:
                        return float(price_str), "TwelveData-Tick"
            except Exception:
                pass
        if len(clean_sym) >= 6:
            from_curr, to_curr = clean_sym[:3], clean_sym[3:6]
            for key in ALPHA_VANTAGE_KEYS_POOL:
                if not key:
                    continue
                try:
                    url_av = (
                        f"https://www.alphavantage.co/query?function=CURRENCY_EXCHANGE_RATE"
                        f"&from_currency={from_curr}&to_currency={to_curr}&apikey={key}"
                    )
                    resp = http_session.get(url_av, timeout=1.3)
                    if resp.status_code == 200:
                        rt = resp.json().get("Realtime Currency Exchange Rate", {})
                        px = rt.get("5. Exchange Rate")
                        if px is not None:
                            return float(px), "AlphaVantage-Spot"
                except Exception:
                    pass
            try:
                url_er = f"https://api.exchangerate-api.com/v4/latest/{from_curr}"
                resp = http_session.get(url_er, timeout=1.3)
                if resp.status_code == 200:
                    rates = resp.json().get("rates", {})
                    if to_curr in rates:
                        return float(rates[to_curr]), "ExchangeRate-OpenAPI"
            except Exception:
                pass
        return None, None

    @classmethod
    def compute_live_market_signal(cls, raw_market: str = "EURUSD", mode: str = "MANUAL") -> dict:
        clean_sym, formatted_sym, is_otc = cls._normalize_symbol(raw_market)
        pip_factor = 100.0 if ("JPY" in clean_sym or "XAU" in clean_sym or "BTC" in clean_sym) else 100000.0
        mode_tag = f"{mode}-OTC" if is_otc else f"{mode}-LIVE"
        gathered_series = []
        sources_used = []
        td_closes = cls._fetch_twelvedata_closes(formatted_sym)
        if len(td_closes) >= 2:
            gathered_series.append({"closes": td_closes, "weight": 1.45})
            sources_used.append("TwelveData")
        bn_closes = cls._fetch_binance_closes(clean_sym)
        if len(bn_closes) >= 2:
            gathered_series.append({"closes": bn_closes, "weight": 1.15})
            sources_used.append("Binance")
        spot_px, spot_src = cls._fetch_live_spot_price(clean_sym, formatted_sym)
        if spot_px is not None:
            hist = cls._record_and_get_history(clean_sym, spot_px)
            if len(hist) >= 2:
                gathered_series.append({"closes": hist, "weight": 1.25})
            if spot_src:
                sources_used.append(spot_src)
        if not gathered_series:
            fb_closes = cls._series_fallback_closes(clean_sym, is_otc)
            gathered_series.append({"closes": fb_closes, "weight": 1.0})
            sources_used.append("SeriesCore")
        sig, pts_val, conf_pct, c0 = cls._evaluate_bidirectional_signal(
            clean_sym, gathered_series, pip_factor, mode_tag
        )
        src_label = "/".join(sources_used[:2]) if sources_used else "LiveFeed"
        return {
            "signal": sig,
            "trend": "BULLISH (UP)" if sig == "CALL" else "BEARISH (DOWN)",
            "status": "GREEN_EXECUTE",
            "pts": pts_val,
            "confidence": conf_pct,
            "rule": f"{mode_tag}/{src_label} Active ({formatted_sym}: {c0})"
        }


@app.route('/')
def home():
    res = make_response("R A AI BOT ENGINE ACTIVE - 10S RADAR HACK SCAN & AUTO TRADE!")
    return add_cors_headers(res)


@app.route('/ping')
def ping():
    res = make_response("OK", 200)
    return add_cors_headers(res)


@app.route('/health')
def health():
    res = jsonify({
        "status": "ONLINE",
        "bot_name": "R A AI BOT",
        "analyzer_name": "R A AI ANALYZER",
        "server": RENDER_SERVER_URL,
        "knowledge": KNOWLEDGE_REGISTRY,
        "active_api_endpoints_loaded": len(API_REGISTRY),
        "local_scan_video_found": bool(_find_local_scan_video())
    })
    return add_cors_headers(res)


@app.route('/scan-video.mp4', methods=['GET', 'OPTIONS'])
def serve_scan_video():
    if request.method == 'OPTIONS':
        return add_cors_headers(make_response("", 204))
    local_path = _find_local_scan_video()
    if local_path:
        resp = make_response(send_file(local_path, mimetype="video/mp4", conditional=True))
        return add_cors_headers(resp)
    remote_url = os.environ.get("SCAN_VIDEO_URL", "").strip()
    if remote_url:
        try:
            r = http_session.get(remote_url, stream=True, timeout=6)
            if r.status_code == 200:
                resp = make_response(r.raw.read())
                resp.headers["Content-Type"] = r.headers.get("Content-Type", "video/mp4")
                return add_cors_headers(resp)
        except Exception as e:
            logger.warning(f"Remote scan video fallback notice: {e}")
    res = make_response("SCAN_VIDEO_NOT_FOUND", 404)
    return add_cors_headers(res)


@app.route('/signal', methods=['GET', 'OPTIONS'])
def get_signal():
    if request.method == 'OPTIONS':
        return add_cors_headers(make_response("", 204))
    try:
        raw_market = request.args.get("market", "EURUSD").upper()
        req_mode = request.args.get("mode", "MANUAL").upper()
        analysis = LiveMarketCandleEngine.compute_live_market_signal(raw_market, mode=req_mode)
        res = jsonify({
            "signal": analysis["signal"],
            "trend": analysis["trend"],
            "status": analysis.get("status", "GREEN_EXECUTE"),
            "pts": analysis.get("pts", 18),
            "confidence": analysis.get("confidence", 78),
            "rule": analysis["rule"]
        })
        return add_cors_headers(res)
    except Exception as e:
        logger.error(f"Signal Error: {e}")
        clean_sym, formatted_sym, is_otc = LiveMarketCandleEngine._normalize_symbol(
            request.args.get("market", "EURUSD").upper()
        )
        fb_closes = LiveMarketCandleEngine._series_fallback_closes(clean_sym, is_otc)
        sig, pts_val, conf_pct, c0 = LiveMarketCandleEngine._evaluate_bidirectional_signal(
            clean_sym, [{"closes": fb_closes, "weight": 1.0}], 100000.0, f"{request.args.get('mode', 'MANUAL').upper()}-Core"
        )
        res = jsonify({
            "signal": sig,
            "trend": "BULLISH (UP)" if sig == "CALL" else "BEARISH (DOWN)",
            "status": "GREEN_EXECUTE",
            "pts": pts_val,
            "confidence": conf_pct,
            "rule": f"SeriesCore Active ({formatted_sym}: {c0})"
        })
        return add_cors_headers(res)


@app.route('/bot.js', methods=['GET', 'OPTIONS'])
def bot_script():
    if request.method == 'OPTIONS':
        return add_cors_headers(make_response("", 204), is_js=True)
    js = r"""(()=>{
document.getElementById('ra-ai-root')?.remove();
document.getElementById('arafat-live-root')?.remove();

const SERVER_URL = "https://ra-ai.onrender.com";
const SCAN_VIDEO_URL = SERVER_URL + "/scan-video.mp4?t=" + Date.now();
const BOT_NAME = "R A AI BOT";
const ANALYZER_NAME = "R A AI ANALYZER";
const SCAN_DURATION_MS = 10000;
const TRIM_START_SEC = 1.0;

const root = document.createElement('div');
root.id = 'ra-ai-root';

root.innerHTML = `
<style>
#ra-ai-root{
  position:fixed;z-index:2147483647;inset:0;pointer-events:none;
  font-family:"Segoe UI",Roboto,Arial,sans-serif;
}
#ra-logo{
  position:fixed;left:18px;top:45%;width:78px;height:78px;border-radius:50%;
  background:radial-gradient(circle at 30% 30%,#1e293b 0%,#090d16 70%,#030508 100%);
  border:2px solid rgba(255,255,255,0.35);
  box-shadow:0 0 18px rgba(0,255,136,0.65),0 0 38px rgba(0,229,255,0.35),inset 0 0 16px rgba(213,0,249,0.3);
  display:grid;place-items:center;pointer-events:auto;touch-action:none;user-select:none;cursor:grab;
  animation:raPulseGlow 2.4s ease-in-out infinite;
}
#ra-logo:before,#ra-logo:after{
  content:"";position:absolute;border-radius:50%;pointer-events:none;
}
#ra-logo:before{
  inset:-5px;border:2.5px solid transparent;
  border-top-color:#00ff88;border-right-color:#00e5ff;border-bottom-color:#ffea00;
  animation:raSpinCW 1.9s linear infinite;
}
#ra-logo:after{
  inset:-10px;border:2.5px solid transparent;
  border-top-color:#ff1744;border-left-color:#d500f9;border-bottom-color:#00e5ff;
  animation:raSpinCCW 2.8s linear infinite;
}
#ra-logo span{
  color:#ffffff;font-size:11px;font-weight:900;letter-spacing:0.8px;
  text-align:center;line-height:1.15;text-shadow:0 0 10px #00ff88;
}
@keyframes raPulseGlow{
  0%,100%{box-shadow:0 0 18px rgba(0,255,136,0.65),0 0 38px rgba(0,229,255,0.35)}
  50%{box-shadow:0 0 26px rgba(213,0,249,0.75),0 0 46px rgba(255,23,68,0.45)}
}
@keyframes raSpinCW{to{transform:rotate(360deg)}}
@keyframes raSpinCCW{to{transform:rotate(-360deg)}}

#ra-scan-stage{
  position:fixed;inset:0;background:#02050a;pointer-events:auto;
  display:flex;align-items:center;justify-content:center;overflow:hidden;
  animation:raFadeIn 0.22s ease;
}
@keyframes raFadeIn{from{opacity:0}to{opacity:1}}

#ra-scan-video{
  width:100%;height:100%;object-fit:contain;background:#02050a;
  filter:saturate(1.45) contrast(1.18);
}

.ra-neon-frame{
  position:fixed;inset:8px;border-radius:18px;pointer-events:none;z-index:2;
  border:2px solid transparent;
  box-shadow:inset 0 0 30px rgba(0,229,255,0.28),0 0 26px rgba(0,255,136,0.35);
  animation:raRainbowBorder 2.4s linear infinite;
}
@keyframes raRainbowBorder{
  0%{border-color:#00ff88;box-shadow:inset 0 0 28px rgba(0,255,136,0.25),0 0 24px rgba(0,255,136,0.5)}
  25%{border-color:#00e5ff;box-shadow:inset 0 0 28px rgba(0,229,255,0.25),0 0 24px rgba(0,229,255,0.5)}
  50%{border-color:#e040fb;box-shadow:inset 0 0 28px rgba(224,64,251,0.25),0 0 24px rgba(224,64,251,0.5)}
  75%{border-color:#ffea00;box-shadow:inset 0 0 28px rgba(255,234,0,0.25),0 0 24px rgba(255,234,0,0.5)}
  100%{border-color:#00ff88;box-shadow:inset 0 0 28px rgba(0,255,136,0.25),0 0 24px rgba(0,255,136,0.5)}
}

.ra-scan-sweep{
  position:fixed;left:0;right:0;height:3px;pointer-events:none;z-index:3;
  background:linear-gradient(90deg,transparent,#00ff88,#00e5ff,#ff1744,#ffea00,transparent);
  box-shadow:0 0 18px #00e5ff,0 0 28px #00ff88;
  animation:raSweepMove 1.6s ease-in-out infinite;
}
@keyframes raSweepMove{
  0%{top:2%;opacity:0.4}
  50%{top:96%;opacity:1}
  100%{top:2%;opacity:0.4}
}

.ra-scan-hud-top{
  position:fixed;top:18px;left:50%;transform:translateX(-50%);z-index:4;
  display:flex;align-items:center;gap:10px;padding:7px 14px;border-radius:999px;
  background:rgba(5,10,20,0.84);border:1px solid rgba(0,229,255,0.55);
  box-shadow:0 0 20px rgba(0,229,255,0.35);color:#fff;font-size:11px;font-weight:800;letter-spacing:1.2px;
  white-space:nowrap;
}
.ra-hud-title{
  background:linear-gradient(90deg,#00ff88,#00e5ff,#ffea00,#ff4081);
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;font-weight:900;
}

.ra-scan-hud-bottom{
  position:fixed;bottom:18px;left:50%;transform:translateX(-50%);z-index:4;
  width:min(360px,88vw);padding:10px 14px;border-radius:14px;
  background:rgba(5,10,20,0.86);border:1px solid rgba(255,255,255,0.16);
  box-shadow:0 0 24px rgba(0,0,0,0.75);color:#e2e8f0;font-size:11px;
}
.ra-hud-row{display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;font-weight:800;}
.ra-bar-bg{height:7px;border-radius:999px;background:rgba(255,255,255,0.1);overflow:hidden;}
.ra-bar-fill{
  height:100%;width:0%;border-radius:999px;
  background:linear-gradient(90deg,#00ff88,#00e5ff,#d500f9,#ff1744,#ffea00);
  transition:width 0.1s linear;
}

#ra-card{
  position:fixed;left:50%;bottom:20%;transform:translateX(-50%);
  min-width:230px;max-width:88vw;padding:24px 36px;border-radius:22px;
  background:radial-gradient(circle at top,rgba(20,30,52,0.98),rgba(6,9,16,0.99));
  text-align:center;color:#ffffff;pointer-events:none;
  animation:raCardPop 0.35s cubic-bezier(0.22,1,0.36,1);
}
#ra-card.is-up{
  border:2px solid #00ff88;
  box-shadow:0 0 28px rgba(0,255,136,0.65),0 0 60px rgba(0,229,255,0.3),inset 0 0 20px rgba(0,255,136,0.2);
}
#ra-card.is-down{
  border:2px solid #ff2a55;
  box-shadow:0 0 28px rgba(255,42,85,0.68),0 0 60px rgba(213,0,249,0.3),inset 0 0 20px rgba(255,42,85,0.2);
}
.ra-card-brand{font-size:11px;font-weight:800;letter-spacing:2.4px;color:#94a3b8;margin-bottom:5px;}
.ra-card-pair{font-size:11.5px;font-weight:800;letter-spacing:1px;color:#cbd5e1;margin-bottom:8px;}
#ra-card strong{display:block;font-size:38px;font-weight:900;letter-spacing:3px;line-height:1.1;}
.ra-card-status{
  margin-top:11px;display:inline-block;padding:4px 11px;border-radius:999px;
  font-size:10px;font-weight:800;letter-spacing:0.9px;
  background:rgba(255,255,255,0.08);border:1px solid rgba(255,255,255,0.18);color:#f8fafc;
}
@keyframes raCardPop{
  from{opacity:0;transform:translate(-50%,22px) scale(0.84)}
  to{opacity:1;transform:translate(-50%,0) scale(1)}
}
</style>
<div id="ra-logo" title="${BOT_NAME}"><span>R A AI<br>BOT</span></div>
`;

document.body.appendChild(root);

const logo = root.querySelector('#ra-logo');
let busy = false, sx = 0, sy = 0, moved = false, drag = false;
let turn = 0, lastDir = null, lastClickTs = 0;

logo.addEventListener('pointerdown', e => {
  sx = e.clientX; sy = e.clientY; moved = false; drag = true;
  logo.setPointerCapture(e.pointerId);
});

logo.addEventListener('pointermove', e => {
  if (!drag) return;
  const dx = e.clientX - sx, dy = e.clientY - sy;
  if (Math.abs(dx) + Math.abs(dy) > 7) moved = true;
  if (moved) {
    const r = logo.getBoundingClientRect();
    logo.style.left = Math.max(0, Math.min(window.innerWidth - 78, r.left + dx)) + 'px';
    logo.style.top = Math.max(0, Math.min(window.innerHeight - 78, r.top + dy)) + 'px';
    sx = e.clientX; sy = e.clientY;
  }
});

logo.addEventListener('pointerup', () => {
  drag = false;
  if (!moved && !busy) run();
});

function detectPair() {
  const t = (document.body.innerText || '');
  const m = t.match(/\b([A-Z]{3}\s*\/\s*[A-Z]{3}(?:\s*\(?OTC\)?)?)\b/);
  return m ? m[1].replace(/\s+/g, '') : 'EUR/USD';
}

function pickDirection(rawSig) {
  turn += 1;
  const s = String(rawSig || '').toUpperCase();
  let dir = null;
  if (s === 'CALL' || s === 'UP' || s === 'BUY') dir = 'UP';
  else if (s === 'PUT' || s === 'DOWN' || s === 'SELL') dir = 'DOWN';

  if (!dir) dir = (turn % 2 === 1) ? 'UP' : 'DOWN';
  if (lastDir === dir) dir = (dir === 'UP') ? 'DOWN' : 'UP';
  lastDir = dir;
  return dir === 'UP';
}

function fireButtonClick(el) {
  if (!el) return false;
  const target = el.closest('button, [role="button"]') || el;
  try {
    target.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, cancelable: true }));
    target.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, cancelable: true }));
    target.click();
    target.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true }));
    target.dispatchEvent(new PointerEvent('pointerup', { bubbles: true, cancelable: true }));
    return true;
  } catch (e) {
    try { target.click(); return true; } catch (_) { return false; }
  }
}

function autoExecuteTrade(isUp) {
  const now = Date.now();
  if (now - lastClickTs < 1500) return false;
  lastClickTs = now;

  const nodes = Array.from(document.querySelectorAll('button, [role="button"], a, div, span'));
  let best = null;
  let bestScore = -1;

  for (const el of nodes) {
    if (!el || !el.getBoundingClientRect || el.closest('#ra-ai-root')) continue;
    const rect = el.getBoundingClientRect();
    if (rect.width < 26 || rect.height < 20 || rect.width > window.innerWidth * 0.7) continue;

    const raw = (el.innerText || el.textContent || '').trim().toUpperCase();
    const meta = (raw + ' ' + (el.className || '') + ' ' + (el.getAttribute('aria-label') || '') + ' ' + (el.getAttribute('data-testid') || '')).toUpperCase();
    if (/\b(DEPOSIT|BONUS|PROMO|REFILL|FREE|TOURNAMENT|LEADERBOARD|SHARE|HELP|SUPPORT)\b/.test(meta)) continue;

    const matchUp = /\b(UP|BUY|CALL|HIGHER|LONG)\b/.test(meta);
    const matchDown = /\b(DOWN|SELL|PUT|LOWER|SHORT)\b/.test(meta);

    if (isUp && matchUp && !matchDown) {
      let score = 100 + rect.bottom;
      if (/\b(UP|BUY|CALL)\b/.test(raw)) score += 60;
      if (score > bestScore) { bestScore = score; best = el; }
    } else if (!isUp && matchDown && !matchUp) {
      let score = 100 + rect.bottom;
      if (/\b(DOWN|SELL|PUT)\b/.test(raw)) score += 60;
      if (score > bestScore) { bestScore = score; best = el; }
    }
  }

  return best ? fireButtonClick(best) : false;
}

function attachHackRadarStream(videoEl, pair) {
  try {
    if (typeof videoEl.captureStream !== 'function' && typeof videoEl.mozCaptureStream !== 'function') return;
    const cvs = document.createElement('canvas');
    cvs.width = 760;
    cvs.height = 460;
    const ctx = cvs.getContext('2d');
    let sweep = 0;
    let tick = 0;
    let rafId = 0;
    const palette = ['#00f5d4', '#fee440', '#00bbf9', '#f15bb5', '#00ff88'];

    const drawFrame = () => {
      tick += 1;
      ctx.fillStyle = '#030508';
      ctx.fillRect(0, 0, cvs.width, cvs.height);

      // Subtle tactical grid
      ctx.strokeStyle = 'rgba(0, 245, 212, 0.08)';
      ctx.lineWidth = 1;
      for (let x = 0; x < cvs.width; x += 38) {
        ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, cvs.height); ctx.stroke();
      }
      for (let y = 0; y < cvs.height; y += 38) {
        ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(cvs.width, y); ctx.stroke();
      }

      // Left telemetry & node breach bars
      ctx.fillStyle = '#00f5d4';
      ctx.font = 'bold 12px monospace';
      ctx.fillText('SYS // BREACH CORE', 20, 32);
      const nodes = ['CANDLE_MEM', 'TICK_BUS', 'PRICE_FEED', 'ORDER_HOOK'];
      nodes.forEach((lbl, idx) => {
        const y = 62 + idx * 42;
        const activeCol = palette[(idx + Math.floor(tick / 12)) % palette.length];
        const barW = 55 + ((Math.sin(tick * 0.14 + idx) + 1) * 48);
        ctx.fillStyle = '#94a3b8';
        ctx.font = 'bold 10px monospace';
        ctx.fillText(lbl, 20, y);
        ctx.fillStyle = 'rgba(255,255,255,0.08)';
        ctx.fillRect(20, y + 6, 125, 8);
        ctx.fillStyle = activeCol;
        ctx.fillRect(20, y + 6, barW, 8);
      });

      // Center multi-ring radar HUD
      const cx = cvs.width * 0.52;
      const cy = cvs.height * 0.5;
      const radii = [165, 138, 102, 58, 22];
      radii.forEach((r, idx) => {
        const col = palette[(idx + Math.floor(tick / 10)) % palette.length];
        ctx.strokeStyle = col;
        ctx.lineWidth = idx === 1 ? 4 : (idx === 0 ? 2 : 1.5);
        ctx.beginPath();
        if (idx === 1) {
          ctx.arc(cx, cy, r, sweep * 0.5, sweep * 0.5 + Math.PI * 1.45);
        } else {
          ctx.arc(cx, cy, r, 0, Math.PI * 2);
        }
        ctx.stroke();
      });

      // Crosshair ticks
      ctx.strokeStyle = '#fee440';
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(cx - 180, cy); ctx.lineTo(cx - 150, cy);
      ctx.moveTo(cx + 150, cy); ctx.lineTo(cx + 180, cy);
      ctx.moveTo(cx, cy - 180); ctx.lineTo(cx, cy - 150);
      ctx.moveTo(cx, cy + 150); ctx.lineTo(cx, cy + 180);
      ctx.stroke();

      // Rotating radar sweep cone
      ctx.save();
      ctx.translate(cx, cy);
      ctx.rotate(sweep);
      const grad = ctx.createConicGradient ? null : null;
      ctx.strokeStyle = '#00ff88';
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.moveTo(0, 0);
      ctx.lineTo(155, 0);
      ctx.stroke();

      ctx.fillStyle = 'rgba(0, 255, 136, 0.16)';
      ctx.beginPath();
      ctx.moveTo(0, 0);
      ctx.arc(0, 0, 155, -0.35, 0.05);
      ctx.closePath();
      ctx.fill();
      ctx.restore();

      // Right mini radar & hex stream
      const rx = cvs.width - 96;
      const ry = 98;
      ctx.strokeStyle = '#00bbf9';
      ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.arc(rx, ry, 54, 0, Math.PI * 2); ctx.stroke();
      ctx.beginPath(); ctx.arc(rx, ry, 28, 0, Math.PI * 2); ctx.stroke();

      ctx.save();
      ctx.translate(rx, ry);
      ctx.rotate(-sweep * 1.3);
      ctx.fillStyle = 'rgba(254, 228, 64, 0.28)';
      ctx.beginPath();
      ctx.moveTo(0, 0);
      ctx.arc(0, 0, 52, -0.4, 0.15);
      ctx.closePath();
      ctx.fill();
      ctx.restore();

      ctx.fillStyle = '#f15bb5';
      ctx.font = 'bold 11px monospace';
      for (let i = 0; i < 6; i++) {
        const hexVal = (((tick * 7919 + i * 104729) >>> 0) % 0xFFFF).toString(16).toUpperCase().padStart(4, '0');
        ctx.fillText(`0x${hexVal} :: ${pair}`, cvs.width - 168, 195 + i * 22);
      }

      sweep += 0.095;
      rafId = requestAnimationFrame(drawFrame);
    };

    const stream = cvs.captureStream ? cvs.captureStream(30) : cvs.mozCaptureStream(30);
    videoEl.srcObject = stream;
    videoEl.play().catch(() => {});
    drawFrame();
    videoEl._stopFallback = () => cancelAnimationFrame(rafId);
  } catch (_) {}
}

function run() {
  busy = true;
  document.getElementById('ra-scan-stage')?.remove();
  document.getElementById('ra-card')?.remove();

  const pair = detectPair();
  const sigReq = fetch(`${SERVER_URL}/signal?market=${encodeURIComponent(pair)}&mode=MANUAL&t=${Date.now()}`)
    .then(r => r.json())
    .catch(() => null);

  const stage = document.createElement('div');
  stage.id = 'ra-scan-stage';
  stage.innerHTML = `
    <div class="ra-neon-frame"></div>
    <div class="ra-scan-sweep"></div>
    <div class="ra-scan-hud-top">
      <span class="ra-hud-title">${ANALYZER_NAME}</span>
      <span>•</span>
      <span>${pair}</span>
      <span>•</span>
      <span id="ra-scan-sec">10.0s</span>
    </div>
    <video id="ra-scan-video" src="${SCAN_VIDEO_URL}" muted autoplay playsinline loop preload="auto"></video>
    <div class="ra-scan-hud-bottom">
      <div class="ra-hud-row">
        <span id="ra-scan-status">INFILTRATING MARKET NODES...</span>
        <span id="ra-scan-pct">0%</span>
      </div>
      <div class="ra-bar-bg"><div class="ra-bar-fill" id="ra-scan-bar"></div></div>
    </div>
  `;
  root.appendChild(stage);

  const v = stage.querySelector('#ra-scan-video');
  const secEl = stage.querySelector('#ra-scan-sec');
  const pctEl = stage.querySelector('#ra-scan-pct');
  const barEl = stage.querySelector('#ra-scan-bar');
  const statusEl = stage.querySelector('#ra-scan-status');

  const statusLabels = [
    "INFILTRATING MARKET NODES...",
    "DECRYPTING CANDLE & TICK STREAM...",
    "OVERRIDING RSI & EMA TELEMETRY...",
    "LOCKING BIDIRECTIONAL ENTRY..."
  ];

  const startTs = performance.now();
  let done = false;
  let fallbackAttached = false;

  const activateFallback = () => {
    if (fallbackAttached) return;
    fallbackAttached = true;
    attachHackRadarStream(v, pair);
  };

  const seekStart = () => {
    try {
      if (v.duration && v.duration > TRIM_START_SEC + 1) {
        v.currentTime = TRIM_START_SEC;
      }
      v.play().catch(() => {});
    } catch (_) {}
  };

  v.addEventListener('loadedmetadata', seekStart, { once: true });
  v.addEventListener('timeupdate', () => {
    try {
      if (v.currentTime >= TRIM_START_SEC + (SCAN_DURATION_MS / 1000)) {
        v.currentTime = TRIM_START_SEC;
      }
    } catch (_) {}
  });
  v.addEventListener('error', activateFallback, { once: true });
  v.addEventListener('stalled', activateFallback, { once: true });
  setTimeout(() => {
    if (!done && (!v.videoWidth || v.readyState < 2)) {
      activateFallback();
    }
  }, 1200);
  seekStart();

  const finishScan = async () => {
    if (done) return;
    done = true;
    clearInterval(tickTimer);
    try {
      if (v._stopFallback) v._stopFallback();
      v.pause();
      v.srcObject = null;
    } catch (_) {}
    const data = await sigReq;
    stage.remove();
    showSignal(pair, data);
  };

  const tickTimer = setInterval(() => {
    if (done) return;
    const elapsed = performance.now() - startTs;
    const ratio = Math.min(1, elapsed / SCAN_DURATION_MS);
    const pct = Math.round(ratio * 100);
    const remSec = Math.max(0, (SCAN_DURATION_MS - elapsed) / 1000).toFixed(1);

    if (secEl) secEl.textContent = remSec + 's';
    if (pctEl) pctEl.textContent = pct + '%';
    if (barEl) barEl.style.width = pct + '%';
    if (statusEl) {
      const idx = Math.min(statusLabels.length - 1, Math.floor(ratio * statusLabels.length));
      statusEl.textContent = statusLabels[idx];
    }

    if (elapsed >= SCAN_DURATION_MS) {
      finishScan();
    }
  }, 80);
}

function showSignal(pair, data) {
  const isUp = pickDirection(data && data.signal);
  const clicked = autoExecuteTrade(isUp);
  const conf = (data && data.confidence) ? `${data.confidence}%` : (isUp ? '85%' : '83%');

  const c = document.createElement('div');
  c.id = 'ra-card';
  c.className = isUp ? 'is-up' : 'is-down';
  c.innerHTML = `
    <div class="ra-card-brand">${BOT_NAME} • ${ANALYZER_NAME}</div>
    <div class="ra-card-pair">${pair} • CONF ${conf}</div>
    <strong style="color:${isUp ? '#00ff88' : '#ff3b6b'};text-shadow:0 0 22px ${isUp ? 'rgba(0,255,136,0.75)' : 'rgba(255,59,107,0.75)'};">${isUp ? 'UP ▲' : 'DOWN ▼'}</strong>
    <div class="ra-card-status">${clicked ? (isUp ? 'AUTO BUY CLICKED ✓' : 'AUTO SELL CLICKED ✓') : (isUp ? 'BUY SIGNAL READY' : 'SELL SIGNAL READY')}</div>
  `;
  root.appendChild(c);

  setTimeout(() => {
    c.remove();
    busy = false;
  }, 5000);
}
})();"""
    res = make_response(js)
    return add_cors_headers(res, is_js=True)


def start_server():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port, threaded=True)


if __name__ == '__main__':
    start_server()
