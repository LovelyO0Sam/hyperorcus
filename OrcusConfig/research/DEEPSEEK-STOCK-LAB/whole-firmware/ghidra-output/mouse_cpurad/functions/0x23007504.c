
/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_23007504(undefined4 param_1)

{
  undefined1 uVar1;
  undefined4 *unaff_r5;
  
  *(ushort *)((int)&DAT_230077f8 + unaff_r5[1]) = (ushort)(byte)((uint)*unaff_r5 >> 0x18);
  uVar1 = (undefined1)((uint)param_1 >> 0x18);
  *(undefined1 *)(unaff_r5 + 9) = uVar1;
  *(undefined1 *)(unaff_r5 + 9) = uVar1;
  _MasterStackPointer = 0;
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

