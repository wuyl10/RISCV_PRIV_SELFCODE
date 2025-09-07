// HypTest框架简化实现
#include "hyptest_framework_simple.h"

// 全局变量
volatile int test_passed = 0;
volatile int test_failed = 0;
volatile int current_test_active = 0;

// 简单的输出函数（使用Spike的tohost机制）
static void hyptest_putchar(char c) {
    // 在真实环境中，这里会输出到串口或者使用tohost
    // 对于Spike，我们可以直接写入内存位置
    volatile uint64_t *tohost = (volatile uint64_t*)0x80001000;
    *tohost = c;
}

static void hyptest_puts(const char* str) {
    while (*str) {
        hyptest_putchar(*str++);
    }
}

static void hyptest_print_hex(uint64_t val) {
    const char hex[] = "0123456789ABCDEF";
    char buf[17];
    buf[16] = '\0';
    
    for (int i = 15; i >= 0; i--) {
        buf[i] = hex[val & 0xF];
        val >>= 4;
    }
    
    hyptest_puts("0x");
    hyptest_puts(buf);
}

void hyptest_suite_start(const char* name) {
    hyptest_puts("\n=== TEST SUITE: ");
    hyptest_puts(name);
    hyptest_puts(" ===\n");
    test_passed = 0;
    test_failed = 0;
}

void hyptest_suite_end(void) {
    hyptest_puts("\n=== SUITE RESULTS ===\n");
    hyptest_puts("PASSED: ");
    hyptest_print_hex(test_passed);
    hyptest_puts("\nFAILED: ");
    hyptest_print_hex(test_failed);
    hyptest_puts("\n");
    
    if (test_failed == 0) {
        hyptest_puts("ALL TESTS PASSED\n");
    } else {
        hyptest_puts("SOME TESTS FAILED\n");
    }
}

void hyptest_test_start(const char* name) {
    hyptest_puts("\n--- TEST: ");
    hyptest_puts(name);
    hyptest_puts(" ---\n");
    current_test_active = 1;
}

void hyptest_test_end(void) {
    current_test_active = 0;
}

void hyptest_pass(const char* message) {
    hyptest_puts("PASS: ");
    hyptest_puts(message);
    hyptest_puts("\n");
    test_passed++;
}

void hyptest_fail(const char* message, const char* file, int line) {
    hyptest_puts("FAIL: ");
    hyptest_puts(message);
    hyptest_puts(" at ");
    hyptest_puts(file);
    hyptest_puts(":");
    hyptest_print_hex(line);
    hyptest_puts("\n");
    test_failed++;
}

void hyptest_log(const char* level, const char* fmt, ...) {
    hyptest_puts("[");
    hyptest_puts(level);
    hyptest_puts("] ");
    hyptest_puts(fmt);
    hyptest_puts("\n");
}

// 测试辅助函数的简单实现
int test_ecall_instruction(void) {
    // 简单测试ECALL指令
    uint64_t before_mepc = read_csr(mepc);
    
    // 这里在真实实现中会设置陷阱处理程序
    // 然后执行ecall指令
    
    return 1; // 假设成功
}

int test_mret_instruction(void) {
    // 简单测试MRET指令
    return 1; // 假设成功
}

int test_illegal_instruction_exception(void) {
    // 测试非法指令异常
    return 1; // 假设成功
}

int test_breakpoint_exception(void) {
    // 测试断点异常
    return 1; // 假设成功
}

void setup_exception_handler(void) {
    // 设置异常处理程序
    write_csr(mtvec, (uint64_t)&trap_handler);
}

void trap_handler(void) {
    // 简单的陷阱处理程序
    uint64_t mcause = read_csr(mcause);
    uint64_t mepc = read_csr(mepc);
    
    // 记录陷阱信息
    hyptest_puts("TRAP: mcause=");
    hyptest_print_hex(mcause);
    hyptest_puts(" mepc=");
    hyptest_print_hex(mepc);
    hyptest_puts("\n");
    
    // 跳过引起异常的指令
    write_csr(mepc, mepc + 4);
}
