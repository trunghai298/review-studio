# Hướng dẫn làm video review với Claude (cho nhân viên)

Claude tự làm video TikTok 9:16 cho một job trên **bảng Review Jobs** (Google Sheet). Claude:

- đọc trang sản phẩm;
- tạo hình và clip trong **Google Flow** (mẫu Veo 3.1 - Lite);
- ghép video;
- để video, chú thích TikTok và nhật ký câu lệnh vào thư mục Drive của job;
- ghi trên bảng là **Ready for review**.

Bạn chỉ cần điền job lên bảng, gõ một câu cho Claude, rồi xem video.

Kiểu video (cột **Style** trên bảng):
- để trống hoặc `review`: một người dẫn AI (người không có thật) nói 4 câu tiếng Anh, 22-30 giây;
- `pov`: chỉ có tay cầm sản phẩm, không nói, 20-30 giây;
- `unboxing`: mở hộp, cắt nhanh, không nói, 14-20 giây;
- `template`: làm theo một video TikTok mẫu (dán link vào cột Idea / angle, hoặc gõ "make job #N like <link>"): cùng cảnh quay, bối cảnh, độ dài, nhưng là sản phẩm của job.

> Video và chú thích luôn bằng **tiếng Anh**. Ghi chú (Notes) trên bảng có thể viết tiếng Việt.

---

## PHẦN A. CÀI ĐẶT (làm 1 lần trên mỗi máy, khoảng 45 phút)

### Trước khi bắt đầu, cần có
- Một máy **Mac** hoặc **Windows 10/11**, còn trống ít nhất **5 GB**.
- **Tài khoản Claude của riêng bạn**, có gói trả phí (khuyên dùng **Max**). Không dùng chung tài khoản cá nhân.
- **Tài khoản Google công việc** có gói **Google AI Ultra** (hoặc được chia sẻ gói qua nhóm gia đình Google One), để
  có tín dụng Flow. Dùng **cùng một tài khoản Google** cho Chrome, Flow, Google Drive và bảng công việc.
- **Mã bảng** và **mã thư mục Drive "Review Jobs"** (xem Bước 5), và quyền **Người chỉnh sửa (Editor)** trên cả hai.

### Mở cửa sổ lệnh
Nhiều bước dưới đây cần gõ lệnh:
- **Máy Mac:** mở ứng dụng **Terminal** (nhấn ⌘ + Space, gõ `Terminal`, Enter).
- **Máy Windows:** bấm **Start**, gõ `PowerShell`, mở **Windows PowerShell**.

Dán lệnh vào rồi nhấn Enter. Khi máy hỏi **Password**, gõ mật khẩu máy rồi Enter. Lúc gõ, chữ **không hiện ra**; đó
là bình thường.

### Bước 1. Cài các công cụ
**Máy Mac:**
1. Cài **Homebrew** (trình cài phần mềm), nếu máy chưa có: dán lệnh trên trang **brew.sh** vào Terminal, rồi làm
   theo hướng dẫn cuối cùng mà nó in ra (2 dòng bắt đầu bằng `echo` và `eval`).
2. Dán lệnh:
   ```
   brew install ffmpeg whisper-cpp python@3.12
   ```
3. Cài Claude Code:
   ```
   curl -fsSL https://claude.ai/install.sh | bash
   ```

**Máy Windows:**
1. Dán lần lượt từng lệnh, chờ xong lệnh này rồi mới dán lệnh tiếp theo. Nếu Windows hỏi "cho phép ứng dụng thay đổi
   thiết bị?", bấm **Có (Yes)**.
   ```
   winget install Git.Git
   winget install Python.Python.3.12
   winget install Gyan.FFmpeg
   ```
2. Tải **whisper** (công cụ nghe lời nói):
   1. Vào **github.com/ggml-org/whisper.cpp/releases**, mục **Assets** của bản mới nhất, tải `whisper-bin-x64.zip`.
   2. Giải nén vào `C:\whisper`.
   3. Tìm thư mục bên trong có file `whisper-cli.exe` và thêm thư mục đó vào **Path**:
      1. Bấm **Start**, gõ `biến môi trường` (hoặc `environment variables`).
      2. Mở **Chỉnh sửa biến môi trường cho tài khoản của bạn**.
      3. Chọn dòng **Path** → **Chỉnh sửa** → **Mới** → dán đường dẫn thư mục → **OK**.
3. Cài Claude Code:
   ```
   irm https://claude.ai/install.ps1 | iex
   ```

Cài xong, **đóng cửa sổ lệnh và mở lại** để máy nhận các công cụ mới.

### Bước 2. Đăng nhập Claude
1. Dán lệnh tạo thư mục làm việc (chỉ làm 1 lần), rồi vào thư mục đó:
   - Mac: `mkdir -p ~/ReviewVideo && cd ~/ReviewVideo`
   - Windows: `mkdir $HOME\ReviewVideo -Force; cd $HOME\ReviewVideo`
2. Gõ `claude` rồi Enter.
3. Chọn đăng nhập bằng **tài khoản Claude** (Claude account with subscription). Trình duyệt mở ra: đăng nhập, bấm
   **Authorize / Cho phép**, rồi quay lại cửa sổ lệnh.
4. Khi Claude hỏi **có tin tưởng thư mục này không** (trust this folder), chọn **Yes**.

### Bước 3. Cài tiện ích Claude trong Chrome
1. Mở **Google Chrome** và đăng nhập Chrome bằng **tài khoản Google công việc**. Đừng dùng hồ sơ Chrome có ngân hàng
   hay email cá nhân: Claude làm được mọi việc bạn làm được trong hồ sơ Chrome đó.
2. Vào **claude.ai/chrome**, bấm **Add to Chrome / Thêm vào Chrome**.
3. Bấm biểu tượng mảnh ghép 🧩 ở góc trên phải và ghim **Claude**. Bấm vào nó và đăng nhập cùng tài khoản Claude ở
   Bước 2.

### Bước 4. Kết nối Google Drive, Google Sheets, Flow và trang bán hàng
1. **Kết nối Drive và Sheets:**
   1. Trong Chrome vào **claude.ai**, bấm tên bạn (góc dưới trái) → **Settings / Cài đặt** → **Connectors**.
   2. Tìm **Google Drive** → **Connect** → chọn **tài khoản Google công việc** → **Allow / Cho phép**.
   3. Làm tương tự với **Google Sheets**.

   **Chỉ kết nối hai cái này.** Mỗi connector thêm vào làm mỗi video tốn thêm lượt dùng Claude.
2. Vào **flow.google.com**, đăng nhập tài khoản Google công việc, và đồng ý điều khoản nếu được hỏi.
3. Vào **shopee.vn** (và các trang bán hàng khác bạn dùng) trong **cùng Chrome này** và đăng nhập. Nếu không, trang
   có thể chặn Claude xem sản phẩm.
4. Cho phép Chrome **tự động tải nhiều tệp** từ Flow. Nếu không, Chrome chặn clip thứ hai trở đi.
   1. Chrome → **⋮** → **Cài đặt** → **Quyền riêng tư và bảo mật** → **Cài đặt trang web** → **Quyền bổ sung** →
      **Tự động tải xuống**.
   2. Ở mục "Được phép tự động tải nhiều tệp xuống", bấm **Thêm** và gõ `flow.google.com`.

### Bước 5. Cài plugin review-video và điền 4 cài đặt
1. Trong cửa sổ Claude (Bước 2), gõ lần lượt từng dòng rồi Enter:
   ```
   /plugin marketplace add trunghai298/review-studio
   /plugin install review-video@review-studio
   ```
   Nếu báo lỗi không có quyền, nhờ quản lý thêm tài khoản GitHub của bạn vào kho `review-studio`.
2. Claude hỏi **4 cài đặt**. Điền như sau:

| Cài đặt | Điền gì | Lấy ở đâu |
|---|---|---|
| **Review Jobs sheet id** (mã bảng) | Đoạn mã trong địa chỉ bảng | docs.google.com/spreadsheets/d/**MÃ**/edit: phần giữa `/d/` và `/edit` |
| **Review Jobs Drive folder id** (mã thư mục) | Đoạn mã của thư mục Drive "Review Jobs" | drive.google.com/drive/folders/**MÃ**: phần sau `/folders/` |
| **Your name on the board** (tên bạn) | Tên bạn, ví dụ `Lan` | Claude ghi tên này vào cột **Owner** khi nhận job |
| **Flow credit limit per job** (giới hạn tín dụng mỗi job) | Để `80` nếu quản lý không dặn số khác | Một clip 8 giây tốn khoảng 10 tín dụng, một lần sửa clip khoảng 24. Job sắp vượt giới hạn thì Claude dừng và ghi **Blocked** |

   Muốn sửa sau này: gõ `/plugin configure review-video@review-studio`.
3. Gõ `/exit`, rồi gõ `claude` để mở lại cho plugin chạy.

### Bước 6. Kiểm tra (và tải bộ nghe lời nói)
Trong Claude, gõ:
```
Chạy rv.py doctor --fetch-model của plugin review-video
```
- Lần đầu, Claude tải bộ nghe lời nói (khoảng 140 MB).
- Khi xong, mọi dòng phải là **OK**. Dòng nào ghi **MISSING** thì ngay bên cạnh có lệnh cài: cài theo lệnh đó, mở lại
  cửa sổ lệnh và kiểm tra lại.

**Xong phần cài đặt!**

---

## PHẦN B. LÀM VIDEO

### 1. Điền job lên bảng
Mỗi job là một dòng trên tab **Jobs**. Cần điền:
- **Job #**: số job;
- **Product link**: link trang sản phẩm;
- **Status** = `Queued`;
- **Owner**: để trống;
- **Style**: để trống cho video người dẫn nói, hoặc `pov` / `unboxing` / `template` (kèm link TikTok trong Idea / angle).

Nên điền thêm nếu có:
- **Idea / angle**: ý chính muốn nói;
- **Presenter**: tả người dẫn, ví dụ "nữ 25 tuổi, tóc đen dài, áo len kem";
- **Colours / variants**: màu và phiên bản;
- **Affiliate link**.

### 2. Bắt đầu
1. Mở **Chrome** (đã đăng nhập tài khoản công việc) và để nó mở suốt lúc làm.
2. Mở cửa sổ lệnh, vào thư mục làm việc và mở Claude cùng Chrome:
   - Mac: `cd ~/ReviewVideo && claude --chrome`
   - Windows: `cd $HOME\ReviewVideo; claude --chrome`
3. Gõ một trong các câu:
   - `make job #12` (hoặc `làm job số 12`): làm job số 12, xong thì **tự làm tiếp** job Queued kế tiếp trên bảng;
   - `next job` hoặc `run the queue`: bắt đầu từ job Queued có số nhỏ nhất.

#### Làm video theo một video TikTok mẫu
Có link TikTok muốn làm theo? Có 2 cách:
- **Không cần điền bảng:** gõ `make a video of <link sản phẩm> like <link TikTok>`. Claude tự thêm một dòng mới lên
  bảng (Job # mới, Style `template`, link TikTok trong Idea / angle), làm đúng video đó rồi dừng (không làm tiếp
  hàng đợi), kể cả khi job bị Blocked. Nếu chỉ dán 2 link mà không gõ chữ nào, Claude hỏi lại một lần trước khi làm.
- **Đã có dòng trên bảng** (Status `Queued`, có Product link): gõ `make job #12 like <link TikTok>`. Claude tự ghi link
  vào Idea / angle và đặt Style `template`.

Link TikTok: link video bình thường hoặc link chia sẻ từ app (vt.tiktok.com, vm.tiktok.com) đều được; không cần đăng
nhập TikTok. Claude xem video mẫu và làm video mới cùng cảnh quay, bối cảnh, cách cầm, độ dài, nhưng là sản phẩm của
job. Không copy mặt, lời nói hay nhạc của người làm video mẫu. Video làm ra không có chữ và không có nhạc: chữ trên màn
hình của video mẫu được ghi trong file caption, khi đăng thì tự thêm chữ đó và chọn một nhạc trend trên TikTok.

Job bị **Blocked** vì TikTok bắt đăng nhập / xác minh, hoặc vì link không phải video TikTok: gõ lại với một link video
TikTok khác (link bình thường). Gõ lại đúng 2 link cũ thì Claude không làm lại dòng Blocked đó mà chỉ báo số job: muốn
làm lại thì đặt Status của dòng đó về `Queued` rồi gõ `make job #<số đó>`. Số credit đã dùng vẫn được tính vào giới hạn
của job.

#### Clip ngắn 4 giây
Muốn mỗi cảnh chỉ khoảng 4 giây (ít lỗi hơn): gõ thêm `4s`, ví dụ `make job #12 4s`, hoặc ghi `4s` vào cột Idea / angle.
Video có 5 cảnh, dài khoảng 18-30 giây, lời nói ngắn hơn. Không dùng cho Style `unboxing` hay `template`.

#### Claude tự kiểm tra từng clip
Claude làm từng clip một: làm xong một clip là xem ngay, có lỗi (nắp đổi chất liệu, ngón tay xuyên qua sản phẩm…) thì
sửa luôn rồi mới làm clip sau. Lỗi nằm trong phần cảnh cần (động tác, câu nói, khoảnh khắc của video mẫu) thì sửa clip
trong Flow (khoảng 24 tín dụng), sửa không được thì làm clip mới (khoảng 10 tín dụng); Claude không cắt ngắn cảnh để bỏ
lỗi. Chỉ phần thừa sau khi cảnh đã xong mới được cắt. Mọi lần sửa đều nằm trong giới hạn tín dụng của job và được ghi
trong Notes.

Một job thường mất 20-40 phút. Trong lúc đó:
- **Đừng bấm vào Chrome** và đừng đóng cửa sổ lệnh.
- Để máy cắm sạc và không cho máy ngủ.

### 3. Khi Claude hỏi cho phép
- Lần đầu, Claude có thể hỏi cho phép dùng `rv.py`, Chrome, Google Sheets hay Google Drive. Chọn
  **"Yes, and don't ask again"**.
- Nếu Claude hỏi cho phép việc khác (mật khẩu, mua tín dụng, xoá hay chia sẻ file, mở trang lạ), chọn **No** rồi báo
  quản lý.

### 4. Xem kết quả trên bảng
- **Ready for review:**
  - Cột **Final video** có link video trên Drive, cột **TikTok caption** có link chú thích.
  - Cột **Notes** ghi Claude đã quyết định gì.
  - Cột **Flow credits used** ghi số tín dụng đã dùng.
- **Blocked:** Claude dừng job này và ghi lý do trong **Notes**. Ví dụ: Chrome bắt đăng nhập lại, gặp CAPTCHA, hết
  tín dụng, Flow đổi giao diện, hay sản phẩm mang nhãn hiệu của hãng khác. Xử lý xong thì đặt lại **Status** =
  `Queued`.
  - Lý do bắt đầu bằng "Flow tạm thời:" là Flow lỗi tạm thời. Claude tự thử lại job đó **một lần** khi hết job khác.
- **In production:** Claude đang làm job đó.

### 5. Duyệt hoặc yêu cầu sửa
- **Video đạt:** ghi tên bạn vào **Approved by**.
- **Cần sửa:**
  1. Ghi cần sửa gì vào **Notes**, ví dụ "câu 2 nói sai dung tích" hay "cảnh 3 tay bị biến dạng".
  2. Đặt **Status** = `Changes requested`.
  3. Gõ `make job #12` (hoặc `redo job #12`).

  Claude chỉ làm lại phần được yêu cầu và để bản mới `-review-v2.mp4` cạnh bản cũ.
  - Nên sửa trên **chính máy đã làm job**: máy đó còn giữ clip gốc.

### 6. Khi đăng lên TikTok (người đăng tự làm)
- Bật nhãn **AI-generated content** và phần **công bố nội dung thương mại / TikTok Shop**.
- Chọn nhạc trong **Commercial Music Library** của TikTok. Video không có nhạc nền.
- Dùng chú thích trong file `-tiktok.txt`. Dòng công bố AI và tiếp thị liên kết đã có sẵn, **đừng xoá**.

---

## Gặp lỗi thường gặp

| Hiện tượng | Làm gì |
|---|---|
| Claude nói chưa kết nối Google Sheets / Drive | Làm lại Bước 4, rồi mở lại Claude |
| Claude không điều khiển được Chrome | Kiểm tra tiện ích Claude trong Chrome đã đăng nhập; mở Claude bằng `claude --chrome` |
| Job Blocked vì "credit limit" | Hỏi quản lý: tăng giới hạn bằng `/plugin configure review-video@review-studio`, hoặc làm ít cảnh hơn |
| Clip không về máy | Làm lại Bước 4 mục 4 (tự động tải nhiều tệp) |
| Muốn cập nhật plugin | Gõ `/plugin`, vào **Marketplaces** → `review-studio`, bật **auto-update**. Hoặc chạy lệnh `claude plugin update review-video@review-studio` |
