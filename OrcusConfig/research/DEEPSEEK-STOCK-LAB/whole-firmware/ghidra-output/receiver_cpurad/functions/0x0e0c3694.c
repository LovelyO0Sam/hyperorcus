
/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e0c3694(int param_1,uint param_2,int param_3,int param_4)

{
  undefined2 *puVar1;
  int iVar2;
  undefined1 unaff_r6;
  int unaff_r7;
  
  param_1 = param_1 * 0x800000;
  *(undefined2 *)(param_1 + 0x28) = 0x36a0;
  puVar1 = (undefined2 *)(param_1 + (param_2 >> 4));
  iVar2 = unaff_r7 * 0x100;
  *(char *)(param_1 + 0x14) = (char)puVar1;
  *(undefined2 *)(param_3 + 8) = 0;
  *puVar1 = (short)puVar1;
  _UsageFault = ((short)iVar2 + -0x26) * 0x40;
  *(short *)(param_4 + 8) = _UsageFault;
  _Reserved4 = 0x36e8;
  uRam0e0c36f0 = 0;
  BusFault = 0;
  *(undefined1 *)(iVar2 + -0x12) = 0;
  *(undefined1 *)(iVar2 + -0x12) = unaff_r6;
  *(undefined2 *)(iVar2 + -0x1c) = 0;
  DAT_0e0c374c = 0x3714;
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

