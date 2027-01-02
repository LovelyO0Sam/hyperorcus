
/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e08a09e(undefined4 param_1,undefined4 param_2,undefined1 param_3,undefined2 param_4)

{
  int unaff_r7;
  
  _NMI = param_4;
  BusFault = param_3;
  *(char *)(unaff_r7 + 0x15) = (char)unaff_r7;
  *(undefined2 *)((unaff_r7 >> 0x14) + 8) = 0;
  *(short *)((uint)(unaff_r7 >> 0x14) >> 8) = (short)(unaff_r7 >> 0x1c);
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

