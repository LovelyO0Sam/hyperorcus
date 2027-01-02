
/* WARNING: Control flow encountered bad instruction data */

void FUN_23007736(int param_1)

{
  int iVar1;
  int unaff_r7;
  int iVar2;
  undefined8 in_d0;
  undefined8 uVar3;
  
  iVar1 = iRam23007540;
  uVar3 = VectorRoundShiftLeft(in_d0,1,in_d0);
  VectorRoundHalvingAdd(uVar3,uVar3,1,1);
  iVar2 = unaff_r7 * 0x200;
  VectorRoundHalvingAdd(uVar3,uVar3,1,1);
  uRam00000050 = 0;
  SUB_0000000e = 0;
  *(undefined1 *)(iRam23007540 + 0xf) = 0;
  *(undefined1 *)(iVar1 + 0xf) = 0;
  iVar1 = iRam23007574;
  uRam0000000f = 0;
  MemManage = 0;
  *(undefined1 *)(iRam23007574 + 0x10) = 0;
  *(undefined1 *)(iVar1 + 0x10) = 0;
  *(undefined1 *)(iVar2 + 0x10) = 0;
  *(undefined1 *)(iVar2 + 0x10) = 0;
  uRam00000011 = 0;
  *(undefined1 *)(iVar2 + 0x11) = 0;
  *(undefined1 *)(iVar2 + 0x11) = 0;
  uRam00000012 = 0;
  *(undefined1 *)(param_1 * 0x10000 + 0x12) = 0;
  *(undefined1 *)(param_1 * 0x10000 + 0x12) = 0;
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

