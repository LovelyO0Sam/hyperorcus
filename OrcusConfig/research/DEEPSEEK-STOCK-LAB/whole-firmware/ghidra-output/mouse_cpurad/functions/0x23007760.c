
/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_23007760(int param_1,undefined4 param_2,int param_3)

{
  undefined1 uVar1;
  undefined1 uVar2;
  undefined1 uVar3;
  uint uVar4;
  uint uVar5;
  int unaff_r4;
  int iVar6;
  int unaff_r5;
  int unaff_r6;
  int unaff_r7;
  
  param_1 = param_1 * 0x10;
  iVar6 = unaff_r4 * 2;
  *(int *)(param_1 + 0x50) = param_1;
  uVar1 = (undefined1)iVar6;
  *(undefined1 *)(unaff_r6 + 0xc) = uVar1;
  *(undefined1 *)(param_1 + 0xd) = uVar1;
  *(undefined1 *)(param_1 + 0xd) = uVar1;
  uVar2 = (undefined1)((uint)_FUN_23007728 >> 0x18);
  *(undefined1 *)(unaff_r5 + 0xd) = uVar2;
  *(undefined1 *)(unaff_r5 + 0xd) = uVar2;
  *(undefined1 *)(unaff_r7 + 0xd) = uVar2;
  *(undefined1 *)(unaff_r7 + 0xd) = uVar2;
  DAT_0000000e = uVar1;
  *(undefined1 *)(unaff_r5 + 0xe) = uVar1;
  *(undefined1 *)(unaff_r5 + 0xe) = uVar1;
  uVar2 = (undefined1)((uint)DAT_23007790 >> 0x18);
  *(undefined1 *)(param_3 + 0xf) = uVar2;
  *(undefined1 *)(param_3 + 0xf) = uVar2;
  *(undefined1 *)(iVar6 + 0xf) = uVar2;
  *(undefined1 *)(iVar6 + 0xf) = uVar2;
  uVar4 = DAT_230077c4 >> 0x18;
  *(undefined1 *)(uVar4 + 0x10) = uVar1;
  *(undefined1 *)(uVar4 + 0x10) = uVar1;
  *(undefined1 *)(param_3 + 0x10) = uVar1;
  *(undefined1 *)(param_3 + 0x10) = uVar1;
  uVar4 = DAT_230077f8;
  uVar5 = DAT_230077f8 >> 0x18;
  *(undefined1 *)(unaff_r7 + 0x10) = uVar3;
  *(undefined1 *)(unaff_r7 + 0x10) = uVar3;
  *(undefined1 *)(uVar5 + 0x11) = uVar3;
  uVar3 = (undefined1)(uVar4 >> 0x18);
  *(undefined1 *)(uVar5 + 0x11) = uVar3;
  *(undefined1 *)(unaff_r5 + 0x11) = uVar1;
  *(undefined1 *)(unaff_r5 + 0x11) = uVar1;
  *(undefined1 *)(unaff_r7 + 0x11) = uVar1;
  *(undefined1 *)(unaff_r7 + 0x11) = uVar1;
  *(undefined1 *)(iVar6 + 0x12) = 0;
  *(undefined1 *)(iVar6 + 0x12) = 0;
  *(undefined1 *)(unaff_r6 + 0x12) = 0;
  *(undefined1 *)(unaff_r6 + 0x12) = 0;
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

