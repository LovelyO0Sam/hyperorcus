
/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_23007504(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined2 param_4)

{
  int unaff_r4;
  
  *(undefined2 *)(DAT_230077bc + unaff_r4) = param_4;
  DAT_230077d8 = (char)((uint)param_1 >> 0x18);
  _MasterStackPointer = 0;
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

