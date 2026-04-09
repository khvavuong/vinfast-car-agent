# Thông số kỹ thuật xe Vinfast

---

# 1. THÔNG SỐ KỸ THUẬT GỐC

## 1.1 Xe điện Vinfast VF 3 & VF 9

| Thông số               | Vinfast VF 3             | Vinfast VF 9             |
| :--------------------- | :----------------------- | :----------------------- |
| **Phân khúc**          | Mini eSUV                | E-SUV (Full-size)        |
| **Kích thước (DxRxC)** | 3.190 x 1.679 x 1.622 mm | 5.118 x 2.000 x 1.721 mm |
| **Chiều dài cơ sở**    | 2.075 mm                 | 3.150 mm                 |
| **Khoảng sáng gầm**    | 191 mm                   | 204 mm                   |
| **Công suất tối đa**   | 32 kW (43 hp)            | 300 kW (402 hp)          |
| **Mô-men xoắn**        | 110 Nm                   | 640 Nm                   |
| **Dung lượng Pin**     | 18.64 kWh (LFP)          | 123 kWh                  |
| **Quãng đường sạc**    | ~210 km (NEDC)           | 485 - 626 km (WLTP)      |
| **Hệ dẫn động**        | Cầu sau (RWD)            | 2 cầu (AWD)              |

---

## 1.2 Xe xăng Vinfast Lux A2.0 & Lux SA2.0

| Thông số               | Vinfast Lux A2.0         | Vinfast Lux SA2.0        |
| :--------------------- | :----------------------- | :----------------------- |
| **Kiểu dáng**          | Sedan hạng E             | SUV hạng E               |
| **Kích thước (DxRxC)** | 4.973 x 1.900 x 1.500 mm | 4.940 x 1.960 x 1.773 mm |
| **Chiều dài cơ sở**    | 2.968 mm                 | 2.933 mm                 |
| **Động cơ**            | 2.0L Turbo               | 2.0L Turbo               |
| **Công suất tối đa**   | 174 - 228 hp             | 228 hp                   |
| **Mô-men xoắn**        | 300 - 350 Nm             | 350 Nm                   |
| **Hộp số**             | ZF 8 cấp tự động         | ZF 8 cấp tự động         |
| **Dẫn động**           | Cầu sau (RWD)            | RWD hoặc AWD             |
| **Số chỗ ngồi**        | 5 chỗ                    | 7 chỗ                    |

---

# 2. ENRICHED DATA

## Vinfast VF 3

```yaml
- name: Vinfast VF 3
  segment: Mini eSUV
  use_case:
    - di chuyển nội đô
    - đi làm hàng ngày
    - xe thứ 2 trong gia đình
  budget_level: thấp
  operating_cost: rất thấp
  fuel_type: điện
  pros:
    - kích thước nhỏ, dễ lái trong đô thị
    - chi phí vận hành thấp
    - gầm cao hơn hatchback
  cons:
    - phạm vi hoạt động hạn chế (~210km)
    - không phù hợp đi xa
    - không gian nhỏ
  safety_level: trung bình
  tech_level: cơ bản
  driving_experience: dễ lái, linh hoạt
  resale_value: trung bình
  target_user:
    - người trẻ
    - người mới lái
    - người sống ở thành phố
  decision_tags:
    - city_driving
    - budget_low
    - easy_parking
    - beginner_friendly
  reasoning: >
    Phù hợp đi nội đô, chi phí thấp, dễ sử dụng.
    Không phù hợp đi xa hoặc gia đình đông người.
```

## Vinfast VF 9

```yaml
- name: Vinfast VF 9
  segment: Full-size E-SUV
  use_case:
  - gia đình đông người
  - đi đường dài
  - xe cao cấp
    budget_level: cao
    operating_cost: thấp
    fuel_type: điện
    pros:
  - không gian rộng (7 chỗ)
  - phạm vi di chuyển dài (500+ km)
  - nhiều công nghệ hiện đại
  - AWD mạnh mẽ
    cons:
  - giá cao
  - kích thước lớn, khó đi phố
  - phụ thuộc hạ tầng sạc
    safety_level: cao
    tech_level: cao
    driving_experience: mạnh mẽ, êm ái
    resale_value: trung bình
    target_user:
  - gia đình lớn
  - người thu nhập cao
    decision_tags:
  - family
  - long_trip
  - premium
  - spacious
    reasoning: >
    Phù hợp cho gia đình đông người, đi xa và cần trải nghiệm cao cấp.
    Không phù hợp cho di chuyển nội đô thường xuyên.
```

## Vinfast Lux A2.0

```yaml
- name: Vinfast Lux A2.0
  segment: Sedan hạng E
  use_case:
    - đi làm
    - đi công tác
    - dịch vụ cao cấp
  budget_level: trung bình - cao
  operating_cost: trung bình
  fuel_type: xăng
  pros:
    - vận hành đầm chắc (RWD)
    - thiết kế sang trọng
    - trải nghiệm lái tốt
    - phù hợp chạy đường trường
  cons:
    - tiêu hao nhiên liệu cao hơn xe nhỏ
    - không phù hợp đường xấu
    - không gian không linh hoạt như SUV
  safety_level: cao
  tech_level: trung bình
  driving_experience: đầm, chắc, thiên về lái
  resale_value: trung bình
  target_user:
    - doanh nhân
    - người thích sedan
  decision_tags:
    - sedan
    - comfort
    - business
    - highway
  reasoning: >
    Phù hợp cho người thích cảm giác lái, sự sang trọng và di chuyển đường dài.
    Không phù hợp nếu cần xe đa dụng hoặc đi địa hình.
```

## Vinfast Lux SA2.0

```yaml
- name: Vinfast Lux SA2.0
  segment: SUV hạng E
  use_case:
    - gia đình
    - đi đường dài
    - đi địa hình nhẹ
  budget_level: trung bình - cao
  operating_cost: cao
  fuel_type: xăng
  pros:
    - không gian rộng (7 chỗ)
    - gầm cao, đi được nhiều loại địa hình
    - động cơ mạnh
    - phù hợp đi xa
  cons:
    - tiêu hao nhiên liệu cao
    - chi phí bảo dưỡng cao hơn sedan
    - kích thước lớn, khó xoay trở trong phố
  safety_level: cao
  tech_level: trung bình
  driving_experience: mạnh mẽ, chắc chắn
  resale_value: trung bình
  target_user:
    - gia đình
    - người thích SUV
  decision_tags:
    - family
    - suv
    - long_trip
    - versatile
  reasoning: >
    Phù hợp cho gia đình cần xe đa dụng, đi xa và địa hình đa dạng.
    Không phù hợp nếu ưu tiên tiết kiệm chi phí vận hành.
```
