# envelope-lab

Phong bì phơi nhiễm dữ liệu (Data Exposure Envelope), ràng buộc mục đích
(purpose binding) và ngân sách trích xuất cho agent: một lab census exact tự
hình thức hoá từ abstract của
[arXiv:2612.41280](https://arxiv.org/abs/2612.41280) — *Shrinking the
Exposure Envelope: Headless Data Mediation for Agentic Access in the
Post-Quantum Era* (Ravi Venugopal, nộp 24/12/2026).

Abstract nói: agent đang được cấp quyền truy cập thẳng vào dữ liệu doanh
nghiệp, một danh tính bị chiếm là lấy được mọi thứ role của nó chạm tới;
quản lý danh tính và Zero Trust quyết định *ai được hỏi*, không cái nào
chặn *một danh tính được phép trích xuất bao nhiêu*. Thiết kế headless
mediation ràng mỗi yêu cầu với một danh tính và một mục đích được gán, chỉ
thả các entity/field mà workspace cho một câu hỏi nghiệp vụ cho phép, và ép
ngân sách câu trả lời + bản ghi theo từng principal trước khi bất kỳ bản
ghi nào di chuyển.

Lab này chỉ đọc abstract, **không tái lập** prototype, số đo pilot tổng
hợp, độ trễ hay tỉ lệ lỗi uỷ quyền của bài gốc. Nó hình thức hoá phần tổ
hợp mà abstract chỉ tới, exact bằng `Fraction` và census liệt kê toàn bộ ở
mọi chỗ có thể. Thư viện chuẩn thuần, không phụ thuộc ngoài.

## Phát hiện chính

1. **Thu hẹp phong bì nhân theo hai chiều, và chiều bản ghi mạnh hơn.**
   Role chạm 100.000 bản ghi × 40 trường = 4.000.000 ô; workspace một câu
   hỏi thả 500 bản ghi × 6 trường = 3.000 ô, hệ số thu hẹp đúng `3/4000`
   (nhỏ đi ~1.333 lần). Nới workspace lên 50.000 × 40 là hệ số chỉ còn
   `1/2` — workspace "cho tiện" ăn hết lợi ích mediation.
2. **Ngân sách phải đếm bản ghi, không chỉ đếm câu trả lời.** Chỉ ngân sách
   câu trả lời: 100 câu × 1.000 bản ghi/câu vét sạch phong bì 100.000.
   Ngân sách bản ghi 1.000 chặn ở đúng 1.000 bất kể chia bao nhiêu câu —
   chênh 100 lần. Đây là lý do abstract nói ngân sách *câu trả lời và bản
   ghi*, cả hai.
3. **Ngân sách theo cửa sổ biến trích xuất thành thời gian.** Vét 100.000
   bản ghi ở ngân sách 1.000/cửa sổ cần 100 cửa sổ; 100/cửa sổ cần 1.000
   cửa sổ. Mediation không làm rò rỉ thành không thể, nó làm rò rỉ thành
   *chậm và đếm được*.
4. **Không ràng mục đích, danh tính bị chiếm lấy hợp của mọi mục đích.**
   Census toàn bộ cách gán tập trường cho `P` mục đích trên `F` trường:
   trung bình hợp đúng `F(1−2^−P)`, một mục đích được gán trung bình
   `F/2`. `F=5, P=3`: hợp 35/8 = 4,375 trường so 2,5 của một mục đích, và
   51,3% cách gán có hợp là *toàn bộ* trường. Ràng mục đích cắt phơi nhiễm
   trung bình theo hệ số `2(1−2^−P)` và quan trọng hơn là cắt trần.
5. **Thả trường có chủ đích thắng thả trường thừa.** Tác vụ cần đúng 3
   trong 10 trường: thả đúng 3 trường đó cho utility 1 với phơi nhiễm 3;
   thả ngẫu nhiên 6 trường utility chỉ `1/6`, thả 9 trường utility `7/10`
   mà phơi nhiễm gấp ba. Ontology/workspace biết tác vụ cần gì là chỗ
   mediation thắng, không phải thả rộng cho chắc.
6. **Suy luận từ bản ghi đã thả là thật nhưng dạng lưỡi dao.** Census mọi
   quan hệ `A×B`: trường ẩn `B` bị trường đã thả `A` xác định đúng chỉ khi
   quan hệ là đồ thị hàm — `A=3,B=3` chỉ 27/343 ≈ 7,9% quan hệ, và đúng
   khi `|R|=|A|`; thêm một cặp là hết xác định exact. Nhưng thu hẹp ứng
   viên thì luôn xảy ra: trung bình số ứng viên `B` còn lại là
   `b·2^(b−1)/(2^b−1)` (`4/3` khi `b=2`, `12/7` khi `b=3`) so `b` ban đầu.
7. **Ngân sách câu trả lời ≥ số bit ẩn là nguy hiểm nếu truy vấn tuỳ ý.**
   Census mọi lựa chọn truy vấn parity trên `n` bit ẩn: `Q=n=5` truy vấn
   ngẫu nhiên đã 49,0% đủ hạng xác định toàn bộ bit, `Q=6` là 79,2%;
   `Q<n` thì đúng 0. Kẻ tấn công chọn truy vấn có chủ đích còn tệ hơn
   ngẫu nhiên. Truy vấn tổng hợp cũng vậy: cặp truy vấn đếm chênh đúng một
   bản ghi (differencing) có `n(2^(n−1)−1)` cặp — `n=8` là 1.016 cặp, tỉ
   lệ nhỏ (`8/255`) nhưng kẻ tấn công chỉ cần *một* cặp và tự chọn được.
8. **Nhiều danh tính bị chiếm cộng dồn theo hợp, không theo tổng.** Ba
   principal mỗi người chạm 3/8 bản ghi: hợp trung bình 387/64 ≈ 6,05/8
   (76%), trần là toàn bộ. Công thức `N(1−(1−s/N)^k)` khớp census. Ngân
   sách theo principal không chặn được collusion — phải tính ngân sách
   theo nhóm/tenant nếu mối đe doạ gồm nhiều danh tính.
9. **Bán kính ngữ nghĩa (semantic radius) bị hub phá vỡ.** Đồ thị entity
   12 nút, thả entity cùng hàng xóm bán kính `r`: đường đi `r=1` trung
   bình 17/6, tối đa 3; sao (star) `r=1` trung bình cũng 17/6 nhưng tối đa
   12 — entity hub kéo theo toàn bộ, và `r=2` trên sao bằng đồ thị đầy đủ:
   mọi thứ. Trung bình che hub; trần phơi nhiễm phải tính theo nút tệ nhất.
10. **Lỗi uỷ quyền nhỏ cộng dồn thành chắc chắn, và giá trị dữ liệu bị
    chụp hôm nay suy giảm theo thời gian.** Tỉ lệ false-accept `1/1000`
    mỗi yêu cầu: 100 yêu cầu đã 9,5% có ít nhất một lần thả sai, 1.000 yêu
    cầu là 63,2%. Đoán mục đích được gán trong 20 mục đích: 1 lần thử
    `1/20`, 5 lần `1/4` — giới hạn số lần thử là một phần của ngân sách.
    Dữ liệu bị chụp (capture-now-decrypt-later) với bán rã độ nhạy 5 năm:
    sau 10/15/20 năm còn `1/4, 1/8, 1/16` giá trị; thu hẹp phong bì nhân
    thêm hệ số của phát hiện 1 lên trên — hai lớp phòng thủ nhân nhau,
    không thay nhau.

## Chạy

```bash
python3 -m unittest discover -s tests -v   # 16 test
python3 benchmarks/bench.py                # 10 bảng census, ~3 giây
```

## English summary

Exact-census lab formalised from the abstract of arXiv:2612.41280
(headless data mediation for agentic access). Findings: workspace
mediation shrinks the exposure envelope multiplicatively in records ×
fields (example factor 3/4000); budgets must count records, not only
answers (100 answers × 1000 records drains a 100k envelope, a 1000-record
budget caps it 100× lower); per-window budgets turn exfiltration into
countable time; without purpose binding a compromised identity reaches
the union of all purposes (mean F(1−2^−P) fields, full union in 51% of
assignments at F=5, P=3); targeted field release beats releasing extra
fields (random 6-of-10 release has utility 1/6 for a 3-field task);
exact inference of a hidden field is knife-edge (27/343 relations at
3×3) but candidate narrowing always happens; Q ≥ n arbitrary parity
queries determine n hidden bits with probability 49% at Q=n=5 (79% at
Q=6), and differencing pairs exist in number n(2^(n−1)−1); colluding
principals reach the union N(1−(1−s/N)^k); semantic-radius release is
broken by hub entities (star graph, r=2 reaches everything, mean hides
the hub); small authorisation error rates compound to near-certainty,
and captured-data value decays multiplicatively with envelope shrinkage.
Stdlib only; 16 tests, 10 benchmark tables.
