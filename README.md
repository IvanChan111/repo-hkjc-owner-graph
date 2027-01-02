# 香港賽馬馬主關係圖譜（原型）

用 SQLite 節點＋邊模型儲存馬主／團體／家庭陣營關係，支援每個賽日嘅
同主馬三層掃描（直接同主／團體主理人／家庭關係）同「同主／同系近30日贏馬提示」。
2026-12-25 建立。

## 檔案
- `owner_graph.db` — 圖譜資料庫（由 `seed.py` 生成）
- `seed.py` — 種子資料：已知八大陣營（錶、開心、正本、老撾、精算、包裝、美麗、先生），
  加每次賽日自動更新入嘅全日出賽馬連後備同馬主（2026-12-25起：26/12沙田165匹），
  同賽後補入嘅頭馬紀錄
- `query.py` — 查詢示範（26/12/2026 沙田節錄名單）
- `generate_graph.py` — 由資料庫生成互動關係圖 `graph.html`（圓圈＝節點、線＝邊；
  圓圈位置唔儲存，開頁時用力導向佈局即時計；可按陣營篩選、拖動、縮放、撳節點睇關係）
- `owner_graph_colab.ipynb` — Colab 筆記本（clone → seed → query）
- `winning_rating_scan.py` — 贏馬評分提示掃描：掃全日出賽馬，比較今場評分同
  上次贏馬／入位評分，分第一層（剛跌返落贏馬評分）、第二層（已低過＋上仗接近）、
  補充層（剛跌穿入位評分＋上仗接近）。用法：
  `python3 winning_rating_scan.py 2026/12/26 ST 11`（日期、場地、場數）
- `rating_backtest.py` — 回測上面訊號（預設2026年12月七個賽日）：
  讀賽果頁同往績頁，用賽前資料分類再對返名次。2026-12-25回測764匹：
  淨低過入位評分太闊（318匹，勝出7.9%）；剛跌穿入位評分＋上仗接近
  19匹3勝5入位，樣本細，只作補充。

## Schema
- `nodes(id, type, name, notes)`：type = `person` 個人馬主、`syndicate` 團體、
  `horse` 馬匹、`camp` 陣營（如錶系）、`trainer` 練馬師（預留部署分析）
- `edges(src_id, dst_id, relation, verified, source, note)`：relation =
  `owns` 擁有、`member_of` 團體成員、`manages` 經理人／主理人、
  `spouse` 配偶、`parent_of` 父母、`sibling` 兄妹、`belongs_to_camp` 屬陣營。
  `verified=0` 係未核實關係（只有命名相似等），查詢會標明【未核實】，唔當事實。
  `source` 寫明邊度核實、幾時。
- `wins(horse_name, date, venue, race_no)`：頭馬紀錄，近30日查詢用。

## 點跑
```bash
python3 seed.py            # 重建資料庫（會覆寫 owner_graph.db）
python3 query.py           # 跑示範查詢
python3 generate_graph.py  # 生成互動關係圖 graph.html，用瀏覽器開
```
`query.py` 核心函數：
- `group_runners(runners)`：俾出賽名單 `[{race,no,name,owner}]`，回三層分組
- `camp_wins_30d(horse_name, owner_name, race_date)`：行圖譜搵同陣營馬，
  查賽日前30日內（不含賽日）有冇其他馬贏過；自己贏唔計

## 點加新陣營
喺 `seed.py` 照現有格式加：建 camp 節點 → person/syndicate 節點並連
`belongs_to_camp` → 家庭邊（spouse/parent_of/sibling）或 `manages` 邊 →
馬匹 `owns`＋`belongs_to_camp` 邊。每條邊寫 `source`；未核實就 `verified=0`
加 `note` 講明欠缺咩。加完重跑 `seed.py`。

## 限制
- 馬會只公佈馬主名，團體成員／經理人／家庭關係要靠馬經報道人手核實，
  圖譜完整程度取決於累積咗幾多已核實邊；未入圖譜嘅陣營查唔到，唔代表冇關係。
- `wins` 表截至2027-01-02有111場頭馬（2026-11-29至2027-01-01十一個賽日全日頭馬，
  由馬會賽果頁逐個賽日補入）；之後每個賽日後將全日頭馬入表，
  令近30日查詢保持完整。圖譜另已入2026-12-26、12-29同2027-01-01
  三個賽日全日出賽馬連後備同馬主（1,159個節點、822條邊，2027-01-01；
  2027-01-01另核實美麗系郭浩泉一家，「美麗星晨」「爆出美麗」「美麗力量」
  同屬美麗系，來源星島2026-12-31）。
- 馬匹轉主／退役未處理；`owns` 邊暫時係「已知擁有」而非時點紀錄。
- 同名馬主／團體靠名稱配對，正式版應加馬會馬主編號避免撞名。
