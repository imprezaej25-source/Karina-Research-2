#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
公司基本資料庫（供研究報告網站使用）
涵蓋：公司概況、業務分部、TAM、競爭格局、風險、催化劑、同業比較
"""

COMPANY_DB = {
    '2330': {
        'name': '台灣積體電路製造', 'en': 'TSMC', 'shares': 259.3,
        'sector': '半導體製造', 'wacc': 0.10, 'tgr': 0.04,
        'founded': '1987年', 'chairman': '魏哲家（CC Wei）', 'hq': '新竹科學園區',
        'market_cap': '約NT$25兆', 'employees': '約73,000人',
        'business': '全球最大純晶圓代工廠，不自行設計晶片，為Fabless客戶代工生產。涵蓋先進製程（3/5nm）及成熟製程（16nm+），並提供CoWoS先進封裝服務。',
        'segments': [
            {'name':'先進製程（3/5nm）', 'rev_pct':'~55%（E）', 'clients':'Nvidia・Apple・AMD・Qualcomm', 'note':'最高毛利率，AI晶片主力'},
            {'name':'7nm製程', 'rev_pct':'~15%（E）', 'clients':'AMD・MediaTek・多種AI晶片', 'note':'成熟先進節點'},
            {'name':'成熟製程（16nm+）', 'rev_pct':'~30%（E）', 'clients':'IoT・車用・工業', 'note':'穩定現金流'},
        ],
        'tam': [
            {'market':'全球純晶圓代工','size':'US$1,200億+（2026E）','cagr':'15%+','share':'72%','src':'Techi.com 2026/03'},
            {'market':'AI晶片代工（3/5nm）','size':'高速成長','cagr':'30%+','share':'~100%（Nvidia/AMD）','src':'業界估算'},
            {'market':'先進封裝（CoWoS）','size':'爆發成長','cagr':'40%+','share':'市場領導者','src':'業界估算'},
        ],
        'competitors': [
            {'name':'三星電子（Foundry）','share':'~13%','threat':'🟠中','note':'3nm良率問題；高端客戶仍優先選台積電'},
            {'name':'英特爾（Foundry）','share':'~5%','threat':'🟡低（短期）','note':'18A追趕中，仍有差距'},
            {'name':'中芯（SMIC）','share':'~5%','threat':'🟢低','note':'美國制裁限制先進製程'},
        ],
        'risks': [
            {'type':'台海地緣政治','desc':'台海衝突或封鎖','eps_impact':'估值腰斬','prob':'低（但存在）'},
            {'type':'AI CapEx放緩','desc':'雲端廠商縮減AI投資','eps_impact':'-15–25%（E）','prob':'中低'},
            {'type':'客戶集中','desc':'Apple訂單縮減（~25%營收）','eps_impact':'-10–15%（E）','prob':'低'},
            {'type':'出口管制升級','desc':'對中國出口進一步受限','eps_impact':'-5–10%（E）','prob':'中'},
        ],
        'catalysts': [
            {'time':'2026 Q1','event':'Q1財報（4月18日）','impact':'確認EPS達NT$22+','dir':'✅'},
            {'time':'2026 H1','event':'2nm量產出貨','impact':'估值重新定價','dir':'✅'},
            {'time':'2026 H2','event':'Nvidia Rubin晶片量產','impact':'CoWoS新一波需求','dir':'✅'},
            {'time':'2026 H2','event':'美國亞利桑那廠量產','impact':'地緣風險降低','dir':'✅'},
            {'time':'持續','event':'中美地緣政治','impact':'最大下行風險','dir':'⚠️'},
        ],
        'peers': [
            {'name':'台積電 2330','price':'NT$~1,870','fwd_eps':'NT$~90E','fwd_pe':'~20.8x','gm':'59.9%（✅）','src':'工商時報 2026/03/21'},
            {'name':'三星電子','price':'KRW~55,000','fwd_eps':'KRW~3,500E','fwd_pe':'~15.7x','gm':'~35%','src':'Bloomberg估算'},
            {'name':'英特爾 INTC','price':'US$~22','fwd_eps':'虧損','fwd_pe':'N/A','gm':'~40%','src':'公開數據'},
            {'name':'美光 MU','price':'US$~88','fwd_eps':'~US$8.0E','fwd_pe':'~11x（E）','gm':'~74%','src':'Motley Fool估算'},
        ],
        'bull_reasons': [
            {'title':'AI製造業壟斷，72%市佔護城河','detail':'Nvidia/Apple/AMD均高度依賴，短期無替代方案','src':'Techi.com 2026/03/24'},
            {'title':'2nm量產在即，ASP持續提升','detail':'2026年量產，報價顯著高於5nm，毛利率有望突破62%','src':'法說會'},
            {'title':'FCF三年翻倍成長','detail':'FY2023: NT$3,358億 → FY2025: NT$11,306億','src':'FinMind✅'},
            {'title':'2026E EPS達NT$90+，Forward P/E僅~20x','detail':'相較Nvidia 50–60倍，台積電估值明顯偏低','src':'工商時報 2026/03/21'},
        ],
        'bear_reasons': [
            {'title':'台海地緣政治風險','detail':'最大尾部風險，若發生衝突估值可能腰斬','prob':'低，影響極大'},
            {'title':'AI CapEx若放緩','detail':'若美伊戰爭延長導致全球衰退，EPS影響-15–25%','prob':'中低'},
            {'title':'外資大量撤出','detail':'外資持股70%+，地緣風險升溫時賣壓大','prob':'中（短期）'},
        ],
        'target_price': 'NT$2,000–2,200E',
        'rating': '★★★★★ 強力買入',
        'stop_loss': 'NT$1,500（跌破考慮出場）',
        'bull_target': 'NT$2,750E（2nm超預期，EPS NT$110E × 25x）',
        'base_target': 'NT$2,024E（EPS NT$92E × 22x）',
        'bear_target': 'NT$1,260E（EPS NT$70E × 18x）',
    },
    '8046': {
        'name': '南亞電路板', 'en': 'Nan Ya PCB', 'shares': 6.46,
        'sector': 'ABF載板', 'wacc': 0.14, 'tgr': 0.03,
        'founded': '1997年', 'chairman': '鄒明仁', 'hq': '桃園市蘆竹區',
        'market_cap': '約NT$3,819億', 'employees': '約8,000人',
        'business': '全球ABF載板（IC基板）主要供應商之一，南亞塑膠集團成員（台塑集團）。主要產品包含ABF載板、BT載板、HDI PCB及MLB多層板，供應AI/CPU/GPU晶片封裝使用。',
        'segments': [
            {'name':'ABF載板（IC基板）', 'rev_pct':'~50–60%（E）', 'clients':'Intel・AMD・Nvidia・Qualcomm', 'note':'T-glass料源優勢，AI晶片核心需求'},
            {'name':'BT載板', 'rev_pct':'~20–25%（E）', 'clients':'記憶體・一般IC廠', 'note':'穩定，較成熟'},
            {'name':'HDI PCB', 'rev_pct':'~10–15%（E）', 'clients':'消費電子', 'note':'穩定'},
            {'name':'MLB多層板', 'rev_pct':'~5–10%（E）', 'clients':'工業・車用', 'note':'標準化'},
        ],
        'tam': [
            {'market':'全球ABF IC基板','size':'US$200億+（2026E）','cagr':'20%+','share':'~9%（E）','src':'OpenPR/Valuates 2026/03/24'},
            {'market':'AI伺服器ABF載板（高階）','size':'高速成長子市場','cagr':'30%+','share':'料源優勢廠商','src':'豐雲學堂 2026/03'},
        ],
        'competitors': [
            {'name':'欣興 3037（同業）','share':'~16%','threat':'🟠合作>競爭','note':'ABF三雄同受T-glass稀缺利益'},
            {'name':'景碩 3189（同業）','share':'~5–7%','threat':'🟡低','note':'規模較小，高階能力弱'},
            {'name':'Ibiden（日本）','share':'最大廠','threat':'🔴技術標竿','note':'全球ABF最大，台廠具成本優勢'},
        ],
        'risks': [
            {'type':'T-glass提前放量','desc':'2026下半年供給超預期鬆動','eps_impact':'-20–30%（E）','prob':'低'},
            {'type':'景氣週期反轉','desc':'2027–2028年新產能爆發，報價驟降','eps_impact':'-40–60%（E）','prob':'中（2027後）'},
            {'type':'AI CapEx放緩','desc':'美伊戰爭延長，雲端建設延後','eps_impact':'-15–25%（E）','prob':'中低'},
            {'type':'CapEx超支','desc':'擴產超計畫，流動性緊張','eps_impact':'小（E）','prob':'低（台塑集團支持）'},
        ],
        'catalysts': [
            {'time':'2026 Q2（4月底）','event':'2025全年完整財報公告','impact':'確認毛利率改善幅度','dir':'✅'},
            {'time':'2026 H1','event':'ABF報價Q2/Q3走勢','impact':'若季季漲延續，EPS超預期','dir':'✅'},
            {'time':'2026 H2','event':'T-glass料源狀況更新','impact':'短缺延續=正；放量=風險','dir':'⚠️'},
            {'time':'2027 Q1','event':'T-glass供給可能鬆動','impact':'議價能力可能下降','dir':'⚠️'},
        ],
        'peers': [
            {'name':'南電 8046','price':'NT$590','fwd_eps':'NT$8–12E','fwd_pe':'~49–74x（E）','gm':'12.5%（✅Q4）','src':'本報告'},
            {'name':'欣興 3037','price':'NT$~165+','fwd_eps':'NT$11.62E','fwd_pe':'~14x（E）','gm':'—','src':'理財周刊 2026/03/26'},
            {'name':'景碩 3189','price':'NT$~125+','fwd_eps':'NT$9.13E','fwd_pe':'~14x（E）','gm':'—','src':'FTNN 2026/03/22'},
            {'name':'Ibiden（日本）','price':'¥~5,000','fwd_eps':'¥~300E','fwd_pe':'~17x（E）','gm':'~45%','src':'業界估算'},
        ],
        'bull_reasons': [
            {'title':'T-glass稀缺，2026年最強護城河','detail':'短缺至2027Q1以後，南電具料源優勢，報價季季漲','src':'豐雲學堂 2026/03；理財周刊 2026/03/26'},
            {'title':'FCF已確認轉正（FY2025 +13.04億）','detail':'Q4單季FCF+21.18億，業務質量從帳面轉為真實現金流','src':'FinMind✅'},
            {'title':'財務體質極健：無長期借款，負債比24.6%','detail':'長期借款NT$0，流動比3.29x，台塑集團財務保守風格','src':'FinMind✅'},
            {'title':'毛利率距2023高峰29.6%仍有大幅空間','detail':'FY2025 Q4達12.5%，若回升至25%以上，EPS爆發力強','src':'FinMind✅'},
        ],
        'bear_reasons': [
            {'title':'景氣循環本質，2024年幾乎虧損','detail':'FY2024 EPS僅NT$0.31元；歷史上週期反轉快且深','prob':'中（2027年後）'},
            {'title':'2026E EPS無外部共識，估算誤差大','detail':'NT$6–12元為Karina估算，Forward P/E 49–74x已反映高預期','prob':'—'},
            {'title':'T-glass供給若提前放量','detail':'議價能力下降，EPS可能-20–30%（機率低）','prob':'低'},
        ],
        'target_price': 'NT$550–750E',
        'rating': '★★★★☆ 優於大盤',
        'stop_loss': 'NT$450（Q1 EPS若低於NT$1.5元重新評估）',
        'bull_target': 'NT$975E（EPS NT$15E × 65x）',
        'base_target': 'NT$650E（EPS NT$10E × 65x）',
        'bear_target': 'NT$250E（EPS NT$5E × 50x）',
    },
    '2308': {
        'name': '台達電子工業', 'en': 'Delta Electronics', 'shares': 25.97,
        'sector': 'AI電源管理', 'wacc': 0.095, 'tgr': 0.035,
        'founded': '1971年', 'chairman': '鄭平', 'hq': '台北市內湖區',
        'market_cap': '約NT$3.61兆', 'employees': '約80,000人',
        'business': '全球最大交換式電源供應器製造商，近年積極轉型為「AI基礎設施整合方案提供者」，涵蓋AI伺服器電源（PSU）、液冷CDU、HVDC高壓直流、工業自動化及EV充電。',
        'segments': [
            {'name':'電源及零組件（AI電源）','rev_pct':'~50%','clients':'AI伺服器廠・Nvidia供應鏈','note':'AI PSU佔比已達23%，年增60%'},
            {'name':'基礎設施（液冷）','rev_pct':'~33%','clients':'超大型資料中心','note':'液冷佔比從<1%升至9%，加速成長'},
            {'name':'工業自動化','rev_pct':'~10%','clients':'製造業','note':'中國市場溫和回溫'},
            {'name':'交通（EV電源）','rev_pct':'~7%','clients':'車廠','note':'歐美補貼退場，產線轉供AI'},
        ],
        'tam': [
            {'market':'AI伺服器電源市場','size':'爆發成長','cagr':'40%+','share':'~50–60%（E）','src':'業界估算'},
            {'market':'液冷CDU市場','size':'快速成長子市場','cagr':'50%+','share':'市場領導者','src':'業界估算'},
            {'market':'HVDC高壓直流','size':'新興市場','cagr':'60%+','share':'首發廠商','src':'花旗研究'},
        ],
        'competitors': [
            {'name':'Vertiv（VRT）','share':'—','threat':'🟠中高','note':'AI機架電源，美國上市，同樣爆發'},
            {'name':'Eaton（ETN）','share':'—','threat':'🟡低中','note':'高壓直流領域部分重疊'},
            {'name':'Schneider Electric','share':'—','threat':'🟡低中','note':'機房電力管理部分重疊'},
        ],
        'risks': [
            {'type':'AI CapEx放緩','desc':'雲端廠商縮減資料中心建設','eps_impact':'-15–25%（E）','prob':'中低'},
            {'type':'美伊戰爭影響','desc':'油價高漲，能源成本上升','eps_impact':'-10%（E）','prob':'中'},
            {'type':'EV業務持續萎縮','desc':'車用訂單放緩，高CapEx壓力','eps_impact':'-5%（E）','prob':'中'},
        ],
        'catalysts': [
            {'time':'2026 H2','event':'400V HVDC量產出貨','impact':'新一波毛利率提升','dir':'✅'},
            {'time':'2027年','event':'800V HVDC量產','impact':'進入系統級整合商','dir':'✅'},
            {'time':'持續','event':'Nvidia GTC AI算力更新','impact':'每代功率翻倍，ASP持續提升','dir':'✅'},
        ],
        'peers': [
            {'name':'台達電 2308','price':'NT$~1,460','fwd_eps':'NT$35.7E','fwd_pe':'~40.9x','gm':'~30%（FY2025估）','src':'CMoney法人預估'},
            {'name':'Vertiv VRT','price':'US$~100','fwd_eps':'US$6.02E','fwd_pe':'~16.6x','gm':'—','src':'Motley Fool管理層指引'},
            {'name':'Eaton ETN','price':'US$~290','fwd_eps':'US$13E','fwd_pe':'~22x','gm':'~40%','src':'業界估算'},
        ],
        'bull_reasons': [
            {'title':'AI電源王者，50–60%市佔難以取代','detail':'GB200→Rubin功率從33kW→110kW，每代ASP翻倍','src':'花旗研究；優分析 2026/03/18'},
            {'title':'FY2025 EPS NT$23.14（+71%），成長軌道清晰','detail':'法人預估2026E EPS NT$35.7，2027E NT$56.42','src':'CMoney法人；花旗研究'},
            {'title':'毛利率目標40%（2027E），持續擴張','detail':'AI電源毛利率40%+，液冷CDU更高','src':'花旗研究 2026/03/16'},
        ],
        'bear_reasons': [
            {'title':'估值偏高，P/E達37–40倍','detail':'接近歷史高點，任何財報不如預期將引發大幅修正','prob':'中'},
            {'title':'美伊戰爭衝擊AI CapEx節奏','detail':'若雲端廠商延後建設，訂單能見度下降','prob':'中低'},
        ],
        'target_price': 'NT$1,800–2,000E',
        'rating': '★★★★☆ 優於大盤',
        'stop_loss': 'NT$1,200（跌破歷史支撐重新評估）',
        'bull_target': 'NT$2,200E（花旗牛市情境）',
        'base_target': 'NT$1,960E（花旗目標；EPS NT$35.7E × 55x）',
        'bear_target': 'NT$1,000E（EPS NT$28E × 36x）',
    },
}

# 預設資料（未在DB中的股票）
DEFAULT_INFO = {
    'name': '未知公司', 'en': 'Unknown', 'shares': 10.0,
    'sector': '—', 'wacc': 0.12, 'tgr': 0.03,
    'founded': '—', 'chairman': '—', 'hq': '台灣',
    'market_cap': '—', 'employees': '—',
    'business': '請參閱公司官方資料',
    'segments': [], 'tam': [], 'competitors': [],
    'risks': [], 'catalysts': [], 'peers': [],
    'bull_reasons': [], 'bear_reasons': [],
    'target_price': '—（需進一步分析）',
    'rating': '★★★☆☆ 中性',
    'stop_loss': '—',
    'bull_target': '—', 'base_target': '—', 'bear_target': '—',
}

def get_company(sid):
    return COMPANY_DB.get(sid, {**DEFAULT_INFO, 'name': f'股票代號 {sid}', 'en': sid})
