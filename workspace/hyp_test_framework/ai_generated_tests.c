#include <rvh_test.h>
#include <page_tables.h>

// AI生成的测试函数 - ai_generated_hyp_test
bool ai_generated_hyp_test() {

    TEST_START();
    
    goto_priv(PRIV_M);
    CSRS(CSR_MSTATEEN0, MSTATEEN_C);
    CSRC(CSR_SSTATEEN0, MSTATEEN_C);

    goto_priv(PRIV_HU);
    TEST_SETUP_EXCEPT();
    CSRR(0x801);

    TEST_ASSERT("HU mode access Custom register cause to ILI when mstateen.c=1 sstateen.c=0",
        excpt.triggered == true &&
        excpt.cause == CAUSE_ILI
    ); 

}
