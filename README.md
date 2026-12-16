# PJ15｜Obsidian 韌體除錯知識庫

同樣是 DMA 長度錯誤，8192 bytes 被拒絕與 8193 bytes 被截短，修法有什麼不同？這個範例把歷史 Bug 整理成可以在 Obsidian 閱讀、連結及檢索的 Markdown。工程師確認內容後，Python 才把該版本加入本機索引。

## 一分鐘試用

在專案根目錄使用 Python 3.10 以上版本。離線模式只用標準函式庫，不需要金鑰、Obsidian 或資料庫服務。

~~~bash
python main.py ask "NAND 寫入提早逾時"
python main.py ask "DMA 8192"
python -m unittest -v
~~~

第一題會找到 [BUG-013](vault/cases/BUG-013.md)。1250 微秒除以 20 得到 62.5 格，若只等 62 格便會提早 10 微秒逾時。第二題可回看 [BUG-011](vault/cases/BUG-011.md) 的邊界條件。

想看知識關聯圖，在 Obsidian 選「開啟資料夾為儲存庫」，選取本專案的 **vault** 資料夾，從 [Home](vault/Home.md) 進入，點擊 DMA 或 NAND。新增的案例透過雙方括號指向主題，可從主題的反向連結查看。

## 示範一次知識更新

1. 執行以下指令建立草稿，再搜尋案例中的特殊輸入值。此時查不到新案例。
   
   ~~~bash
   python main.py draft examples/incident.json
   python main.py ask "2147483647"
   ~~~

2. 在 Obsidian 中檢查 vault/cases/BUG-015.md，與 examples/incident.json 核對。若要調整，請先儲存。執行下面的審核指令，輸入姓名並鍵入 APPROVE。留空可取消。

   ~~~bash
   python main.py review BUG-015
   python main.py ask "2147483647"
   ~~~

3. 現在應找到 BUG-015。這次的問題是超限資料遭截短，必須整筆拒絕。若重新編輯已核准的筆記，檢索會立即排除變更版本，直到再次核准。

同一編號不會覆寫。新增案例請複製 JSON、換成未用過的 BUG 編號並選 DMA 或 NAND。從 Git 更新審核紀錄後可執行 `python main.py reindex` 重建索引。

## 選用地端模型

已有相容 Chat Completions 的本機服務時，把 MODEL_ID 換成已載入的模型。以下產生草稿的命令與離線版擇一執行，範例編號相同。

~~~bash
python main.py draft examples/incident.json --model MODEL_ID
python main.py ask "NAND 寫入提早逾時怎麼辦" --model MODEL_ID
~~~

draft 將輸入 JSON 送給模型，請它分析症狀、原因、修正與驗證，另可在 JSON 加上 log。ask 將問題及最多三篇命中的已審核筆記送給模型，附上檢索來源。預設端點為 http://127.0.0.1:11434/v1/chat/completions 。使用機密文件前，先確認服務實際的資料處理方式。回答仍需人工核對。

## 設計取捨

- **知識與檢索分離**。Markdown 是原始資料。SQLite 儲存正規化的稀疏詞頻向量，英文與數字按詞切分，中文用相鄰雙字。查詢用餘弦相似度，門檻 0.08，適合小型示範。沒有使用語意嵌入模型或 Qdrant，同義詞可能漏查。
- **審核綁定內容**。reviews.json 保存審核人與 SHA-256。內附兩篇為模擬核准案例。此機制用來發現內容變動，無法驗證身分，也不限制 Obsidian 讀取草稿。團隊使用時可將審核檔納入受保護的 Git 審查流程。
- **離線可重現**。離線 draft 套用模板，ask 回傳原文與來源。只有指定模型才會呼叫 AI。測試以替身模擬模型，案例為合成主機端情境，沒有實際晶片驗證。
