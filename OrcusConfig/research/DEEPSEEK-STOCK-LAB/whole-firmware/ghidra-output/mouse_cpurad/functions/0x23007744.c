
/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_23007744(undefined4 param_1,undefined4 param_2,int param_3)

{
  undefined1 uVar1;
  undefined1 uVar2;
  undefined1 uVar3;
  uint uVar4;
  uint uVar5;
  int iVar6;
  int unaff_r4;
  int iVar7;
  int iVar8;
  int unaff_r7;
  int iVar9;
  undefined8 in_d0;
  
  iVar7 = param_3 * 0x10;
  VectorRoundHalvingAdd(in_d0,in_d0,1,1);
  iVar9 = unaff_r7 * 0x40;
  iVar6 = param_3 * 0x10;
  VectorRoundHalvingAdd(in_d0,in_d0,1,1);
  iVar8 = param_3 * 0x20;
  *(int *)(iVar6 + 0x50) = iVar6;
  uVar1 = (undefined1)iVar8;
  *(undefined1 *)(unaff_r4 + 0xc) = uVar1;
  *(undefined1 *)(iVar6 + 0xd) = uVar1;
  *(undefined1 *)(iVar6 + 0xd) = uVar1;
  uVar2 = (undefined1)((uint)_FUN_23007728 >> 0x18);
  *(undefined1 *)(iVar7 + 0xd) = uVar2;
  *(undefined1 *)(iVar7 + 0xd) = uVar2;
  *(undefined1 *)(iVar9 + 0xd) = uVar2;
  *(undefined1 *)(iVar9 + 0xd) = uVar2;
  DAT_0000000e = uVar1;
  *(undefined1 *)(iVar7 + 0xe) = uVar1;
  *(undefined1 *)(iVar7 + 0xe) = uVar1;
  uVar2 = (undefined1)((uint)DAT_23007790 >> 0x18);
  *(undefined1 *)(param_3 + 0xf) = uVar2;
  *(undefined1 *)(param_3 + 0xf) = uVar2;
  *(undefined1 *)(iVar8 + 0xf) = uVar2;
  *(undefined1 *)(iVar8 + 0xf) = uVar2;
  uVar4 = DAT_230077c4 >> 0x18;
  *(undefined1 *)(uVar4 + 0x10) = uVar1;
  *(undefined1 *)(uVar4 + 0x10) = uVar1;
  *(undefined1 *)(param_3 + 0x10) = uVar1;
  *(undefined1 *)(param_3 + 0x10) = uVar1;
  uVar4 = DAT_230077f8;
  uVar5 = DAT_230077f8 >> 0x18;
  *(undefined1 *)(iVar9 + 0x10) = uVar3;
  *(undefined1 *)(iVar9 + 0x10) = uVar3;
  *(undefined1 *)(uVar5 + 0x11) = uVar3;
  uVar3 = (undefined1)(uVar4 >> 0x18);
  *(undefined1 *)(uVar5 + 0x11) = uVar3;
  *(undefined1 *)(iVar7 + 0x11) = uVar1;
  *(undefined1 *)(iVar7 + 0x11) = uVar1;
  *(undefined1 *)(iVar9 + 0x11) = uVar1;
  *(undefined1 *)(iVar9 + 0x11) = uVar1;
  *(undefined1 *)(iVar8 + 0x12) = 0;
  *(undefined1 *)(iVar8 + 0x12) = 0;
  *(undefined1 *)(unaff_r4 + 0x12) = 0;
  *(undefined1 *)(unaff_r4 + 0x12) = 0;
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

