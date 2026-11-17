# Cập nhật: nhân vật 3D chưa đạt mẫu đã duyệt

Chủ dự án đã duyệt ảnh mẫu và bố trí phòng, nhưng đã loại nhân vật 3D vì không giống ảnh mẫu. Các thử nghiệm sửa tiếp theo cũng chưa đạt ở góc nghiêng. Không coi các ảnh render thử là bản nhân vật hoàn thiện. Chưa xuất nhân vật sang Unity. Xem [trạng thái chỉnh nhân vật](character-rework/STATUS.md).

# Phòng ngủ V2 — bộ mẫu chờ duyệt

Phạm vi vẫn chỉ là bước 1: phòng, nhân vật và góc camera. Chưa làm gameplay, chưa thay bản Unity hiện tại bằng mô hình hoàn thiện.

## Nhân vật theo ảnh mới

![Mẫu nhân vật](images/character.png)

Giữ tóc ngắn rẽ lệch, kính đen hình chữ nhật, má đầy vừa và nụ cười nhẹ theo ảnh người dùng cung cấp. Thân hình khoảng 80 kg và bụng bia nhô nhẹ là yêu cầu tạo hình do người dùng chỉ định, không phải ước lượng cân nặng từ ảnh. Áo choàng màu kem, dép xanh sage. Mẫu nhân vật gầy tóc dài trước đó đã bị thay thế.

Đây là ảnh tham chiếu để dựng hình, chưa phải mesh 3D, chưa rig và chưa thể chứng minh độ giống ở góc nghiêng hoặc phía sau. Cần kiểm tra thêm các góc đó khi dựng mặt.

## Bộ đồ nội thất

![Bốn mẫu chờ duyệt](images/reference-contact-sheet.png)

- Bàn: cạnh bo, ngăn kéo riêng, chân có cấu tạo rõ; gương thu nhỏ và đặt lệch trái để không che mặt.
- Ghế: chiều cao mặt ngồi 0,46 m; tựa cong, chân và thanh giằng rõ, không tay vịn.
- Giường: khung gỗ, đầu giường bọc vải, đệm, gối và chăn tách riêng.
- Vật phụ dự kiến dựng trực tiếp: đèn có chân đỡ, cây có thân/lá, điện thoại, chai mẫu; giới hạn số lượng để cảnh dễ đọc.

## Bố trí và kiến trúc

![Sơ đồ phòng](plans/lower-room.png)

Phòng dự kiến rộng 6,8 × sâu 4,8 × cao 3 m. Trên sơ đồ: cây và cửa sổ ở trái phía sau; giường và tủ đèn ở phải; nhân vật và bàn ở giữa lệch trái; cửa phòng ở bên trái phía trước. Duy trì khoảng trống quanh ghế và đường phục vụ rộng 0,8 m.

Sơ đồ được chiếu từ các mesh nghiên cứu bố trí trong Blender, không phải hình chữ nhật thay cho toàn bộ vật thể. Phần người trong sơ đồ chỉ là thể tích dành chỗ cho tư thế ngồi, không phải mesh khuôn mặt cuối cùng.

[Sơ đồ trần](plans/reflected-ceiling.png) · [Mặt đứng phía sau](plans/back-elevation.png) · [Cửa và cửa sổ](masks/opening-contact-sheet.png) · [Tệp nghiên cứu Blender](plans/function-layout-study.blend)

Cửa phòng 0,9 × 2,1 m mở sang hành lang; đây là phòng ngủ riêng cho game camera cố định nên không dùng tiêu chuẩn lối vào công cộng rộng 2,4 m. Cửa sổ 1,4 × 1,35 m, bậu cao 1,125 m, có chiều dày tường 0,18 m và cảnh đêm phía ngoài. Mesh nghiên cứu đã khoét cửa bằng Boolean; mask là bản đề xuất chờ duyệt, dung sai viền ảnh phải được đối chiếu trước Form.

Giữ tường và trần trong cấu trúc kiểm tra; chỉ ẩn tường phía camera và trần khi dùng góc nhìn điện ảnh từ ngoài phòng. Không tạo đường đi giả cho người chơi. Góc chính dự kiến 1600 × 900, phối cảnh 40°, tập trung mặt và hai tay; giường và cây không cạnh tranh với nhân vật.

## Trạng thái và hướng dựng

Blender đã xuất ba hình chiếu nghiên cứu; bộ ảnh mẫu, prompt và các manifest được lưu tại đây. Chưa có phê duyệt Function, mesh hoàn thiện, kiểm tra Form, xuất Unity V2 hay bản WebGL.

`validate_room.py --gate function` đã chạy. Kết quả vẫn FAIL vì chưa có phê duyệt ảnh/bố trí và chưa có ngân sách/giá cho đường Meshy bắt buộc trong skill. Không đổi trạng thái thành approved để làm cho kiểm tra qua.

Hiện không có `MESHY_API_KEY`; không gửi ảnh lên Meshy hoặc tiêu credit. Trang giá chính thức đã được kiểm tra nhưng không liệt kê meshy-5 mà skill yêu cầu, nên không tự suy đoán giá. Đề xuất xin phép chuyển phần tài sản sang dựng thủ công bằng Blender theo bộ mẫu đã duyệt, giữ các bước kiểm tra bố cục, bề mặt, Boolean, tiếp xúc và góc camera của skill.

Chờ chủ dự án duyệt: (1) khuôn mặt/dáng người mới, (2) bộ bàn/ghế/giường, (3) bố trí phòng và lỗ mở, (4) dùng Blender thủ công thay cho đường Meshy trả phí. Chưa được dựng gameplay bước 2.

## Ràng buộc chi phí đã chốt

Người dùng xác nhận đây là project môn học và yêu cầu không phát sinh chi phí. Ngân sách dịch vụ là 0 đồng; không Meshy, không tạo ảnh AI tiêu credit, không mua asset, không thuê hosting/build trả phí. Chọn dựng mesh thủ công bằng Blender và dùng Unity Personal hiện có. Yêu cầu người dùng này thay thế đường Meshy trả phí trong skill; không có nghĩa bộ mẫu hoặc bố trí đã được duyệt. Xem `cost-policy.json`.
