
/* WARNING: Control flow encountered bad instruction data */

void FUN_0e089fe2(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int unaff_r6;
  
  *(char *)(param_1 + 0x14) = (char)param_1;
  *(undefined4 *)(unaff_r6 + 0x24) = param_4;
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

