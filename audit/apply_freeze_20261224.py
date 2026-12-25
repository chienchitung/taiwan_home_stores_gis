# -*- coding: utf-8 -*-
"""資料凍結於 2026-12-24：2026-11-01 ～ 12-24 的開關店與狀態變更（2026-12-25 查核）。

比對來源：特力屋／HOLA 官方 POS API、全聯與大全聯官方 API（無異動）、IKEA／宜得利／MR. LIVING 官網門市頁、無印良品官方新聞、
宜得利官網沿革、萬家福／樂家康（官網 403，改以新聞、商工登記與 Google 地圖查核）、百貨與量販（維基百科、新聞，無異動）。
- 新增：IKEA 台南店（2026-12-01）、宜得利 DECO HOME 桃園統領店（2026-11-06）、宜得利 ISS 萬家福樹林店（2026-10，上次凍結漏收）、
  無印良品光華時尚廣場門市（2026-11-19）、特力屋樹林樹新店（社區店，開幕日查無）、MR. LIVING 桃園青埔門市（開幕日查無；官網註解寫
  11/21 起試營運、未載年份）。
- 狀態：特力屋士林店 2026-12-01 恢復營業；無印良品屏東門市 2026-11-09 起改裝暫停營業（預計 2027-01-08 重新開幕）；
  樂家康三峽光明店、三民建工店：商工登記分公司已廢止、Google 地圖標示已歇業，結束日期查無。
- 使用者決定：HOLA 台北士林店 12/24 仍屬試營運，維持暫停營業；宜得利 ISS 萬家福斗六店（2026-11）比照其他 ISS 店另計；
  詩肯台中廣三SOGO店、斗六萬家福店官網已下架，改列已結束營業（結束日期查無）。
可重複執行；需在各 sync 腳本與 apply_freeze_20261031.py 之後、apply_verified_opened_dates.py 之前執行（本腳本同步更新
store_opened_dates_verified.json）。
"""
import csv
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / "data"
MAIN_JSON = DATA_DIR / "taiwan_home_stores_status.json"
MAIN_CSV = DATA_DIR / "taiwan_home_stores_status.csv"
VERIFIED_JSON = BASE_DIR / "store_opened_dates_verified.json"
GCIS_API = "https://data.gcis.nat.gov.tw/od/data/api/FDB8D2C8-573D-4276-BFA4-8D3925ABE1CB"
NITORI_HISTORY = "https://www.nitori.com.tw/about/history"
CLOSED = "歷史變動（已熄燈/遷址）"


def store(brand, name, region, city, district, address, clean, lat, lng, fmt, channel, store_type, opened, source, note,
          coord, url=""):
    full = f"{brand} {name}" if brand != "MR. LIVING 居家先生" else f"MR. LIVING {name}"
    return {
        "brand": brand, "store_name": full, "store_type": store_type, "region": region, "city": city,
        "address": address, "opened_date": opened, "status": "營業中", "note": note, "district": district,
        "channel_format": channel, "status_category": "現行營運中", "lat": lat, "lng": lng, "geocode_score": 100,
        "clean_address": clean, "clean_name": full, "clean_query": f"{full} {clean}",
        "is_co_location": fmt != "大型獨棟／街邊門市", "source_url": url or source, "coordinate_source": coord,
        "verification_status": "官方門市清單或官方新聞；Google 地圖地點與國土測繪中心行政區已核對（2026-12-25）",
        "store_format": fmt, "opened_date_source": source if opened else "", "opened_date_basis": "新聞／官方" if opened else "",
    }


ADD = [
    store("IKEA", "台南店", "南部", "台南市", "東區", "台南市東區中華東路一段358號B1（南紡購物中心 A2館）", "台南市東區中華東路一段358號",
          22.9908844, 120.2328816, "百貨／購物中心門市", "百貨商場 / 購物中心", "購物中心店", "2026-12-01",
          "https://www.ctee.com.tw/news/20261206700011-430503", "南紡購物中心 A2館 B1，約 400 坪",
          "Google 地圖「IKEA 台南店」地點座標（2026-12-25）", "https://www.ikea.com.tw/zh/store/tainan/info"),
    store("宜得利", "DECO HOME桃園統領店", "北部", "桃園市", "桃園區", "桃園市桃園區中正路61號4F（統領廣場）", "桃園市桃園區中正路61號",
          24.9910614, 121.312373, "子品牌門市", "百貨商場 / 購物中心", "DECO HOME概念店", "2026-11-06",
          "https://www.nitori.com.tw/news", "官方公告 11/06 開幕；已列入官方門市查詢",
          "Google 地圖「DECO HOME 桃園統領店」地點座標（2026-12-25）"),
    store("宜得利", "ISS萬家福樹林店", "北部", "新北市", "樹林區", "新北市樹林區大安路118號（萬家福樹林店內）", "新北市樹林區大安路118號",
          24.9973153, 121.4214215, "量販店中店", "量販店中店 / 超市複合", "量販店中店", "2026-10", NITORI_HISTORY,
          "ISS 店中店；宜得利官網沿革記載 2026 年 10 月開幕（僅年月），門市查詢頁未列；2026-10-31 凍結時漏收",
          "門牌地址座標（店中店無獨立 Google 地點）"),
    store("無印良品", "光華時尚廣場門市", "中部", "台中市", "沙鹿區", "台中市沙鹿區光華路308號1F（光華時尚廣場）", "台中市沙鹿區光華路308號",
          24.2412047, 120.5651064, "百貨／購物中心門市", "百貨商場 / 購物中心", "購物中心店", "2026-11-19",
          "https://www.muji.tw/muji-journal/news/news/261120.html", "官方新聞：2026-11-19 開幕，全台第 77 店",
          "Google 地圖「無印良品 光華時尚廣場門市」地點座標（2026-12-25）"),
    store("特力屋", "樹林樹新店(社區店)", "北部", "新北市", "樹林區", "新北市樹林區樹新路40-6號4樓（秀泰生活樹林店）", "新北市樹林區樹新路40-6號",
          24.9954547, 121.4284421, "都會／社區門市", "", "", "", "https://cdn.trplus.com.tw/rest/v2/trplus/pos/search",
          "2026-12-25 官方門市清單新增；開幕日期查無", "門牌地址座標（2026-12-25）"),
    store("MR. LIVING 居家先生", "桃園青埔門市", "北部", "桃園市", "中壢區", "桃園市中壢區高鐵南路二段335、337號2樓", "桃園市中壢區高鐵南路二段335號",
          25.0016768, 121.2039331, "店型待確認", "店型待確認", "", "", "https://www.mrliving.com.tw/store-locations",
          "官網門市頁新增；頁面註解寫「11/21(六)起試營運」但未載年份，正式開幕日查無；所在建物未查證，店型待確認",
          "Google 地圖「MR. LIVING 桃園店」地點座標（2026-12-25）"),
    store("宜得利", "ISS萬家福斗六店", "中部", "雲林縣", "斗六市", "雲林縣斗六市雲林路二段297號（萬家福斗六店內）", "雲林縣斗六市雲林路二段297號",
          23.7015231, 120.5304848, "量販店中店", "量販店中店 / 超市複合", "量販店中店", "2026-11", NITORI_HISTORY,
          "ISS 店中店；宜得利官網沿革記載 2026 年 11 月開幕（僅年月），門市查詢頁未列；與宜得利雲林斗六萬家福店同址，"
          "比照桂林、重慶 ISS 店另計一間（使用者決定）",
          "門牌地址座標（店中店無獨立 Google 地點）"),
]

# (品牌, 店名): 要更新的欄位；"_note" 附加在備註後
FIXES = {
    ("特力屋", "特力屋 士林店"): {"status": "營業中", "status_category": "現行營運中",
                                 "_note": "2026-12-01 改裝完成恢復營業（三立新聞、NOWnews）"},
    ("無印良品", "無印良品 屏東太平洋門市"): {
        "status": "暫停營業", "status_category": "暫停營業",
        "_note": "官方公告 2026-11-09 起改裝暫停營業（11/14～12/06 於 6F 設臨時店），預計 2027-01-08 重新開幕"},
    ("HOLA", "HOLA 台北士林店"): {
        "_note": "2026-12-19 起試營運、2026-12-25 正式重新開幕（三立新聞）；凍結日 12/24 仍屬試營運，維持暫停營業；官方地址現為 B2"},
    ("詩肯", "詩肯 台中廣三SOGO店"): {
        "status": "已結束營業", "status_category": CLOSED, "closed_date": "", "closed_date_source": "https://www.scanteak.com.tw/our-stores/",
        "_note": "2026-12-25 詩肯柚木官網門市清單已下架，查無結束日期與原因，改列已結束營業（使用者決定）"},
    ("詩肯", "詩肯 斗六萬家福店"): {
        "status": "已結束營業", "status_category": CLOSED, "closed_date": "", "closed_date_source": "https://www.scanteak.com.tw/our-stores/",
        "_note": "2026-12-25 詩肯柚木官網門市清單已下架，查無結束日期與原因，改列已結束營業（使用者決定）"},
    ("樂家康", "樂家康 三峽光明店"): {
        "status": "已結束營業", "status_category": CLOSED, "closed_date": "", "closed_date_source": GCIS_API,
        "_note": "商工登記統康光明分公司已廢止、Google 地圖標示已歇業（2026-12-25）；官網 403 無法核對，查無熄燈報導，結束日期不列"},
    ("樂家康", "樂家康 三民建工店"): {
        "status": "已結束營業", "status_category": CLOSED, "closed_date": "", "closed_date_source": GCIS_API,
        "_note": "商工登記康達盛通三民建工分公司已廢止、Google 地圖標示已歇業（2026-12-25）；官網 403 無法核對，查無熄燈報導，結束日期不列"},
}


def main():
    stores = json.loads(MAIN_JSON.read_text(encoding="utf-8"))
    for st in stores:
        fix = FIXES.get((st["brand"], st["store_name"]))
        if not fix:
            continue
        fix = dict(fix)
        note = fix.pop("_note", "")
        if note and note not in (st.get("note") or ""):
            st["note"] = (st["note"] + "；" if st.get("note") else "") + note
        st.update(fix)
    have = {(st["brand"], st["store_name"]): st for st in stores}
    next_n = max(int(st.get("n") or 0) for st in stores) + 1
    for a in ADD:
        existing = have.get((a["brand"], a["store_name"]))
        if existing:  # 重跑時以本檔內容更新欄位，沿用原本的 n
            existing.update(a)
        else:
            stores.append({**a, "n": next_n})
            next_n += 1
    MAIN_JSON.write_text(json.dumps(stores, ensure_ascii=False, indent=2), encoding="utf-8")
    fields = list(dict.fromkeys(k for row in stores for k in row))
    with open(MAIN_CSV, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(stores)

    raw = VERIFIED_JSON.read_text(encoding="utf-8")
    verified = json.loads(raw)
    have_v = {(v["brand"], v["store_name"]) for v in verified}
    for a in ADD:
        if a["opened_date"] and (a["brand"], a["store_name"]) not in have_v:
            verified.append({"brand": a["brand"], "store_name": a["store_name"], "date": a["opened_date"],
                             "year": int(a["opened_date"][:4]), "confidence": "confirmed",
                             "sources": [a["opened_date_source"]], "evidence": a["note"]})
    VERIFIED_JSON.write_text(json.dumps(verified, ensure_ascii=False, indent=2) + ("\n" if raw.endswith("\n") else ""),
                             encoding="utf-8")
    print(f"freeze 2026-12-24: added {len(ADD)}, fixes {len(FIXES)}")


if __name__ == "__main__":
    main()
