"""
选股战法筛选器 - 纯 Python 标准库后端
无需任何第三方依赖，直接运行：

    python main.py

默认监听 http://localhost:8000
"""

import json
import math
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse

# ============================================================
# 股票数据库
# ============================================================
STOCKS = [
    {"code":"600519","name":"贵州茅台","industry":"白酒","sector":"消费","price":1680,"change":1.2,"ma5":1658,"ma10":1645,"ma20":1622,"ma60":1590,"volume":85000,"avg_vol":78000,"pe":28,"pb":9.5,"roe":32.1,"revenue_growth":18.5,"profit_growth":22.3,"rsi":62,"macd_signal":"gold","limit_count":0,"north_flow":12.5,"major_net":8.2,"chip_conc":78,"pe_pct":35,"announced":"","market_cap":21100},
    {"code":"000858","name":"五粮液","industry":"白酒","sector":"消费","price":142,"change":2.8,"ma5":139,"ma10":136,"ma20":132,"ma60":125,"volume":186000,"avg_vol":155000,"pe":22,"pb":6.8,"roe":28.4,"revenue_growth":15.2,"profit_growth":19.6,"rsi":68,"macd_signal":"gold","limit_count":0,"north_flow":6.3,"major_net":5.1,"chip_conc":72,"pe_pct":28,"announced":"","market_cap":5520},
    {"code":"002594","name":"比亚迪","industry":"新能源车","sector":"科技","price":265,"change":3.6,"ma5":258,"ma10":251,"ma20":242,"ma60":220,"volume":520000,"avg_vol":380000,"pe":35,"pb":4.2,"roe":18.6,"revenue_growth":42.8,"profit_growth":55.1,"rsi":71,"macd_signal":"gold","limit_count":2,"north_flow":18.7,"major_net":14.2,"chip_conc":65,"pe_pct":48,"announced":"","market_cap":7720},
    {"code":"300750","name":"宁德时代","industry":"锂电池","sector":"科技","price":198,"change":4.8,"ma5":191,"ma10":184,"ma20":178,"ma60":162,"volume":682000,"avg_vol":490000,"pe":28,"pb":3.8,"roe":22.1,"revenue_growth":38.4,"profit_growth":46.2,"rsi":74,"macd_signal":"gold","limit_count":3,"north_flow":22.4,"major_net":19.8,"chip_conc":58,"pe_pct":42,"announced":"业绩预增","market_cap":4620},
    {"code":"601318","name":"中国平安","industry":"保险","sector":"金融","price":46.5,"change":-0.8,"ma5":47.2,"ma10":47.8,"ma20":48.1,"ma60":49.2,"volume":295000,"avg_vol":320000,"pe":8,"pb":0.9,"roe":14.2,"revenue_growth":8.6,"profit_growth":10.2,"rsi":38,"macd_signal":"dead","limit_count":0,"north_flow":-2.1,"major_net":-1.8,"chip_conc":82,"pe_pct":12,"announced":"","market_cap":8480},
    {"code":"600036","name":"招商银行","industry":"银行","sector":"金融","price":36.8,"change":0.5,"ma5":36.5,"ma10":36.2,"ma20":35.8,"ma60":35.1,"volume":428000,"avg_vol":390000,"pe":6,"pb":0.85,"roe":16.8,"revenue_growth":6.4,"profit_growth":8.1,"rsi":52,"macd_signal":"neutral","limit_count":0,"north_flow":3.2,"major_net":2.4,"chip_conc":85,"pe_pct":8,"announced":"","market_cap":9280},
    {"code":"603259","name":"药明康德","industry":"CRO","sector":"医药","price":88,"change":5.2,"ma5":85,"ma10":82,"ma20":78,"ma60":70,"volume":245000,"avg_vol":168000,"pe":45,"pb":8.2,"roe":21.4,"revenue_growth":28.6,"profit_growth":35.2,"rsi":76,"macd_signal":"gold","limit_count":1,"north_flow":8.9,"major_net":7.6,"chip_conc":55,"pe_pct":62,"announced":"","market_cap":1420},
    {"code":"002415","name":"海康威视","industry":"安防","sector":"科技","price":28.4,"change":-1.8,"ma5":29.1,"ma10":29.8,"ma20":30.2,"ma60":31.5,"volume":185000,"avg_vol":210000,"pe":18,"pb":2.8,"roe":23.6,"revenue_growth":12.1,"profit_growth":14.8,"rsi":34,"macd_signal":"dead","limit_count":0,"north_flow":-3.4,"major_net":-2.9,"chip_conc":68,"pe_pct":22,"announced":"","market_cap":2680},
    {"code":"601888","name":"中国中免","industry":"免税","sector":"消费","price":96,"change":2.4,"ma5":94,"ma10":91,"ma20":88,"ma60":80,"volume":128000,"avg_vol":105000,"pe":32,"pb":5.1,"roe":19.8,"revenue_growth":24.5,"profit_growth":30.1,"rsi":65,"macd_signal":"gold","limit_count":0,"north_flow":5.6,"major_net":4.8,"chip_conc":70,"pe_pct":38,"announced":"","market_cap":1940},
    {"code":"688111","name":"金山办公","industry":"软件","sector":"科技","price":168,"change":6.8,"ma5":160,"ma10":152,"ma20":145,"ma60":130,"volume":98000,"avg_vol":62000,"pe":68,"pb":12.4,"roe":18.2,"revenue_growth":32.1,"profit_growth":40.5,"rsi":78,"macd_signal":"gold","limit_count":2,"north_flow":4.2,"major_net":3.8,"chip_conc":48,"pe_pct":72,"announced":"","market_cap":820},
    {"code":"002027","name":"分众传媒","industry":"广告","sector":"传媒","price":6.8,"change":-3.2,"ma5":7.1,"ma10":7.4,"ma20":7.8,"ma60":8.2,"volume":880000,"avg_vol":650000,"pe":12,"pb":2.2,"roe":15.6,"revenue_growth":5.2,"profit_growth":6.8,"rsi":28,"macd_signal":"dead","limit_count":0,"north_flow":-1.2,"major_net":-0.8,"chip_conc":88,"pe_pct":15,"announced":"","market_cap":980},
    {"code":"300896","name":"爱美客","industry":"医美","sector":"医药","price":288,"change":7.5,"ma5":272,"ma10":258,"ma20":242,"ma60":210,"volume":32000,"avg_vol":18000,"pe":58,"pb":18.6,"roe":32.4,"revenue_growth":48.2,"profit_growth":62.8,"rsi":82,"macd_signal":"gold","limit_count":4,"north_flow":2.8,"major_net":2.4,"chip_conc":42,"pe_pct":80,"announced":"重组预案","market_cap":460},
    {"code":"600900","name":"长江电力","industry":"电力","sector":"能源","price":22.8,"change":0.4,"ma5":22.6,"ma10":22.4,"ma20":22.1,"ma60":21.8,"volume":350000,"avg_vol":320000,"pe":18,"pb":2.4,"roe":12.8,"revenue_growth":8.2,"profit_growth":9.6,"rsi":54,"macd_signal":"neutral","limit_count":0,"north_flow":1.8,"major_net":1.4,"chip_conc":92,"pe_pct":20,"announced":"增持","market_cap":5020},
    {"code":"601166","name":"兴业银行","industry":"银行","sector":"金融","price":18.2,"change":1.1,"ma5":18.0,"ma10":17.8,"ma20":17.5,"ma60":17.1,"volume":620000,"avg_vol":580000,"pe":5,"pb":0.62,"roe":13.4,"revenue_growth":4.8,"profit_growth":7.2,"rsi":56,"macd_signal":"neutral","limit_count":0,"north_flow":2.2,"major_net":1.6,"chip_conc":88,"pe_pct":6,"announced":"回购","market_cap":3880},
    {"code":"002475","name":"立讯精密","industry":"消费电子","sector":"科技","price":42.8,"change":4.1,"ma5":41.2,"ma10":39.8,"ma20":38.2,"ma60":35.6,"volume":428000,"avg_vol":320000,"pe":24,"pb":4.6,"roe":20.8,"revenue_growth":26.4,"profit_growth":32.1,"rsi":69,"macd_signal":"gold","limit_count":1,"north_flow":7.4,"major_net":6.2,"chip_conc":62,"pe_pct":32,"announced":"","market_cap":3040},
    {"code":"000725","name":"京东方A","industry":"面板","sector":"科技","price":4.2,"change":-2.1,"ma5":4.35,"ma10":4.48,"ma20":4.62,"ma60":4.85,"volume":1850000,"avg_vol":1620000,"pe":14,"pb":0.82,"roe":6.2,"revenue_growth":3.2,"profit_growth":5.1,"rsi":32,"macd_signal":"dead","limit_count":0,"north_flow":-0.8,"major_net":-0.6,"chip_conc":72,"pe_pct":16,"announced":"","market_cap":3960},
    {"code":"601012","name":"隆基绿能","industry":"光伏","sector":"能源","price":28.6,"change":3.8,"ma5":27.8,"ma10":26.9,"ma20":25.8,"ma60":23.4,"volume":625000,"avg_vol":480000,"pe":16,"pb":2.1,"roe":18.4,"revenue_growth":22.6,"profit_growth":28.4,"rsi":66,"macd_signal":"gold","limit_count":1,"north_flow":9.8,"major_net":8.2,"chip_conc":60,"pe_pct":22,"announced":"","market_cap":2200},
    {"code":"002142","name":"宁波银行","industry":"银行","sector":"金融","price":24.6,"change":0.8,"ma5":24.4,"ma10":24.1,"ma20":23.8,"ma60":23.2,"volume":288000,"avg_vol":262000,"pe":9,"pb":1.1,"roe":15.6,"revenue_growth":14.2,"profit_growth":18.6,"rsi":58,"macd_signal":"neutral","limit_count":0,"north_flow":2.8,"major_net":2.1,"chip_conc":82,"pe_pct":10,"announced":"","market_cap":1480},
    {"code":"300122","name":"智飞生物","industry":"疫苗","sector":"医药","price":58,"change":-4.6,"ma5":61,"ma10":64,"ma20":67,"ma60":72,"volume":145000,"avg_vol":112000,"pe":22,"pb":4.8,"roe":24.2,"revenue_growth":-8.2,"profit_growth":-12.4,"rsi":24,"macd_signal":"dead","limit_count":0,"north_flow":-4.2,"major_net":-3.6,"chip_conc":55,"pe_pct":28,"announced":"","market_cap":820},
    {"code":"603288","name":"海天味业","industry":"调味品","sector":"消费","price":42,"change":1.6,"ma5":41.5,"ma10":40.8,"ma20":40.2,"ma60":38.8,"volume":95000,"avg_vol":88000,"pe":28,"pb":8.6,"roe":26.8,"revenue_growth":12.4,"profit_growth":15.6,"rsi":60,"macd_signal":"gold","limit_count":0,"north_flow":3.6,"major_net":2.8,"chip_conc":76,"pe_pct":34,"announced":"增持","market_cap":2380},
    {"code":"600276","name":"恒瑞医药","industry":"创新药","sector":"医药","price":46,"change":2.1,"ma5":44.8,"ma10":43.5,"ma20":42,"ma60":39,"volume":320000,"avg_vol":265000,"pe":52,"pb":6.4,"roe":16.2,"revenue_growth":18.8,"profit_growth":24.6,"rsi":63,"macd_signal":"gold","limit_count":0,"north_flow":6.2,"major_net":5.0,"chip_conc":60,"pe_pct":55,"announced":"","market_cap":2940},
    {"code":"002304","name":"洋河股份","industry":"白酒","sector":"消费","price":118,"change":1.8,"ma5":116,"ma10":113,"ma20":110,"ma60":104,"volume":76000,"avg_vol":68000,"pe":20,"pb":4.8,"roe":22.6,"revenue_growth":10.4,"profit_growth":13.2,"rsi":58,"macd_signal":"gold","limit_count":0,"north_flow":3.4,"major_net":2.6,"chip_conc":74,"pe_pct":25,"announced":"","market_cap":1780},
    {"code":"300760","name":"迈瑞医疗","industry":"医疗器械","sector":"医药","price":268,"change":3.4,"ma5":261,"ma10":254,"ma20":246,"ma60":228,"volume":88000,"avg_vol":72000,"pe":38,"pb":9.2,"roe":28.6,"revenue_growth":22.4,"profit_growth":28.8,"rsi":70,"macd_signal":"gold","limit_count":1,"north_flow":7.8,"major_net":6.4,"chip_conc":56,"pe_pct":46,"announced":"","market_cap":3220},
    {"code":"600887","name":"伊利股份","industry":"乳制品","sector":"消费","price":28.8,"change":0.7,"ma5":28.5,"ma10":28.1,"ma20":27.6,"ma60":26.8,"volume":285000,"avg_vol":260000,"pe":16,"pb":3.2,"roe":24.8,"revenue_growth":9.8,"profit_growth":12.4,"rsi":55,"macd_signal":"neutral","limit_count":0,"north_flow":2.6,"major_net":2.0,"chip_conc":78,"pe_pct":18,"announced":"","market_cap":2340},
    {"code":"601899","name":"紫金矿业","industry":"黄金","sector":"能源","price":14.8,"change":2.6,"ma5":14.4,"ma10":14.0,"ma20":13.5,"ma60":12.8,"volume":1250000,"avg_vol":980000,"pe":15,"pb":2.8,"roe":20.4,"revenue_growth":16.2,"profit_growth":22.8,"rsi":65,"macd_signal":"gold","limit_count":0,"north_flow":5.4,"major_net":4.6,"chip_conc":65,"pe_pct":24,"announced":"","market_cap":2260},
]

# ============================================================
# 评分引擎
# ============================================================
def compute_score(s, p):
    vr       = s["volume"] / s["avg_vol"] if s["avg_vol"] > 0 else 1.0
    strategy = p.get("strategy", "trend")

    def in_range(val, k):
        mn = p.get(f"{k}_min")
        mx = p.get(f"{k}_max")
        if mn is not None:
            try:
                if val < float(mn): return False
            except: pass
        if mx is not None:
            try:
                if val > float(mx): return False
            except: pass
        return True

    def fv(key, default=None):
        v = p.get(key)
        if v is None: return default
        try: return float(v)
        except: return default

    if strategy == "trend":
        ma_full  = s["ma5"]>s["ma10"]>s["ma20"]>s["ma60"]
        ma_short = s["ma5"]>s["ma10"]
        ma_med   = s["ma10"]>s["ma20"]>s["ma60"]
        sys    = p.get("ma_system","all")
        macd_f = p.get("macd_signal","gold")
        if macd_f=="gold" and s["macd_signal"]!="gold": return -1
        if macd_f=="both" and s["macd_signal"]=="dead":  return -1
        if sys=="all"    and not ma_full:  return -1
        if sys=="short"  and not ma_short: return -1
        if sys=="medium" and not ma_med:   return -1
        if not in_range(s["change"],"change"): return -1
        if not in_range(s["rsi"],"rsi"):       return -1
        sc = 0
        if ma_full: sc += 40
        if s["macd_signal"]=="gold": sc += 25
        if s["change"]>0: sc += 10
        if 50<=s["rsi"]<=70: sc += 15
        sc += min(vr*10, 10)
        return sc

    elif strategy == "breakout":
        if not in_range(vr,"vol_ratio"):        return -1
        if not in_range(s["change"],"change"):  return -1
        if s["limit_count"] < int(fv("min_limit",0)): return -1
        sect = p.get("sector","any")
        if sect and sect!="any" and s["sector"]!=sect: return -1
        sc = min(vr*12,36)+min(s["change"]*4,32)+s["limit_count"]*8
        if s["macd_signal"]=="gold": sc += 12
        return min(sc,99)

    elif strategy == "pattern":
        if not in_range(s["change"],"change"): return -1
        if not in_range(s["rsi"],"rsi"):       return -1
        sc = 0
        if s["price"]>s["ma60"] and (s["price"]/s["ma60"]-1)*100<20: sc += 30
        if s["macd_signal"]=="gold":  sc += 25
        if s["volume"]>s["avg_vol"]*1.2: sc += 20
        sc += min(max(0,s["rsi"]-40),25)
        return sc

    elif strategy == "volume":
        if not in_range(vr,"vol_ratio"):        return -1
        if not in_range(s["change"],"change"):  return -1
        vp     = p.get("vp_type","any")
        up_vol = vr>1.2; up_px = s["change"]>0
        if vp=="vol_up_price_up"   and not(up_vol and up_px):     return -1
        if vp=="vol_down_price_up" and not(not up_vol and up_px): return -1
        if vp=="vol_down_pullback" and not(not up_vol and s["change"]<0): return -1
        sc = 50
        if up_vol and up_px: sc += 30
        elif not up_vol and up_px: sc += 20
        sc += min(vr*8,20)
        return min(sc,99)

    elif strategy == "momentum":
        if s["change"] < fv("change_min",0):  return -1
        if s["rsi"]    < fv("rsi_min",   55): return -1
        sect = p.get("sector","any")
        if sect and sect!="any" and s["sector"]!=sect: return -1
        sc = min(s["change"]*5,35)+min((s["rsi"]-50)*1.2,24)+s["limit_count"]*8
        if s["north_flow"]>5:        sc += 15
        if s["macd_signal"]=="gold": sc += 12
        return min(sc,99)

    elif strategy == "value":
        if not in_range(s["pe"],"pe"): return -1
        if not in_range(s["pb"],"pb"): return -1
        if s["roe"]    < fv("roe_min",   12): return -1
        if s["pe_pct"] > fv("pe_pct_max",50): return -1
        sc = min((30-s["pe"])*1.5,30)+min((3-s["pb"])*12,24)+min((s["roe"]-10)*1.5,24)
        sc += min((50-s["pe_pct"])*0.4,12)
        if s["chip_conc"]>75: sc += 10
        return min(sc,99)

    elif strategy == "growth":
        if s["revenue_growth"] < fv("rev_growth_min",   20): return -1
        if s["profit_growth"]  < fv("profit_growth_min",25): return -1
        if s["roe"]            < fv("roe_min",           10): return -1
        if not in_range(s["pe"],"pe"): return -1
        sc = min(s["revenue_growth"]*0.8,30)+min(s["profit_growth"]*0.8,36)+min((s["roe"]-10)*1.2,20)
        if s["macd_signal"]=="gold": sc += 10
        return min(sc,99)

    elif strategy == "fund":
        if s["north_flow"] < fv("north_min",3):  return -1
        if s["major_net"]  < fv("major_min",2):  return -1
        if s["chip_conc"]  < fv("chip_min", 60): return -1
        sc = min(s["north_flow"]*2.5,35)+min(s["major_net"]*3,30)+min((s["chip_conc"]-50)*0.8,20)
        if s["macd_signal"]=="gold": sc += 14
        return min(sc,99)

    elif strategy == "event":
        events = p.get("events",["业绩预增","重组预案","增持","回购"])
        if not in_range(s["change"],"change"): return -1
        if not s["announced"] or s["announced"] not in events: return -1
        sc = 50
        if s["announced"]=="重组预案":              sc += 30
        elif s["announced"]=="业绩预增":            sc += 25
        elif s["announced"] in ("增持","回购"):     sc += 15
        if s["macd_signal"]=="gold": sc += 12
        if s["north_flow"]>2:        sc += 8
        return min(sc,99)

    elif strategy == "oversold":
        if s["rsi"]    > fv("rsi_max",  35):  return -1
        if s["change"] < fv("change_min",-15): return -1
        if s["change"] > fv("change_max",-1):  return -1
        if s["roe"]    < fv("roe_min",   12):  return -1
        sc = min((35-s["rsi"])*1.5,35)+min(abs(s["change"])*2.5,25)+min((s["roe"]-10)*2,20)
        if s["pe"]<15: sc += 15
        return min(sc,99)

    elif strategy == "limit":
        if s["limit_count"] < int(fv("min_limit",1)):  return -1
        if vr < fv("vol_ratio_min",1.5):               return -1
        sect = p.get("sector","any")
        if sect and sect!="any" and s["sector"]!=sect: return -1
        sc = s["limit_count"]*20+min(vr*10,30)
        if s["macd_signal"]=="gold": sc += 10
        if s["north_flow"]>3:        sc += 10
        return min(sc,99)

    return -1


def build_signals(s, strategy):
    vr = s["volume"]/s["avg_vol"] if s["avg_vol"]>0 else 1.0
    mb = s["ma5"]>s["ma10"]>s["ma20"]>s["ma60"]
    MAP = {
        "trend":    [{"ok":mb,"text":"均线完整多头排列","value":f"MA5:{s['ma5']} MA20:{s['ma20']}"},{"ok":s["macd_signal"]=="gold","text":"MACD金叉","value":s["macd_signal"]},{"ok":s["change"]>0,"text":"股价上涨","value":f"{s['change']:+.1f}%"},{"ok":50<=s["rsi"]<=70,"text":"RSI健康区间","value":f"RSI:{s['rsi']}"}],
        "breakout": [{"ok":vr>1.5,"text":"放量突破","value":f"量比{vr:.1f}x"},{"ok":s["change"]>3,"text":"大幅上涨","value":f"{s['change']:+.1f}%"},{"ok":s["limit_count"]>0,"text":"涨停连板","value":f"{s['limit_count']}板"},{"ok":s["macd_signal"]=="gold","text":"MACD配合","value":s["macd_signal"]}],
        "pattern":  [{"ok":s["price"]>s["ma60"],"text":"站上60日均线","value":f"+{(s['price']/s['ma60']-1)*100:.1f}%"},{"ok":s["macd_signal"]=="gold","text":"MACD共振","value":s["macd_signal"]},{"ok":s["volume"]>s["avg_vol"]*1.2,"text":"成交量配合","value":f"量比{vr:.1f}x"},{"ok":45<s["rsi"]<70,"text":"RSI健康","value":str(s["rsi"])}],
        "volume":   [{"ok":vr>1.5,"text":"显著放量","value":f"量比{vr:.1f}x"},{"ok":s["change"]>0 and vr>1,"text":"量价齐升","value":f"{s['change']:+.1f}%"},{"ok":s["macd_signal"]=="gold","text":"MACD协同","value":s["macd_signal"]},{"ok":s["north_flow"]>0,"text":"北上净流入","value":f"{s['north_flow']}亿"}],
        "momentum": [{"ok":s["change"]>3,"text":"强势上涨","value":f"{s['change']:+.1f}%"},{"ok":s["rsi"]>60,"text":"强势RSI","value":str(s["rsi"])},{"ok":s["limit_count"]>0,"text":"连板强势","value":f"{s['limit_count']}连板"},{"ok":s["north_flow"]>5,"text":"北上大幅流入","value":f"{s['north_flow']}亿"}],
        "value":    [{"ok":s["pe"]<20,"text":"低市盈率","value":f"PE:{s['pe']}x"},{"ok":s["pb"]<1.5,"text":"低市净率","value":f"PB:{s['pb']}x"},{"ok":s["roe"]>15,"text":"高ROE","value":f"{s['roe']}%"},{"ok":s["pe_pct"]<30,"text":"估值历史低位","value":f"历史{s['pe_pct']}%分位"}],
        "growth":   [{"ok":s["revenue_growth"]>20,"text":"营收高速增长","value":f"{s['revenue_growth']:+.1f}%"},{"ok":s["profit_growth"]>25,"text":"利润爆发增长","value":f"{s['profit_growth']:+.1f}%"},{"ok":s["roe"]>18,"text":"高质量ROE","value":f"{s['roe']}%"},{"ok":s["macd_signal"]=="gold","text":"技术趋势向好","value":"金叉"}],
        "fund":     [{"ok":s["north_flow"]>5,"text":"北上资金重点流入","value":f"{s['north_flow']}亿"},{"ok":s["major_net"]>5,"text":"主力大幅净买入","value":f"{s['major_net']}亿"},{"ok":s["chip_conc"]>70,"text":"筹码高度集中","value":f"{s['chip_conc']}%"},{"ok":vr>1.3,"text":"量能配合","value":f"量比{vr:.1f}x"}],
        "event":    [{"ok":bool(s["announced"]),"text":"重大事件公告","value":s["announced"] or "无"},{"ok":s["change"]>0,"text":"事件后股价上涨","value":f"{s['change']:+.1f}%"},{"ok":s["north_flow"]>2,"text":"机构关注","value":f"北上+{s['north_flow']}亿"},{"ok":s["macd_signal"]=="gold","text":"技术形态良好","value":"金叉"}],
        "oversold": [{"ok":s["rsi"]<30,"text":"RSI深度超卖","value":f"RSI:{s['rsi']}"},{"ok":s["change"]<-3,"text":"显著下跌","value":f"{s['change']:.1f}%"},{"ok":s["roe"]>15,"text":"基本面支撑","value":f"ROE:{s['roe']}%"},{"ok":s["pe"]<15,"text":"估值偏低","value":f"PE:{s['pe']}x"}],
        "limit":    [{"ok":s["limit_count"]>0,"text":"涨停连板","value":f"{s['limit_count']}连板"},{"ok":vr>2,"text":"超大成交量","value":f"量比{vr:.1f}x"},{"ok":s["change"]>=9,"text":"接近涨停价","value":f"{s['change']:+.1f}%"},{"ok":s["macd_signal"]=="gold","text":"MACD金叉","value":"确认"}],
    }
    return MAP.get(strategy, [])


# ============================================================
# HTTP Handler
# ============================================================
CORS = {
    "Access-Control-Allow-Origin":  "*",
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
}

class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print(f"  {self.address_string()} {fmt % args}")

    def send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        for k, v in CORS.items(): self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        for k, v in CORS.items(): self.send_header(k, v)
        self.end_headers()

    def do_GET(self):
        path = urlparse(self.path).path.rstrip("/")

        if path in ("", "/"):
            self.send_json({"name":"选股战法筛选器 API","version":"2.0.0","status":"running"})

        elif path == "/api/strategies":
            self.send_json({"strategies":[
                {"key":"trend",    "name":"趋势跟踪","desc":"均线多头排列 + MACD金叉",  "icon":"📈"},
                {"key":"breakout", "name":"突破选股","desc":"放量突破关键阻力位",        "icon":"🚀"},
                {"key":"pattern",  "name":"形态选股","desc":"头肩底·双底·旗形整理",      "icon":"📐"},
                {"key":"volume",   "name":"量价战法","desc":"成交量异动与量价配合",       "icon":"📊"},
                {"key":"momentum", "name":"强势动量","desc":"龙头股与板块轮动",           "icon":"⚡"},
                {"key":"value",    "name":"价值投资","desc":"低估值高质量标的",           "icon":"💎"},
                {"key":"growth",   "name":"成长选股","desc":"高增速成长型公司",           "icon":"🌱"},
                {"key":"fund",     "name":"主力资金","desc":"机构资金持续净流入",         "icon":"💰"},
                {"key":"event",    "name":"事件驱动","desc":"重大事件催化股价",           "icon":"📣"},
                {"key":"oversold", "name":"超跌抄底","desc":"RSI超卖+超跌反弹机会",      "icon":"🔻"},
                {"key":"limit",    "name":"打板战法","desc":"涨停板强势连板追涨",         "icon":"🔥"},
            ]})

        elif path == "/api/stats":
            pos   = sum(1 for s in STOCKS if s["change"]>0)
            neg   = sum(1 for s in STOCKS if s["change"]<0)
            avg   = round(sum(s["change"] for s in STOCKS)/len(STOCKS), 2)
            north = round(sum(s["north_flow"] for s in STOCKS), 1)
            self.send_json({"total_stocks":len(STOCKS),"rising":pos,"falling":neg,"neutral":len(STOCKS)-pos-neg,"avg_change":avg,"north_flow_total":north})

        elif path.startswith("/api/stock/"):
            code  = path.split("/")[-1]
            stock = next((s for s in STOCKS if s["code"]==code), None)
            self.send_json(stock if stock else {"error":"Not found"}, 200 if stock else 404)

        else:
            self.send_json({"error":"Not found"}, 404)

    def do_POST(self):
        path = urlparse(self.path).path.rstrip("/")
        if path != "/api/screen":
            self.send_json({"error":"Not found"}, 404); return

        length = int(self.headers.get("Content-Length", 0))
        try:
            p = json.loads(self.rfile.read(length))
        except Exception:
            self.send_json({"error":"Invalid JSON"}, 400); return

        results = []
        for s in STOCKS:
            score = compute_score(s, p)
            if score < 0: continue
            vr = round(s["volume"]/s["avg_vol"], 2) if s["avg_vol"]>0 else 1.0
            sigs = build_signals(s, p.get("strategy","trend"))
            results.append({**s,"score":round(score,1),"vol_ratio":vr,"signals":sigs,"signal_count":sum(1 for g in sigs if g["ok"])})

        sk = p.get("sort_by","score")
        results.sort(key=lambda x: x.get(sk,0), reverse=not bool(p.get("sort_asc",False)))
        self.send_json({"total":len(results),"strategy":p.get("strategy"),"stocks":results})


# ============================================================
if __name__ == "__main__":
    HOST, PORT = "0.0.0.0", 8000
    server = HTTPServer((HOST, PORT), Handler)
    print("="*50)
    print("  选股战法筛选器 API  v2.0.0")
    print(f"  http://localhost:{PORT}")
    print("  按 Ctrl+C 停止")
    print("="*50)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n  服务已停止")
