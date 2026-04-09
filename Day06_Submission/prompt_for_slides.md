

## BỐI CẢNH


**Track:** VinFast
**Tên sản phẩm:** VinFast AI Car Advisor — Chatbot tư vấn chọn xe VinFast
**Persona chatbot:** "Vivi" — nhân viên tư vấn showroom VinFast
**Level Prototype:** Working prototype (Option C — bonus cao nhất)

---

## NHIỆM VỤ

Tạo **1 bộ slides demo (5–7 slides)** theo đúng cấu trúc bên dưới, với nội dung cực kỳ cụ thể từ sản phẩm thật đã build. Slides dùng để trình bày 5 phút trước GV + peer trong demo round. Peer sẽ chấm theo 3 tiêu chí:
1. **Problem-solution fit** (1–5): Bài toán rõ? Giải pháp logic? Tại sao cần AI?
2. **AI product thinking** (1–5): Auto/aug rõ? Failure modes? Eval metrics có threshold?
3. **Demo quality** (1–5): Chạy được? Narrative rõ? Trả lời được câu hỏi?

---

## CẤU TRÚC SLIDES (theo template đề bài)

### Slide 1: Tên + Problem Statement (45 giây)
- **Tên sản phẩm:** VinFast AI Car Advisor ("Vivi")
- **Nhóm:** Nhom69-403
- **Problem:** Khách cá nhân muốn mua xe VinFast nhưng không biết dòng nào phù hợp nhu cầu (gia đình 5 người, đi tỉnh, ngân sách 600tr). Hiện phải đến showroom hoặc chờ chat với sale mất 15–30 phút, chất lượng tư vấn không đồng đều giữa các nhân viên.
- **Before (hiện tại):** Khách phải tự lục catalog ~10 dòng xe, hoặc chờ nhân viên sale tư vấn 15–30 phút. Sale có thể thiên vị dòng xe có hoa hồng cao.
- **After (với AI):** AI hỏi 4–5 câu về nhu cầu → trả top 2–3 gợi ý kèm bảng so sánh + link xem 3D → khách có điểm khởi đầu rõ ràng trong vòng 30 giây.

### Slide 2: Solution + Auto/Aug (45 giây)
- **Giải pháp:** Chatbot "Vivi" đóng vai tư vấn viên showroom VinFast, hỏi nhu cầu khách → gọi tool `calculate_car_match` để scoring & ranking → trả gợi ý + so sánh.
- **Augmentation (KHÔNG phải Automation):**
  - AI chỉ thu hẹp lựa chọn, KHÔNG đặt hàng/mua xe.
  - Quyết định mua xe là quyết định lớn (hàng trăm triệu VNĐ), khách cần lái thử tại showroom.
  - Cost of reject = 0 (khách bỏ qua gợi ý không mất gì).
  - Nếu AI sai → khách thấy ngay (giá/số chỗ không khớp) → nhấn "Không phù hợp" → AI hỏi lại.
- **Tại sao cần AI?** Nhân viên sale mất 15–30 phút/khách, AI trả lời trong 3 giây. Scale được 24/7 không cần tăng nhân sự.

### Slide 3: Kiến trúc kỹ thuật (optional — 15 giây)
- **Framework:** LangGraph (StateGraph) — ReAct Agent pattern
- **LLM:** GPT-4o-mini (tư vấn chính) + GPT-4.1-mini (summarizer)
- **Knowledge Base:** 
  - Structured JSON (`vinfast_spec.json`) — 4 dòng xe: VF 3, VF 9, Lux A2.0, Lux SA2.0
  - Markdown RAG (`vinfast_specs.md` → FAISS index + MiniLM-L6-v2 embeddings)
- **Graph flow:**
  ```
  User → call_model (GPT-4o-mini + System Prompt "Vivi")
           ├──[has tool_calls]──→ ToolNode (3 tools) → call_model (loop)
           └──[no tool_calls]──→ save_summary (GPT-4.1-mini) → END
  ```
- **3 Tools:**
  1. `get_car_specs(query)` — Tra cứu thông số/ưu nhược điểm xe cụ thể (JSON exact → fallback RAG)
  2. `load_3d_model(model_name)` — Trả link Three.js viewer 3D tương tác (VF 3, VF 9, Lux)
  3. `calculate_car_match(budget, use_case, seats, fuel_type)` — Scoring & ranking tất cả xe theo nhu cầu
- **Summarizer Agent:** Tự động tóm tắt hội thoại → lưu context → Data Flywheel

### Slide 4: Live Demo (120 giây — QUAN TRỌNG NHẤT)
**Demo flow chính (Happy path):**
1. Mở chatbot tại `http://127.0.0.1:2024/static/chatbot.html`
2. Khách nhập: "Tôi có gia đình 4 người, ngân sách khoảng 600 triệu, chủ yếu đi trong thành phố, muốn xe điện"
3. AI "Vivi" gọi `calculate_car_match(budget=600000000, use_case="đi đô thị gia đình", seats=5, fuel_type="điện")`
4. AI trả top 2–3 gợi ý kèm điểm phù hợp, giá, phân khúc, ưu/nhược điểm
5. Khách hỏi thêm: "Cho tôi xem chi tiết VF 3" → AI gọi `get_car_specs("VF 3")` → trả specs đầy đủ
6. Khách hỏi: "Xem 3D model VF 3" → AI gọi `load_3d_model("VF 3")` → trả link 3D viewer → khách mở xem xoay/zoom

**Demo edge case (nếu kịp — 20 giây):**
- Khách hỏi: "VinFast so với Tesla thì ai ngon hơn?" → AI từ chối khéo: "Em chỉ tư vấn về dòng xe VinFast"
- Hoặc: Khách hỏi "Xe nào tốt nhất?" (mơ hồ) → AI hỏi lại: "Quý khách dùng xe chủ yếu để gì? Ngân sách dự kiến?"

**Backup nếu demo crash:** Có screenshots/video recording sẵn.

### Slide 5: Impact + Eval Metrics (30 giây)

**Before vs After:**
| | Before (hiện tại) | After (với AI) |
|---|---|---|
| Thời gian tư vấn | 15–30 phút | < 30 giây |
| Số bước | 5–7 bước (đến showroom, chờ, hỏi, so sánh...) | 2 bước (hỏi + nhận gợi ý) |
| Khả năng scale | Phụ thuộc số nhân sự | 24/7, không giới hạn |
| Chi phí/lượt | ~50.000 VNĐ (15 phút nhân viên) | ~500 VNĐ (~$0.02 API) |

**Metrics quan trọng:**
| Metric | Target | Ý nghĩa |
|--------|--------|---------|
| Precision@3 | ≥ 80% | Gợi ý đúng xe khớp tiêu chí (ngân sách, số chỗ) |
| Rejection rate | ≤ 20% | Tỷ lệ khách nhấn "Không phù hợp" |
| Click-through | ≥ 40% | Khách nhấn "Xem chi tiết" sau gợi ý |

**Tại sao Precision > Recall?** Gợi ý sai (xe vượt budget) → mất tin ngay. Bỏ sót 1 xe phù hợp → user ít nhận ra (vì không biết catalog đầy đủ).

### Slide 6: Failure Modes + Learning Signal (30 giây)

**Top 3 Failure Modes:**
| # | Failure | Nguy hiểm? | Cách xử lý |
|---|---------|:----------:|------------|
| 1 | Câu hỏi mơ hồ ("Xe nào tốt nhất?") → AI đoán bừa | ⚠️ User có thể tin | Hỏi lại trước khi gợi ý, không đoán khi thiếu ≥2 tiêu chí |
| 2 | Không có xe khớp nhu cầu (7 chỗ + 400tr) → AI im lặng hoặc gợi ý sai | ❌ User KHÔNG biết | Nói thẳng giới hạn catalog + gợi ý điều chỉnh tiêu chí |
| 3 | Hỏi ngoài scope (lãi suất, so sánh Toyota) → AI bịa | ❌ User KHÔNG biết | System prompt chặn cứng, chuyển hotline/showroom |

**Data Flywheel (Learning Signal):**
```
Chatbot thu thập hội thoại
    → Summarizer Agent tóm tắt tự động
        → Lưu vào data_vf/data/context/
            → Phân tích: xe nào được hỏi nhiều? Nhu cầu phổ biến?
                → Cải thiện ranking + Marketing targeting
```

### Slide 7: ROI + Kết luận (15 giây)

**ROI nhanh:**
| | Conservative | Realistic | Optimistic |
|---|---|---|---|
| Lượt AI/tháng | 1.000 | 2.000 | 3.000 |
| Chi phí AI | 500k/tháng | 1 triệu/tháng | 1.5 triệu/tháng |
| Tiết kiệm nhân sự | 25 triệu | 70 triệu | 127 triệu |
| **Net** | **+24.5 triệu** | **+69 triệu** | **+125.5 triệu** |

**Kill criteria:** Escalation rate > 50% (2 tháng) hoặc click-through < 15% (1 tháng) → dừng, review.

**Kết luận:** "Vivi" không thay thế nhân viên sale — mà giúp khách có điểm khởi đầu trước khi đến showroom. AI Augmentation, không Automation.

---



## YÊU CẦU VỀ SLIDES

1. **Font lớn, đọc được từ 1–2 mét** (peer đứng xem poster/slides)
4. **Bảng so sánh Before/After** phải nổi bật nhất
5. **Tối đa 7 slides** — không quá nhiều, 5 phút rất ngắn
6. **Mỗi slide có tiêu đề rõ** và chỉ 1 ý chính


---

## DỮ LIỆU SHOWROOM (4 dòng xe)

### VF 3 — Mini car điện
- Phân khúc: A (Mini car)
- Giá: ~315 triệu VNĐ (bản tiêu chuẩn)
- Số chỗ: 4
- Loại: Điện
- Phù hợp: Đi đô thị, người mới lái, 1–2 người, ngân sách thấp
- Ưu điểm: Giá rẻ nhất, dễ đỗ, chi phí vận hành thấp
- Nhược điểm: Chỉ 4 chỗ, tầm pin hạn chế, không phù hợp đường dài

### VF 9 — SUV hạng E điện
- Phân khúc: E (Full-size SUV)
- Giá: ~1.4–1.5 tỷ VNĐ
- Số chỗ: 6–7 (tùy cấu hình)
- Loại: Điện
- Phù hợp: Gia đình đông, đường dài, cao cấp
- Ưu điểm: Rộng rãi, tầm pin xa (423–680km), công nghệ ADAS cao cấp
- Nhược điểm: Giá cao, kích thước lớn khó đỗ trong phố

### Lux A2.0 — Sedan hạng D xăng
- Phân khúc: D (Sedan)
- Giá: ~999 triệu – 1.2 tỷ VNĐ
- Số chỗ: 5
- Loại: Xăng
- Phù hợp: Đi làm, doanh nhân, thích xe xăng truyền thống
- Ưu điểm: Thiết kế sang trọng, lái êm, động cơ BMW
- Nhược điểm: Xe xăng (chi phí vận hành cao hơn điện)

### Lux SA2.0 — SUV hạng D xăng
- Phân khúc: D (SUV)
- Giá: ~1.1–1.4 tỷ VNĐ
- Số chỗ: 7
- Loại: Xăng
- Phù hợp: Gia đình, đa dụng, địa hình nhẹ
- Ưu điểm: 7 chỗ thực dụng, gầm cao, nội thất sang
- Nhược điểm: Xe xăng, tiêu hao nhiên liệu cao

---

*Deadline nộp: 23h59 ngày 09/04/2026. Slides export PDF đặt tên `demo-slides.pdf` trong thư mục `Day06_Submission/` của repo nhóm.*
