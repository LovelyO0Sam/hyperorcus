
/* WARNING: Control flow encountered bad instruction data */

void FUN_23007744(undefined4 param_1,undefined4 param_2,int param_3)

{
  undefined1 uVar1;
  int iVar2;
  int unaff_r4;
  int iVar3;
  int iVar4;
  int unaff_r7;
  int iVar5;
  undefined8 in_d0;
  
  iVar3 = param_3 * 0x10;
  VectorRoundHalvingAdd(in_d0,in_d0,1,1);
  iVar5 = unaff_r7 * 0x40;
  VectorRoundHalvingAdd(in_d0,in_d0,1,1);
  iVar4 = param_3 * 0x20;
  *(int *)(param_3 * 0x10 + 0x50) = param_3 * 0x10;
  uVar1 = (undefined1)iVar4;
  SUB_0000000e = uVar1;
  *(undefined1 *)(iVar3 + 0xe) = uVar1;
  *(undefined1 *)(iVar3 + 0xe) = uVar1;
  iVar2 = iRam23007540;
  *(undefined1 *)(iRam23007540 + 0xf) = 0;
  *(undefined1 *)(iVar2 + 0xf) = 0;
  *(undefined1 *)(iVar4 + 0xf) = 0;
  *(undefined1 *)(iVar4 + 0xf) = 0;
  iVar2 = iRam23007574;
  MemManage = uVar1;
  *(undefined1 *)(iRam23007574 + 0x10) = uVar1;
  *(undefined1 *)(iVar2 + 0x10) = uVar1;
  *(undefined1 *)(iVar5 + 0x10) = 0;
  *(undefined1 *)(iVar5 + 0x10) = 0;
  uRam00000011 = 0;
  *(undefined1 *)(iVar3 + 0x11) = uVar1;
  *(undefined1 *)(iVar3 + 0x11) = uVar1;
  *(undefined1 *)(iVar5 + 0x11) = uVar1;
  *(undefined1 *)(iVar5 + 0x11) = uVar1;
  *(undefined1 *)(iVar4 + 0x12) = 0;
  *(undefined1 *)(iVar4 + 0x12) = 0;
  *(undefined1 *)(unaff_r4 + 0x12) = 0;
  *(undefined1 *)(unaff_r4 + 0x12) = 0;
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

