# 简单的启动文件
.section .text.init
.global _start

_start:
    # 设置栈指针
    la sp, _stack_top
    
    # 清零BSS段
    la t0, _bss_start
    la t1, _bss_end
clear_bss:
    beq t0, t1, bss_done
    sd zero, 0(t0)
    addi t0, t0, 8
    j clear_bss
bss_done:

    # 跳转到main函数
    call main
    
    # 测试结束，进入无限循环
    j .

.section .bss
.align 3
_stack:
    .space 4096
_stack_top:

.section .data
_bss_start:
    .quad __bss_start__
_bss_end:
    .quad __bss_end__
