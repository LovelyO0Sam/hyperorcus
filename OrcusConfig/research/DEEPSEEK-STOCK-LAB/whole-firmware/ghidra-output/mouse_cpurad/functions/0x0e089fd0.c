
/* WARNING: Control flow encountered bad instruction data */

void FUN_0e089fd0(int param_1,undefined4 param_2,int param_3,int param_4)

{
  int iVar1;
  int unaff_r6;
  
  *(char *)(param_4 + DAT_0e08a0d8) = (char)param_3;
  iVar1 = DAT_0e08a0e0;
  *(char *)(param_4 + DAT_0e08a0e0) = (char)param_3;
  *(short *)(param_3 * param_3 + iVar1) = (short)iVar1;
  *(char *)(param_1 + 0x14) = (char)param_1;
  *(int *)(unaff_r6 + 0x24) = param_4;
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

