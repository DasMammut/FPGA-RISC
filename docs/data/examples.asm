; Arithmetic, memory, loop and call with balanced stack use
LDI r1, 100
LDI r2, 200
ADD r3, r1, r2
STO r3, 16
LDI r4, 16
LDR r5, [r4]
LDI r6, 3
loop:
DEC r6
JNZ loop
CAL subroutine
HLT
subroutine:
PSH r5
LBI 0x1234
POP r7
RET
