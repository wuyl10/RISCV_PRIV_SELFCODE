#include <rvh_test.h>
#include <csrs.h> 

bool time_test_1() {


    //当mcounteren.TM=0时，hu/vu/hs/vs 不可访问time寄存器

    TEST_START();    
    goto_priv(PRIV_M);
    CSRC(CSR_MCOUNTEREN, HCOUNTEREN_TM);


    goto_priv(PRIV_HU);

    TEST_SETUP_EXCEPT();
    CSRR(CSR_TIME);

    TEST_ASSERT("hu access to time casuses illegal instruction exception when mcounteren.tm=0",
        excpt.triggered == true &&
        excpt.cause == CAUSE_ILI
    );

    goto_priv(PRIV_HS);

    TEST_SETUP_EXCEPT();
    CSRR(CSR_TIME);

    TEST_ASSERT("hs access to time casuses illegal instruction exception when mcounteren.tm=0",
        excpt.triggered == true &&
        excpt.cause == CAUSE_ILI
    );
    

}

bool time_test_2() {

    //当mcounteren.TM=1时，hs 可访问time寄存器

    TEST_START();    
    goto_priv(PRIV_M);
    CSRS(CSR_MCOUNTEREN, HCOUNTEREN_TM);

    goto_priv(PRIV_HS);

    TEST_SETUP_EXCEPT();
    CSRR(CSR_TIME);

    TEST_ASSERT("hs access to time successful when mcounteren.tm=1",
        excpt.triggered == false
    );
    TEST_END(); 
}

bool time_test_3() {

    //当mcounteren.TM=1,scounteren=0时，hu 不可访问time寄存器

    TEST_START();    
    goto_priv(PRIV_M);
    CSRC(CSR_SCOUNTEREN, HCOUNTEREN_TM); 
    CSRS(CSR_MCOUNTEREN, HCOUNTEREN_TM); 

    goto_priv(PRIV_HU);

    TEST_SETUP_EXCEPT();
    CSRR(CSR_TIME);

    TEST_ASSERT("hu access to time casuses illegal instruction exception when mcounteren.TM=1,scounteren.tm=0",
        excpt.triggered == true &&
        excpt.cause == CAUSE_ILI
    );

    TEST_END(); 
}

bool time_test_4() {


    //当mcounteren.TM=1,scounteren=1时，hu 可访问time寄存器
    
    TEST_START();    
    goto_priv(PRIV_M);
    CSRS(CSR_SCOUNTEREN, HCOUNTEREN_TM); 
    CSRS(CSR_MCOUNTEREN, HCOUNTEREN_TM); 

    goto_priv(PRIV_HU);

    TEST_SETUP_EXCEPT();
    CSRR(CSR_TIME);

    TEST_ASSERT("hu access to time successful when mcounteren.tm=1 scounteren.tm=1",
        excpt.triggered == false
    );

    TEST_END(); 
}


bool time_test_5() {

    //当mcounteren.TM=1,scounteren=0时，hu不可访问time寄存器


    TEST_START();    
    goto_priv(PRIV_M);
    CSRS(CSR_MCOUNTEREN, HCOUNTEREN_TM); 
    CSRC(CSR_SCOUNTEREN, HCOUNTEREN_TM); 

    goto_priv(PRIV_HU);

    TEST_SETUP_EXCEPT();
    CSRR(CSR_TIME);

    TEST_ASSERT("hu access to time casuses illegal instruction exception when mcounteren.tm=1 scounteren.tm=0",
        excpt.triggered == true &&
        excpt.cause == CAUSE_ILI
    );

    TEST_END(); 
}

bool time_test_6() {

    //当mcounteren.TM=0,hcounteren=0,scounteren=0时，m可访问time寄存器


    TEST_START();    
    goto_priv(PRIV_M);
    CSRC(CSR_MCOUNTEREN, HCOUNTEREN_TM); 
    CSRC(CSR_SCOUNTEREN, HCOUNTEREN_TM); 


    TEST_SETUP_EXCEPT();
    CSRR(CSR_TIME);

    TEST_ASSERT("M access to time successful exception when mcounteren.tm=0 scounteren.tm=0",
        excpt.triggered == false
    );

}

bool cycle_test_1() {


    //当mcounteren.CY=0时，hu/vu/hs/vs 不可访问cycle寄存器

    TEST_START();    
    goto_priv(PRIV_M);
    CSRC(CSR_MCOUNTEREN, HCOUNTEREN_CY);


    goto_priv(PRIV_HU);

    TEST_SETUP_EXCEPT();
    CSRR(CSR_CYCLE);

    TEST_ASSERT("hu access to cycle casuses illegal instruction exception when mcounteren.CY=0",
        excpt.triggered == true &&
        excpt.cause == CAUSE_ILI
    );

    goto_priv(PRIV_HS);

    TEST_SETUP_EXCEPT();
    CSRR(CSR_CYCLE);

    TEST_ASSERT("hs access to cycle casuses illegal instruction exception when mcounteren.CY=0",
        excpt.triggered == true &&
        excpt.cause == CAUSE_ILI
    );
    

}

bool cycle_test_2() {

    //当mcounteren.CY=1时，hs 可访问cycle寄存器

    TEST_START();    
    goto_priv(PRIV_M);
    CSRS(CSR_MCOUNTEREN, HCOUNTEREN_CY);

    goto_priv(PRIV_HS);

    TEST_SETUP_EXCEPT();
    CSRR(CSR_CYCLE);

    TEST_ASSERT("hs access to cycle successful when mcounteren.CY=1",
        excpt.triggered == false
    );
    TEST_END(); 
}

bool cycle_test_3() {

    //当mcounteren.CY=1,scounteren=0时，hu 不可访问cycle寄存器

    TEST_START();    
    goto_priv(PRIV_M);
    CSRC(CSR_SCOUNTEREN, HCOUNTEREN_CY); 
    CSRS(CSR_MCOUNTEREN, HCOUNTEREN_CY); 

    goto_priv(PRIV_HU);

    TEST_SETUP_EXCEPT();
    CSRR(CSR_CYCLE);

    TEST_ASSERT("hu access to cycle casuses illegal instruction exception when mcounteren.CY=1,scounteren.CY=0",
        excpt.triggered == true &&
        excpt.cause == CAUSE_ILI
    );

    TEST_END(); 
}

bool cycle_test_4() {


    //当mcounteren.CY=1,scounteren=1时，hu 可访问cycle寄存器
    
    TEST_START();    
    goto_priv(PRIV_M);
    CSRS(CSR_SCOUNTEREN, HCOUNTEREN_CY); 
    CSRS(CSR_MCOUNTEREN, HCOUNTEREN_CY); 

    goto_priv(PRIV_HU);

    TEST_SETUP_EXCEPT();
    CSRR(CSR_CYCLE);

    TEST_ASSERT("hu access to cycle successful when mcounteren.CY=1 scounteren.CY=1",
        excpt.triggered == false
    );

    TEST_END(); 
}

bool cycle_test_5() {

    //当mcounteren.CY=1,scounteren=0时，hu不可访问cycle寄存器


    TEST_START();    
    goto_priv(PRIV_M);
    CSRS(CSR_MCOUNTEREN, HCOUNTEREN_CY); 
    CSRC(CSR_SCOUNTEREN, HCOUNTEREN_CY); 

    goto_priv(PRIV_HU);

    TEST_SETUP_EXCEPT();
    CSRR(CSR_CYCLE);

    TEST_ASSERT("hu access to cycle casuses illegal instruction exception when mcounteren.CY=1 scounteren.CY=0",
        excpt.triggered == true &&
        excpt.cause == CAUSE_ILI
    );

    TEST_END(); 
}

bool cycle_test_6() {

    //当mcounteren.CY=0,scounteren=0时，m可访问cycle寄存器


    TEST_START();    
    goto_priv(PRIV_M);
    CSRC(CSR_MCOUNTEREN, HCOUNTEREN_CY); 
    CSRC(CSR_SCOUNTEREN, HCOUNTEREN_CY); 


    TEST_SETUP_EXCEPT();
    CSRR(CSR_CYCLE);

    TEST_ASSERT("M access to cycle successful exception when mcounteren.cy=1 scounteren.cy=0",
        excpt.triggered == false
    );

}

bool instret_test_1() {


    //当mcounteren.IR=0时，hu/vu/hs/vs 不可访问instret寄存器

    TEST_START();    
    goto_priv(PRIV_M);
    CSRC(CSR_MCOUNTEREN, HCOUNTEREN_IR);


    goto_priv(PRIV_HU);

    TEST_SETUP_EXCEPT();
    CSRR(CSR_INSTRET);

    TEST_ASSERT("hu access to instret casuses illegal instruction exception when mcounteren.IR=0",
        excpt.triggered == true &&
        excpt.cause == CAUSE_ILI
    );

    goto_priv(PRIV_HS);

    TEST_SETUP_EXCEPT();
    CSRR(CSR_INSTRET);

    TEST_ASSERT("hs access to instret casuses illegal instruction exception when mcounteren.IR=0",
        excpt.triggered == true &&
        excpt.cause == CAUSE_ILI
    );

    

}

bool instret_test_2() {

    //当mcounteren.IR=1时，hs 可访问instret寄存器

    TEST_START();    
    goto_priv(PRIV_M);
    CSRS(CSR_MCOUNTEREN, HCOUNTEREN_IR);

    goto_priv(PRIV_HS);

    TEST_SETUP_EXCEPT();
    CSRR(CSR_INSTRET);

    TEST_ASSERT("hs access to instret successful when mcounteren.IR=1",
        excpt.triggered == false
    );
    TEST_END(); 
}

bool instret_test_3() {

    //当mcounteren.IR=1,scounteren=0时，hu 不可访问instret寄存器

    TEST_START();    
    goto_priv(PRIV_M);
    CSRC(CSR_SCOUNTEREN, HCOUNTEREN_IR); 
    CSRS(CSR_MCOUNTEREN, HCOUNTEREN_IR); 

    goto_priv(PRIV_HU);

    TEST_SETUP_EXCEPT();
    CSRR(CSR_INSTRET);

    TEST_ASSERT("hu access to instret casuses illegal instruction exception when mcounteren.IR=1,scounteren.IR=0",
        excpt.triggered == true &&
        excpt.cause == CAUSE_ILI
    );

    TEST_END(); 
}

bool instret_test_4() {


    //当mcounteren.IR=1,scounteren=1时，hu 可访问instret寄存器
    
    TEST_START();    
    goto_priv(PRIV_M);
    CSRS(CSR_SCOUNTEREN, HCOUNTEREN_IR); 
    CSRS(CSR_MCOUNTEREN, HCOUNTEREN_IR); 

    goto_priv(PRIV_HU);

    TEST_SETUP_EXCEPT();
    CSRR(CSR_INSTRET);

    TEST_ASSERT("hu access to instret successful when mcounteren.IR=1 scounteren.IR=1",
        excpt.triggered == false
    );

    TEST_END(); 
}


bool instret_test_5() {

    //当mcounteren.IR=1,scounteren=0时，hu不可访问instret寄存器


    TEST_START();    
    goto_priv(PRIV_M);
    CSRS(CSR_MCOUNTEREN, HCOUNTEREN_IR); 
    CSRC(CSR_SCOUNTEREN, HCOUNTEREN_IR); 

    goto_priv(PRIV_HU);

    TEST_SETUP_EXCEPT();
    CSRR(CSR_INSTRET);

    TEST_ASSERT("hu access to instret casuses illegal instruction exception when mcounteren.IR=1 scounteren.IR=0",
        excpt.triggered == true &&
        excpt.cause == CAUSE_ILI
    );

    TEST_END(); 
}


bool instret_test_6() {

    //当mcounteren.IR=0,hcounteren=0,scounteren=0时，m可访问INSTRET寄存器


    TEST_START();    
    goto_priv(PRIV_M);
    CSRC(CSR_MCOUNTEREN, HCOUNTEREN_IR); 
    CSRC(CSR_SCOUNTEREN, HCOUNTEREN_IR); 


    TEST_SETUP_EXCEPT();
    CSRR(CSR_INSTRET);

    TEST_ASSERT("M access to INSTRET successful exception when mcounteren.IR=1 scounteren.IR=0",
        excpt.triggered == false
    );

}


bool HPM_test_1(){
    TEST_START();    
    CSRC(CSR_MCOUNTEREN, HCOUNTEREN_TM); 
    CSRC(CSR_SCOUNTEREN, HCOUNTEREN_TM); 
    CSRC(CSR_MCOUNTEREN, HCOUNTEREN_IR); 
    CSRC(CSR_SCOUNTEREN, HCOUNTEREN_IR); 
    CSRC(CSR_MCOUNTEREN, HCOUNTEREN_CY); 
    CSRC(CSR_SCOUNTEREN, HCOUNTEREN_CY); 
    CSRC(CSR_MCOUNTEREN, HCOUNTEREN_IR); 
    CSRC(CSR_SCOUNTEREN, HCOUNTEREN_IR); 
    CSRC(CSR_MCOUNTEREN, HCOUNTEREN_IR); 
    CSRC(CSR_SCOUNTEREN, HCOUNTEREN_IR); 
    CSRC(CSR_MCOUNTEREN, HCOUNTEREN(3)); 
    CSRC(CSR_SCOUNTEREN, HCOUNTEREN(3)); 

    goto_priv(PRIV_HU);
    TEST_SETUP_EXCEPT();
    CSRR(CSR_TIME);

    TEST_ASSERT("hu access to time casuses illegal instruction exception when mcounteren.tm=0 and scounteren.tm=0",
        excpt.triggered == true &&
        excpt.cause == CAUSE_ILI
    );

    TEST_SETUP_EXCEPT();
    CSRR(CSR_INSTRET);

    TEST_ASSERT("hu access to instret casuses illegal instruction exception when mcounteren.IR=0 scounteren.IR=0",
        excpt.triggered == true &&
        excpt.cause == CAUSE_ILI
    );

    TEST_SETUP_EXCEPT();
    CSRR(CSR_CYCLE);

    TEST_ASSERT("hu access to cycle casuses illegal instruction exception when mcounteren.CY=0 scounteren.CY=0",
        excpt.triggered == true &&
        excpt.cause == CAUSE_ILI
    );

    TEST_SETUP_EXCEPT();
    CSRR(CSR_HPMCOUNTER3);

    TEST_ASSERT("hu access to hpmcounter3 casuses illegal instruction exception when mcounteren.hpm3=0 scounteren.hpm3=0",
        excpt.triggered == true &&
        excpt.cause == CAUSE_ILI
    );

}

bool HPM_test_2(){
    TEST_START();    
    CSRS(CSR_MCOUNTEREN, HCOUNTEREN_TM); 
    CSRC(CSR_SCOUNTEREN, HCOUNTEREN_TM); 
    CSRS(CSR_MCOUNTEREN, HCOUNTEREN_IR); 
    CSRC(CSR_SCOUNTEREN, HCOUNTEREN_IR); 
    CSRS(CSR_MCOUNTEREN, HCOUNTEREN_CY); 
    CSRC(CSR_SCOUNTEREN, HCOUNTEREN_CY); 
    CSRS(CSR_MCOUNTEREN, HCOUNTEREN_IR); 
    CSRC(CSR_SCOUNTEREN, HCOUNTEREN_IR); 
    CSRS(CSR_MCOUNTEREN, HCOUNTEREN_IR); 
    CSRC(CSR_SCOUNTEREN, HCOUNTEREN_IR); 
    CSRS(CSR_MCOUNTEREN, HCOUNTEREN(3)); 
    CSRC(CSR_SCOUNTEREN, HCOUNTEREN(3)); 

    goto_priv(PRIV_HU);
    TEST_SETUP_EXCEPT();
    CSRR(CSR_TIME);

    TEST_ASSERT("hu access to time casuses illegal instruction exception when mcounteren.tm=1 and scounteren.tm=0",
        excpt.triggered == true &&
        excpt.cause == CAUSE_ILI
    );

    TEST_SETUP_EXCEPT();
    CSRR(CSR_INSTRET);

    TEST_ASSERT("hu access to instret casuses illegal instruction exception when mcounteren.IR=1 scounteren.IR=0",
        excpt.triggered == true &&
        excpt.cause == CAUSE_ILI
    );

    TEST_SETUP_EXCEPT();
    CSRR(CSR_CYCLE);

    TEST_ASSERT("hu access to cycle casuses illegal instruction exception when mcounteren.CY=1 scounteren.CY=0",
        excpt.triggered == true &&
        excpt.cause == CAUSE_ILI
    );

    TEST_SETUP_EXCEPT();
    CSRR(CSR_HPMCOUNTER3);

    TEST_ASSERT("hu access to hpmcounter3 casuses illegal instruction exception when mcounteren.hpm3=1 scounteren.hpm3=0",
        excpt.triggered == true &&
        excpt.cause == CAUSE_ILI
    );

}


bool HPM_test_3(){
    TEST_START();    

    CSRS(CSR_MCOUNTEREN, HCOUNTEREN_TM); 
    CSRS(CSR_SCOUNTEREN, HCOUNTEREN_TM); 
    CSRS(CSR_MCOUNTEREN, HCOUNTEREN_IR); 
    CSRS(CSR_SCOUNTEREN, HCOUNTEREN_IR); 
    CSRS(CSR_MCOUNTEREN, HCOUNTEREN_CY); 
    CSRS(CSR_SCOUNTEREN, HCOUNTEREN_CY); 
    CSRS(CSR_MCOUNTEREN, HCOUNTEREN_IR); 
    CSRS(CSR_SCOUNTEREN, HCOUNTEREN_IR); 
    CSRS(CSR_MCOUNTEREN, HCOUNTEREN_IR); 
    CSRS(CSR_SCOUNTEREN, HCOUNTEREN_IR); 
    CSRS(CSR_MCOUNTEREN, HCOUNTEREN(3)); 
    CSRS(CSR_SCOUNTEREN, HCOUNTEREN(3)); 

    goto_priv(PRIV_HU);
    TEST_SETUP_EXCEPT();
    CSRR(CSR_TIME);

    TEST_ASSERT("hu access to time successful when mcounteren.tm=1 and scounteren.tm=1",
        excpt.triggered == false
    );

    TEST_SETUP_EXCEPT();
    CSRR(CSR_INSTRET);

    TEST_ASSERT("hu access to instret successful when mcounteren.IR=1 scounteren.IR=1",
        excpt.triggered == false
    );

    TEST_SETUP_EXCEPT();
    CSRR(CSR_CYCLE);

    TEST_ASSERT("hu access to cycle successful when mcounteren.CY=1 scounteren.CY=1",
        excpt.triggered == false
    );

    TEST_SETUP_EXCEPT();
    CSRR(CSR_HPMCOUNTER3);
    TEST_ASSERT("hu access to hpmcounter3 successful when mcounteren.hpm3=1 scounteren.hpm3=1",
        excpt.triggered == false
    );

}

bool timecmp_test(){

    TEST_START();
    
    goto_priv(PRIV_M);
    CSRS(CSR_MCOUNTEREN, HCOUNTEREN_TM); 
    CSRS(CSR_MSTATUS, 1ULL << 3); 

    TEST_SETUP_EXCEPT();

    printf("mtime=%llx\n",lw(0x3800bff8));
    printf("mtime=%llx\n",lw(0x3800bff8));
    printf("mtime=%llx\n",lw(0x3800bff8));
    printf("mtime=%llx\n",lw(0x3800bff8));
    printf("mtime=%llx\n",lw(0x3800bff8));

    CSRS(CSR_MIE,1ULL << 5);
    CSRS(CSR_MIE,1ULL << 7);


    excpt_info();

    TEST_END();

}