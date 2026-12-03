# Hướng dẫn Review Studio (cho nhân viên)

Review Studio tự làm video review sản phẩm 30 giây cho TikTok. Bạn chỉ cần điền công việc lên **bảng Google Sheet**,
máy tính sẽ tự làm phần còn lại: tạo người dẫn AI, quay, ghép phụ đề, nhạc, rồi để video lên Google Drive cho bạn xem.

> Không cần biết lập trình. Mọi việc là **nhấp đúp** vào các file có số 1, 2, 3... trong thư mục này.
> **Máy Mac** dùng các file đuôi `.command`. **Máy Windows** dùng các file đuôi `.bat` cùng số (ví dụ `1-Cai-dat.bat`).
> (Nếu Windows không hiện đuôi file: các file `.bat` có biểu tượng bánh răng.)

---

## PHẦN A. CÀI ĐẶT (làm 1 lần, khoảng 1 giờ)

### Trước khi bắt đầu, cần có
- Một máy **Mac** hoặc **Windows 10/11**, còn trống ít nhất **15 GB**.
- **Tài khoản Claude của riêng bạn**, có gói trả phí (khuyên dùng gói **Max**). Mỗi người một tài khoản, không dùng
  chung tài khoản cá nhân.
- **Tài khoản Google của bạn** có gói **Google AI Ultra**, để có tín dụng Flow làm video (mỗi video khoảng 100 tín
  dụng). Dùng **cùng một tài khoản Google** cho Chrome, Flow, Google Drive và bảng công việc.
- Thư mục **review-studio** này, đặt trong thư mục **Tài liệu (Documents)**.

### Bước 1. Chạy cài đặt tự động
1. Mở thư mục **review-studio**.
2. **Máy Mac:** **nhấp chuột phải** vào `1-Cai-dat.command` → chọn **Mở (Open)** → bấm **Mở** lần nữa.
   (Lần đầu máy Mac hỏi "có chắc muốn mở không" vì file không đến từ App Store. Đây là bình thường.)
   **Máy Windows:** nhấp đúp `1-Cai-dat.bat`. Nếu hiện "Windows đã bảo vệ máy tính của bạn": bấm **Thông tin thêm**
   (More info) → **Vẫn chạy** (Run anyway). Khi Windows hỏi "Bạn có muốn cho phép ứng dụng này thay đổi thiết bị?":
   bấm **Có** (Yes). Câu hỏi này có thể hiện vài lần, mỗi lần cài một công cụ.
3. Một cửa sổ chữ hiện ra và tự chạy. Trên Mac, nếu nó hỏi **Password**: gõ mật khẩu máy Mac rồi Enter.
   Khi gõ, chữ **không hiện ra**. Vẫn bình thường, cứ gõ xong rồi Enter.
4. Khi nó hỏi **tên của bạn**: gõ tên (ví dụ `Lan`) rồi Enter.
5. Chờ đến khi thấy chữ **XONG**. Lần đầu mất 10-20 phút (tải khoảng 2 GB).

### Bước 2. Đăng nhập Claude (ngay trong cửa sổ cài đặt)
Khi cài xong, cửa sổ ghi **ĐĂNG NHẬP CLAUDE**. Bấm phím bất kỳ, rồi:
1. Chọn đăng nhập bằng **tài khoản Claude** (Claude account with subscription).
2. Trình duyệt mở ra: đăng nhập, bấm **Authorize / Cho phép**, quay lại cửa sổ.
3. Khi được hỏi **có tin tưởng thư mục này không** (trust this folder): chọn **Yes**. (Bắt buộc, nếu không máy sẽ
   không tự chạy được.)
4. Khi thấy ô gõ chữ của Claude: gõ `/exit` rồi Enter.

### Bước 3. Cài tiện ích Claude trong Chrome
1. Mở **Google Chrome**, đăng nhập Chrome bằng **tài khoản Google của bạn** (tài khoản có gói Google AI Ultra).
2. Vào **claude.ai/chrome**, bấm **Add to Chrome / Thêm vào Chrome**.
3. Bấm biểu tượng mảnh ghép 🧩 góc trên phải → ghim **Claude**. Bấm vào nó và đăng nhập cùng tài khoản Claude ở Bước 2.

### Bước 4. Kết nối Google Drive và Google Sheets cho Claude
1. Trong Chrome vào **claude.ai** → bấm tên bạn (góc dưới trái) → **Settings / Cài đặt** → **Connectors**.
2. Tìm **Google Drive** → **Connect** → chọn **tài khoản Google của bạn** → **Allow / Cho phép**.
3. Làm tương tự với **Google Sheets**.
4. **Chỉ kết nối hai cái này.** Đừng bật thêm connector khác (Gmail, Canva, Notion...) và đừng cài thêm plugin hay
   skill cho Claude: mỗi thứ thêm vào làm mỗi video tốn thêm lượt dùng Claude.

### Bước 5. Mở Google Flow và tạo bảng Review Jobs của bạn
1. Trong Chrome vào **flow.google.com**, đăng nhập tài khoản Google của bạn, đồng ý điều khoản nếu được hỏi.
2. Vào **flowmusic.app**, đăng nhập cùng tài khoản.
3. Vào **shopee.vn** (và các trang bán hàng khác bạn dùng) trong **cùng Chrome này**, đăng nhập. Nếu không, Shopee
   chặn Claude xem trang sản phẩm (hiện trang "Login Required").
4. Cho phép Chrome **tự động tải nhiều tệp** từ các trang Claude dùng (nếu không, Chrome chặn từ tệp thứ hai):
   Chrome → **⋮** → **Cài đặt** → **Quyền riêng tư và bảo mật** → **Cài đặt trang web** → **Quyền bổ sung** →
   **Tự động tải xuống** → ở mục "Được phép tự động tải nhiều tệp xuống" bấm **Thêm**, lần lượt thêm:
   `flow.google.com`, `flowmusic.app`, `shopee.vn`.
5. Tạo bảng công việc và thư mục Drive của bạn: xem mục **5b** ngay dưới.

#### 5b. Tạo bảng Review Jobs của riêng bạn
Máy đọc công việc từ một bảng Google Sheet của bạn, và lấy, để file trong Google Drive của bạn. Làm một lần, bằng
tài khoản Google ở trên:
1. **Bảng Google Sheet.**
   - Nhanh nhất: nếu người cài đặt gửi cho bạn link **bảng mẫu**, mở link → **Tệp → Tạo bản sao**.
   - Hoặc tự tạo: vào **drive.google.com** → **Mới** → **Google Trang tính**. Đổi tên tab thành `Jobs`, rồi gõ dòng
     tiêu đề ở dòng 1, mỗi ô một cột, đúng thứ tự: `Job #` · `Status` · `Owner` · `Product name` · `Product link` ·
     `Job folder` · `Idea / angle` · `Presenter` · `Colours / variants` · `Affiliate link` · `Music mood` · `Notes` ·
     `Final video` · `TikTok caption` · `Approved by` · `Posted date` · `Flow credits used` · `Style`.
   - Đặt tên bảng **có chữ "Review Jobs"** (ví dụ `Review Jobs board`). Bước 6 kiểm tra đúng chữ này.
2. **Thư mục Drive.** Tạo thư mục `Review Jobs` (chứa thư mục của từng job), và bên trong nó tạo thư mục
   `Presenters` (ảnh người dẫn đã duyệt, để dùng lại).
3. **Ghi mã bảng và thư mục vào máy.** Mở thư mục **review-studio** → **config** → nhấp chuột phải `board.json` →
   **Mở bằng** → **Notepad** (máy Mac: TextEdit). Thay 3 giá trị bên trong dấu ngoặc kép (giữ nguyên dấu ngoặc kép):
   - `"spreadsheet_id"`: mã bảng, nằm trong địa chỉ bảng: docs.google.com/spreadsheets/d/**MÃ**/edit
   - `"drive_folder_id"`: mã thư mục `Review Jobs`, nằm trong địa chỉ thư mục: drive.google.com/drive/folders/**MÃ**
   - `"presenters_folder_id"`: mã thư mục `Presenters`, lấy giống như trên.

   Lưu (**Ctrl+S**, máy Mac **⌘S**) rồi đóng. Không sửa các dòng khác.

### Bước 6. Kiểm tra
Nhấp đúp `2-Kiem-tra` (`.command` trên Mac, `.bat` trên Windows).
- Dòng **xanh ✓** = ổn. Dòng **đỏ ✗** = chưa xong, ngay bên dưới có ghi phải làm bước nào.
- Khi tất cả xanh, nó hỏi có làm thử video mẫu không: bấm `y`. Khoảng 2 phút sau video mẫu tự mở ra.

**Xong phần cài đặt!**

---

## PHẦN B. LÀM VIDEO HẰNG NGÀY

### Cách 1: Để máy tự làm (khuyên dùng)
1. Nhấp đúp `4-Bat-chay-tu-dong` (**chỉ làm 1 lần**). Từ giờ cứ 10 phút máy tự xem bảng.
2. Trên bảng **Review Jobs board**, thêm 1 dòng cho sản phẩm (xem tab **How to** trên bảng). Cột **Style**: để trống
   = người dẫn AI nói về sản phẩm; chọn `unboxing` = video cắt nhanh, chỉ có tay mở hộp, không lời, có tiêu đề và dòng
   "Comment để nhận link". Rồi chọn **Status = Queued**.
3. Đi làm việc khác. Khoảng 20-30 phút sau Status thành **Ready for review**, video nằm trong thư mục `output` của job.

### Cách 2: Tự bấm làm 1 job
Nhấp đúp `3-Lam-video`, chọn **1** (Enter), gõ **số job** (ví dụ `12`), Enter. Cửa sổ cho bạn xem Claude đang làm gì.
Làm xong một job mà muốn làm job khác trong cùng cửa sổ: gõ `/clear` rồi Enter trước, để Claude không mang theo cả job cũ
(đỡ tốn lượt dùng).

### Cách 3: Chỉ dùng Muse (không cần máy cài Claude)
Một lần: dán file `MUSE-PLAYBOOK.md` (phần từ "START OF PLAYBOOK") vào Muse và nhờ Muse lưu thành skill **review-video**.
Trong Muse, bấm **Connect** cho **Google Sheets** và **Google Drive** bằng tài khoản Google mà Muse sẽ dùng, rồi chia sẻ
bảng Review Jobs và thư mục Drive "Review Jobs" cho tài khoản đó với quyền **Người chỉnh sửa**. Muse chỉ đọc/ghi bảng và
Drive qua tài khoản này, không qua Chrome trên máy của bạn. Flow vẫn chạy trên Chrome có **Veo 3.1 - Lite [Lower
Priority]** 0 credit.
1. Thêm job lên bảng (số job, link sản phẩm) và chọn **Status = Muse queued**. Cột **Job folder** để trống cũng được: Muse tự tạo.
2. Trong Muse gõ `làm job #12`. Làm xong một job, Muse tự làm tiếp dòng **Muse queued** kế tiếp; hết dòng thì Muse báo và dừng.
3. Muse tự kiểm tra kế hoạch (bộ khóa sản phẩm lấy từ ảnh thật trên link, 4 câu thoại kèm động tác, 4 ảnh, model và "0 credits"), tự sửa chỗ chưa đạt, rồi gửi **bản tóm tắt kế hoạch** vào chat để lưu và làm tiếp luôn. Bạn không cần bấm gì.
4. Muse tự làm 4 clip, ghép video, tải lên thư mục `output` của job và đặt **Ready for review**. Xem video trên bảng rồi
   chọn **Approved** (hoặc **Changes requested** và ghi cần sửa gì vào Notes).

Video làm bằng Muse không có phụ đề chạy theo lời và thẻ sản phẩm như Cách 1-2: khi đăng, bật phụ đề tự động của TikTok
và chọn nhạc trong Commercial Music Library.

### Xem máy đang làm tới đâu
Nhấp đúp `7-Xem-tien-do` (`.command` trên Mac, `.bat` trên Windows). Trình duyệt mở trang **Tiến độ Review Studio**:
job nào đang chạy, tới bước nào, các đoạn video vừa làm xong, nhật ký từng bước, và các job trong ngày. Trang tự cập nhật.
Trang hiện cả job máy tự làm lẫn job bạn mở bằng `3-Lam-video`. Khi Claude dừng lại để hỏi bạn, trang ghi **Đã dừng**;
bạn trả lời xong thì trang hiện thêm một lượt mới của cùng job đó.
Đóng cửa sổ chữ đi kèm để tắt trang (máy vẫn làm việc bình thường).

### Trong lúc máy đang làm
- **Đừng bấm vào cửa sổ Chrome** Claude đang dùng, đừng tắt máy, đừng gập máy.
- Muốn lướt web riêng: dùng **một hồ sơ Chrome khác** (góc trên phải Chrome → biểu tượng người → Thêm).

### Khi video xong
1. Mở thư mục `output` của job trên Drive, xem video.
2. Ổn → Status = **Approved**. Cần sửa → Status = **Changes requested**, ghi cần sửa gì vào **Notes**, rồi đặt
   lại **Queued**. Máy sửa đúng chỗ đó thôi.
3. **Đăng TikTok** bằng bản chất lượng cao trên máy bạn: thư mục `review-studio/out/` (file **không có** chữ
   `-review`). Khi đăng: **BẬT "Nội dung do AI tạo"**, gắn **link affiliate**, dán caption trong output.
   Rồi Status = **Posted** và điền ngày đăng.

---

## PHẦN C. KHI CÓ VẤN ĐỀ

| Bạn thấy | Làm gì |
|---|---|
| Status = **Blocked** | Đọc lý do ở cột **Notes**. Xử lý (bảng dưới), rồi đặt lại **Queued**. |
| Notes ghi "hết tín dụng" / "not enough credits" | Báo quản lý. **Không tự mua tín dụng.** |
| Notes ghi "đăng nhập" / "login" | Mở Chrome, vào flow.google.com, đăng nhập lại. |
| Notes ghi "CAPTCHA" | Mở Chrome, làm CAPTCHA bằng tay, rồi đặt lại Queued. |
| Đặt Queued mà 30 phút không thấy gì | Nhấp đúp `6-Xem-nhat-ky`, chụp màn hình gửi quản lý. Kiểm tra máy có ngủ không. |
| Muốn tắt chạy tự động | Nhấp đúp `5-Tat-chay-tu-dong`. |
| Bất kỳ dòng đỏ nào khi chạy file | Nhấp đúp `2-Kiem-tra`, làm theo dòng đỏ. Vẫn không được: chụp màn hình gửi quản lý. |

### Cài đặt máy nên làm (để máy tự chạy ban đêm)
**Máy Mac:**
- **Cài đặt hệ thống → Màn hình khóa**: "Tắt màn hình khi không hoạt động" để bao lâu cũng được, nhưng
  **Cài đặt hệ thống → Năng lượng / Pin → Tùy chọn**: bật **"Ngăn tự động ngủ khi màn hình tắt"** (khi cắm sạc).

**Máy Windows:** **Cài đặt → Hệ thống → Nguồn và pin (Power)** → mục **Màn hình và chế độ ngủ**: "Khi cắm sạc, đưa máy
vào chế độ ngủ sau" chọn **Không bao giờ (Never)**. Màn hình tắt thì vẫn được.
- Luôn **cắm sạc** khi để máy tự làm.

### Nguyên tắc
- Người dẫn luôn là **người AI hư cấu**. Không dùng ảnh người thật (người mẫu trong shop, đồng nghiệp, người nổi tiếng).
- Video chỉ nói điều **trang sản phẩm ghi**. Không bịa trải nghiệm, giá, công dụng sức khỏe.
- Video không có nhãn trên hình, nên khi đăng **BẮT BUỘC** bật "Nội dung do AI tạo" và khai báo nội dung thương mại /
  gắn link Shop của TikTok, và giữ dòng "Video dùng người dẫn do AI tạo. Có liên kết tiếp thị." trong caption.
