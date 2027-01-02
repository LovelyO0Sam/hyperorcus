
/* WARNING: Control flow encountered bad instruction data */

void FUN_0e044840(void)

{
  undefined4 in_r3;
  bool in_NG;
  bool in_ZR;
  undefined4 in_cr4;
  undefined4 in_cr12;
  
  if (!in_NG) {
    software_interrupt(0x99000);
    software_interrupt(0x938000);
    software_interrupt(0x938200);
    software_interrupt(0x938400);
    software_interrupt(0x938c00);
    software_interrupt(0x938e00);
    software_interrupt(0x939200);
  }
  if (in_ZR) {
    coprocessor_moveto(2,0,4,in_r3,in_cr4,in_cr12);
    coprocessor_moveto(2,0,3,in_r3,in_cr4,in_cr12);
    coprocessor_moveto(2,0,2,in_r3,in_cr4,in_cr12);
    coprocessor_moveto(2,0,1,in_r3,in_cr4,in_cr12);
    coprocessor_moveto(2,0,0,in_r3,in_cr4,in_cr12);
  }
  if (!in_NG) {
    software_interrupt(0x939200);
  }
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

