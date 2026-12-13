/* 読み専用モデルを読み取り専用領域に置き、解析器の間で共有する。 */
.section .rodata
.balign 64
.globl mecari_readings
.hidden mecari_readings
mecari_readings:
.incbin "bindings/mecari_readings.bin"
.section .note.GNU-stack,"",@progbits
