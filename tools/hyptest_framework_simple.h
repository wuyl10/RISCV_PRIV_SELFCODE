#ifndef HYPTEST_FRAMEWORK_H
#define HYPTEST_FRAMEWORK_H

#include <stdint.h>
#include <stddef.h>

// CSR定义
#define CSR_MSTATUS     0x300
#define CSR_MISA        0x301
#define CSR_MIE         0x304
#define CSR_MTVEC       0x305
#define CSR_MSCRATCH    0x340
#define CSR_MEPC        0x341
#define CSR_MCAUSE      0x342
#define CSR_MTVAL       0x343
#define CSR_MIP         0x344

#define CSR_SATP        0x180
#define CSR_HSTATUS     0x600

#define CSR_MVENDORID   0xF11
#define CSR_MARCHID     0xF12
#define CSR_MIMPID      0xF13
#define CSR_MHARTID     0xF14

#define CSR_PMPADDR0    0x3B0
#define CSR_PMPCFG0     0x3A0

// MSTATUS位定义
#define MSTATUS_MIE     (1UL << 3)
#define MSTATUS_MPIE    (1UL << 7)
#define MSTATUS_MPP     (3UL << 11)
#define MSTATUS_MPP_M   (3UL << 11)
#define MSTATUS_MPP_S   (1UL << 11)
#define MSTATUS_MPP_U   (0UL << 11)

// MIE位定义
#define MIE_MTIE        (1UL << 7)
#define MIE_MSIE        (1UL << 3)
#define MIE_MEIE        (1UL << 11)

// CSR访问宏
#define read_csr(reg) ({ \
    uint64_t __tmp; \
    asm volatile ("csrr %0, " #reg : "=r"(__tmp)); \
    __tmp; })

#define write_csr(reg, val) ({ \
    asm volatile ("csrw " #reg ", %0" :: "rK"(val)); })

#define swap_csr(reg, val) ({ \
    uint64_t __tmp; \
    asm volatile ("csrrw %0, " #reg ", %1" : "=r"(__tmp) : "rK"(val)); \
    __tmp; })

#define set_csr(reg, bit) ({ \
    uint64_t __tmp; \
    asm volatile ("csrrs %0, " #reg ", %1" : "=r"(__tmp) : "rK"(bit)); \
    __tmp; })

#define clear_csr(reg, bit) ({ \
    uint64_t __tmp; \
    asm volatile ("csrrc %0, " #reg ", %1" : "=r"(__tmp) : "rK"(bit)); \
    __tmp; })

// 测试框架宏
#define TEST_SUITE_START(name) \
    do { \
        hyptest_suite_start(name); \
    } while(0)

#define TEST_SUITE_END() \
    do { \
        hyptest_suite_end(); \
    } while(0)

#define TEST_START(name) \
    do { \
        hyptest_test_start(name); \
    } while(0)

#define TEST_END() \
    do { \
        hyptest_test_end(); \
    } while(0)

#define TEST_ASSERT(condition, message) \
    do { \
        if (!(condition)) { \
            hyptest_fail(message, __FILE__, __LINE__); \
        } else { \
            hyptest_pass(message); \
        } \
    } while(0)

#define LOG_INFO(fmt, ...) \
    hyptest_log("INFO", fmt, ##__VA_ARGS__)

#define LOG_ERROR(fmt, ...) \
    hyptest_log("ERROR", fmt, ##__VA_ARGS__)

// 函数声明
void hyptest_suite_start(const char* name);
void hyptest_suite_end(void);
void hyptest_test_start(const char* name);
void hyptest_test_end(void);
void hyptest_pass(const char* message);
void hyptest_fail(const char* message, const char* file, int line);
void hyptest_log(const char* level, const char* fmt, ...);

// 测试辅助函数
int test_ecall_instruction(void);
int test_mret_instruction(void);
int test_illegal_instruction_exception(void);
int test_breakpoint_exception(void);
void setup_exception_handler(void);
void trap_handler(void);

// 全局变量
extern volatile int test_passed;
extern volatile int test_failed;

#endif // HYPTEST_FRAMEWORK_H
