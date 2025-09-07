#include <rvh_test.h>
#include <page_tables.h>


#ifdef future
// //当支持double trap时
// TEST_REGISTER(m_double_trap_6);      //要修改.S文件
// TEST_REGISTER(m_double_trap_10);     //要修改.S文件
// TEST_REGISTER(m_double_trap_12);     //要修改.S文件
// TEST_REGISTER(m_double_trap_13);
// TEST_REGISTER(m_double_trap_14);
// TEST_REGISTER(m_double_trap_15);
// TEST_REGISTER(m_double_trap_16);
// TEST_REGISTER(m_double_trap_17);
// TEST_REGISTER(s_double_trap_1);
// TEST_REGISTER(s_double_trap_2);
// TEST_REGISTER(s_double_trap_3);
// TEST_REGISTER(s_double_trap_4);
// TEST_REGISTER(s_double_trap_5);
// TEST_REGISTER(s_double_trap_6);
// TEST_REGISTER(s_double_trap_7);
// TEST_REGISTER(s_double_trap_8);
// TEST_REGISTER(s_double_trap_9);
// TEST_REGISTER(s_double_trap_10);
// TEST_REGISTER(s_double_trap_11);
// TEST_REGISTER(s_double_trap_12);
// TEST_REGISTER(s_double_trap_13);
// TEST_REGISTER(s_double_trap_14);
// TEST_REGISTER(s_double_trap_15);
// TEST_REGISTER(s_double_trap_16);

// // //当支持pointer mask时
// TEST_REGISTER(ssnpm_test_1);
// TEST_REGISTER(ssnpm_test_2);
// TEST_REGISTER(ssnpm_test_3);
// TEST_REGISTER(ssnpm_test_4);
// TEST_REGISTER(ssnpm_test_5); 
// TEST_REGISTER(ssnpm_test_6);
// TEST_REGISTER(ssnpm_test_7);
// TEST_REGISTER(ssnpm_test_8);
// TEST_REGISTER(ssnpm_test_9);
// TEST_REGISTER(ssnpm_test_10);
// TEST_REGISTER(ssnpm_test_11);
// TEST_REGISTER(ssnpm_test_12);
// TEST_REGISTER(ssnpm_test_13);
// TEST_REGISTER(ssnpm_test_14);
// TEST_REGISTER(ssnpm_test_15);
// TEST_REGISTER(ssnpm_test_16);
// TEST_REGISTER(ssnpm_test_17);
// TEST_REGISTER(ssnpm_test_18);
// TEST_REGISTER(ssnpm_test_19);
// TEST_REGISTER(ssnpm_test_20);
// TEST_REGISTER(ssnpm_test_21);
// TEST_REGISTER(ssnpm_test_22);
// TEST_REGISTER(ssnpm_test_23);
// TEST_REGISTER(ssnpm_test_24);
// TEST_REGISTER(ssnpm_test_25);
// TEST_REGISTER(ssnpm_test_26);
// TEST_REGISTER(ssnpm_test_27);
// TEST_REGISTER(ssnpm_test_28);
// TEST_REGISTER(ssnpm_test_29);
// TEST_REGISTER(ssnpm_test_30);
// TEST_REGISTER(ssnpm_test_31);
// TEST_REGISTER(ssnpm_test_32);
// TEST_REGISTER(ssnpm_test_33);
// TEST_REGISTER(ssnpm_test_34);
// TEST_REGISTER(ssnpm_test_35);
// TEST_REGISTER(ssnpm_test_36);
// TEST_REGISTER(ssnpm_test_37);
// TEST_REGISTER(ssnpm_test_38);
// TEST_REGISTER(ssnpm_test_39);
// TEST_REGISTER(ssnpm_test_40);
// TEST_REGISTER(ssnpm_test_41);
// TEST_REGISTER(ssnpm_test_333);
// TEST_REGISTER(smmpm_test_1);
// TEST_REGISTER(smmpm_test_2);
// TEST_REGISTER(smmpm_test_3);
// TEST_REGISTER(smmpm_test_4);
// TEST_REGISTER(smmpm_test_5);
// TEST_REGISTER(smnpm_test_1);
// TEST_REGISTER(smnpm_test_2);
// TEST_REGISTER(smnpm_test_3);
// TEST_REGISTER(smnpm_test_4);
// TEST_REGISTER(smnpm_test_5);


// //l1-cache 用的写回法：cache写命中则不立即写入主存（除非此块被换出）
// TEST_REGISTER(svpbmt_test_1);
// TEST_REGISTER(svpbmt_test_2);
// TEST_REGISTER(svpbmt_test_3);
// TEST_REGISTER(svpbmt_test_4);
// TEST_REGISTER(svpbmt_test_5);       //需要单独跑香山
// TEST_REGISTER(svpbmt_test_6);
// TEST_REGISTER(svpbmt_test_7);
// TEST_REGISTER(svpbmt_test_8);
// TEST_REGISTER(svpbmt_test_9);
// TEST_REGISTER(svpbmt_test_10);
// TEST_REGISTER(svpbmt_test_11);       //需要单独跑香山
// TEST_REGISTER(svpbmt_test_12);      //有问题，要修改
// TEST_REGISTER(svpbmt_test_13);       //需要单独跑香山
// TEST_REGISTER(svpbmt_test_14);

#endif

// TEST_REGISTER(stateen_C_test_1); 
// TEST_REGISTER(stateen_C_test_2);
// TEST_REGISTER(ai_generated_hyp_test); 
// TEST_REGISTER(stateen_C_test_3); 
// TEST_REGISTER(stateen_C_test_4);   
// TEST_REGISTER(stateen_C_test_5); 
// TEST_REGISTER(stateen_C_test_6); 
// TEST_REGISTER(stateen_C_test_7); 
// TEST_REGISTER(stateen_SE0_test_1); 
// TEST_REGISTER(stateen_SE0_test_2); 
// TEST_REGISTER(stateen_SE0_test_3); 
// TEST_REGISTER(stateen_SE0_test_4); 
// TEST_REGISTER(stateen_ENVCFG_test_1); 
// TEST_REGISTER(stateen_ENVCFG_test_2); 
// TEST_REGISTER(stateen_ENVCFG_test_3); 
// TEST_REGISTER(stateen_test_1); 
// TEST_REGISTER(cycle_test_1);
// TEST_REGISTER(cycle_test_2);
// TEST_REGISTER(cycle_test_3);
// TEST_REGISTER(cycle_test_4);
// TEST_REGISTER(cycle_test_5);
// TEST_REGISTER(cycle_test_6);
// TEST_REGISTER(instret_test_1);
// TEST_REGISTER(instret_test_2);
// TEST_REGISTER(instret_test_3);
// TEST_REGISTER(instret_test_4);
// TEST_REGISTER(instret_test_5);
// TEST_REGISTER(instret_test_6);
// TEST_REGISTER(time_test_1);
// TEST_REGISTER(time_test_2);
// TEST_REGISTER(time_test_3);
// TEST_REGISTER(time_test_4);
// TEST_REGISTER(time_test_5);
// TEST_REGISTER(time_test_6);
// TEST_REGISTER(HPM_test_1);
// TEST_REGISTER(HPM_test_2);
// TEST_REGISTER(HPM_test_3);
// TEST_REGISTER(timecmp_test);
// TEST_REGISTER(timecmp_test_1);
// TEST_REGISTER(timecmp_test_2);
// TEST_REGISTER(timecmp_test_3);
// TEST_REGISTER(timecmp_test_4);
// TEST_REGISTER(timecmp_test_5);
// TEST_REGISTER(instruction_access_fault_7);
// TEST_REGISTER(instruction_access_fault_6);
// TEST_REGISTER(instruction_access_fault_5);
// TEST_REGISTER(instruction_access_fault_4);
// TEST_REGISTER(instruction_access_fault_3);
// TEST_REGISTER(instruction_access_fault_2);
// TEST_REGISTER(instruction_access_fault_1);
// TEST_REGISTER(store_access_fault_7);
// TEST_REGISTER(store_access_fault_6);
// TEST_REGISTER(store_access_fault_5);
// TEST_REGISTER(store_access_fault_4);
// TEST_REGISTER(store_access_fault_3);
// TEST_REGISTER(store_access_fault_2);
// TEST_REGISTER(store_access_fault_1);
// TEST_REGISTER(amo_access_fault_7);
// TEST_REGISTER(amo_access_fault_6);
// TEST_REGISTER(amo_access_fault_5); 
// TEST_REGISTER(amo_access_fault_4);
// TEST_REGISTER(amo_access_fault_3);
// TEST_REGISTER(amo_access_fault_2);
// TEST_REGISTER(amo_access_fault_1);
// TEST_REGISTER(load_access_fault_7);
// TEST_REGISTER(load_access_fault_6);
// TEST_REGISTER(load_access_fault_5);
// TEST_REGISTER(load_access_fault_4);
// TEST_REGISTER(load_access_fault_3);
// TEST_REGISTER(load_access_fault_2);
// TEST_REGISTER(load_access_fault_1);
// TEST_REGISTER(priv_change_8);    
// TEST_REGISTER(priv_change_7);   
// TEST_REGISTER(priv_change_6);    
// TEST_REGISTER(priv_change_5);    
// TEST_REGISTER(priv_change_4);    
// TEST_REGISTER(priv_change_3);   
// TEST_REGISTER(priv_change_2);    
// TEST_REGISTER(priv_change_1); 
// TEST_REGISTER(illegal_except_2);
// TEST_REGISTER(illegal_except_4);
// TEST_REGISTER(illegal_except_5);
// TEST_REGISTER(illegal_except_6);
// TEST_REGISTER(illegal_except_8);
// TEST_REGISTER(illegal_except_9);
// TEST_REGISTER(illegal_except_10);
// TEST_REGISTER(illegal_except_12);
// TEST_REGISTER(illegal_except_1);
// TEST_REGISTER(illegal_except_11);
// TEST_REGISTER(illegal_except_7);
// TEST_REGISTER(illegal_except_3);
// TEST_REGISTER(load_page_fault_1);
// TEST_REGISTER(store_page_fault_2);
// TEST_REGISTER(wfi_exception_tests_1);
// TEST_REGISTER(wfi_exception_tests_2);
// TEST_REGISTER(wfi_exception_tests_3);
// TEST_REGISTER(wfi_exception_tests_4);
// TEST_REGISTER(wfi_exception_tests_5);
// TEST_REGISTER(wfi_exception_tests_6);
// TEST_REGISTER(wfi_exception_tests_7);
// TEST_REGISTER(wfi_exception_tests_8);
// TEST_REGISTER(wfi_exception_tests_9);
// TEST_REGISTER(wfi_exception_tests_10);
// TEST_REGISTER(wfi_exception_tests_11);
// TEST_REGISTER(wfi_exception_tests_12);
// TEST_REGISTER(tinst_tests_pf);
// TEST_REGISTER(random_instruction_tests);
// TEST_REGISTER(ebreak_tests_1);
// TEST_REGISTER(ebreak_tests_2);
// TEST_REGISTER(ebreak_tests_3);
// TEST_REGISTER(amo_page_fault_1);
// TEST_REGISTER(amo_page_fault_2);
// TEST_REGISTER(amo_page_fault_3);
// TEST_REGISTER(store_page_fault_1);
// TEST_REGISTER(store_page_fault_3);
// TEST_REGISTER(load_page_fault_2);
// TEST_REGISTER(load_page_fault_3);
// TEST_REGISTER(addr_unaligned);
// TEST_REGISTER(two_stage_translation_1);   
// TEST_REGISTER(mtvec_test_1);
// TEST_REGISTER(mtvec_test_2);
// TEST_REGISTER(mtvec_test_3);
// TEST_REGISTER(mtvec_test_4);
// TEST_REGISTER(mtvec_test_5);
// TEST_REGISTER(mtvec_test_6);
// TEST_REGISTER(mtvec_test_7);
// TEST_REGISTER(stvec_test_1);
// TEST_REGISTER(stvec_test_2);
// TEST_REGISTER(stvec_test_3);
// TEST_REGISTER(mnret_test_1);      //要修改.S文件
// TEST_REGISTER(m_double_trap_11); 
// TEST_REGISTER(mnret_test_2);
// TEST_REGISTER(rnnmi_handler);
// TEST_REGISTER(script_test);
// TEST_REGISTER(pmp_granularity_test);
// TEST_REGISTER(smrnmi_test_1);    //要修改.S文件
// TEST_REGISTER(smrnmi_test_2);
// TEST_REGISTER(mix_instruction_1);
// TEST_REGISTER(mix_instruction_2);
// TEST_REGISTER(pma_csr_test);

// ====== AI生成的特权指令测试 - 基础稳定版本 ======
TEST_REGISTER(ai_test_mret_instruction);
TEST_REGISTER(ai_test_sret_instruction);
TEST_REGISTER(ai_test_sfence_vma_instruction);
TEST_REGISTER(ai_test_wfi_instruction);
TEST_REGISTER(ai_test_ecall_instruction);
TEST_REGISTER(ai_test_ebreak_instruction);

// ====== AI生成的特权指令边界条件和组合测试 - 基础稳定版本 ======
TEST_REGISTER(ai_test_privilege_boundary_conditions);
TEST_REGISTER(ai_test_csr_access_combinations);
TEST_REGISTER(ai_test_exception_handling_combinations);
TEST_REGISTER(ai_test_instruction_privilege_combinations);
TEST_REGISTER(ai_test_memory_management_combinations);

// ====== AI生成的高级测试 ======
TEST_REGISTER(ai_test_mstatus_complex_fields);
TEST_REGISTER(ai_test_csr_privilege_violations);
TEST_REGISTER(ai_test_exception_nesting_priority);
TEST_REGISTER(ai_test_memory_protection_edge_cases);
TEST_REGISTER(ai_test_interrupt_timer_edge_cases);
TEST_REGISTER(ai_test_performance_counter_edge_cases);
TEST_REGISTER(ai_test_address_alignment_errors);
TEST_REGISTER(ai_test_csr_write_protection);
TEST_REGISTER(ai_test_privilege_transition_edge_cases);
TEST_REGISTER(ai_test_virtual_memory_edge_cases);
TEST_REGISTER(ai_test_debug_trace_edge_cases);

//ai编写：模块为test_register
