
/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e09004e(int param_1)

{
  undefined1 uVar1;
  undefined1 uVar2;
  uint uVar3;
  uint uVar4;
  int unaff_r7;
  int iVar5;
  undefined8 in_d0;
  undefined8 uVar6;
  
  param_1 = param_1 * 0x10000;
  uVar6 = VectorRoundShiftLeft(in_d0,1,in_d0);
  VectorRoundHalvingAdd(uVar6,uVar6,1,1);
  iVar5 = unaff_r7 * 0x200;
  VectorRoundHalvingAdd(uVar6,uVar6,1,1);
  uRam00000050 = 0;
  *(undefined1 *)(param_1 + 0xc) = 0;
  uVar1 = (undefined1)((uint)_FUN_0e090040 >> 0x18);
  uRam0000000d = uVar1;
  *(undefined1 *)(iVar5 + 0xd) = uVar1;
  *(undefined1 *)(iVar5 + 0xd) = uVar1;
  DAT_0000000e = 0;
  uRam0000000f = (undefined1)((uint)DAT_0e0900a8 >> 0x18);
  uVar3 = DAT_0e0900dc >> 0x18;
  *(undefined1 *)(uVar3 + 0x10) = 0;
  *(undefined1 *)(uVar3 + 0x10) = 0;
  uVar3 = DAT_0e090110;
  MemManage = 0;
  uVar4 = DAT_0e090110 >> 0x18;
  *(undefined1 *)(iVar5 + 0x10) = uVar2;
  *(undefined1 *)(iVar5 + 0x10) = uVar2;
  *(undefined1 *)(uVar4 + 0x11) = uVar2;
  uVar2 = (undefined1)(uVar3 >> 0x18);
  *(undefined1 *)(uVar4 + 0x11) = uVar2;
  uRam00000011 = 0;
  *(undefined1 *)(iVar5 + 0x11) = 0;
  *(undefined1 *)(iVar5 + 0x11) = 0;
  uRam00000012 = 0;
  *(undefined1 *)(param_1 + 0x12) = 0;
  *(undefined1 *)(param_1 + 0x12) = 0;
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

