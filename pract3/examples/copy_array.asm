; Исходный массив [41, 0, 1024] в ячейках 10–12.
ldi r0, 41
store [10], r0
ldi r0, 0
store [11], r0
ldi r0, 1024
store [12], r0

; Копирование через r1 в ячейки 20–22.
load r1, [10]
store [20], r1
load r1, [11]
store [21], r1
load r1, [12]
store [22], r1
