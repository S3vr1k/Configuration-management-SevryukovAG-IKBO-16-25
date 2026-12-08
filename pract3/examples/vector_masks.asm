; Исходный вектор хранится в ячейках 100–106.
ldi r0, 0x1555
store [100], r0
ldi r0, 0x2AAA
store [101], r0
ldi r0, 0x0F0F
store [102], r0
ldi r0, 0x30F0
store [103], r0
ldi r0, 0x1234
store [104], r0
ldi r0, 0x1000
store [105], r0
ldi r0, 0x3333
store [106], r0

; Побитовое НЕ для каждого элемента, результат в 200–206.
load r1, [100]
not [200], r1
load r1, [101]
not [201], r1
load r1, [102]
not [202], r1
load r1, [103]
not [203], r1
load r1, [104]
not [204], r1
load r1, [105]
not [205], r1
load r1, [106]
not [206], r1
