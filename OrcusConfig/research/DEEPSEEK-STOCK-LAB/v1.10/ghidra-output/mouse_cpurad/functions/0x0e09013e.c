
/* WARNING: Control flow encountered bad instruction data */

void FUN_0e09013e(int param_1)

{
  int iVar1;
  int unaff_r7;
  int iVar2;
  undefined8 in_d0;
  undefined8 uVar3;
  
  iVar1 = iRam0e08ff48;
  uVar3 = VectorRoundShiftLeft(in_d0,1,in_d0);
  VectorRoundHalvingAdd(uVar3,uVar3,1,1);
  iVar2 = unaff_r7 * 0x200;
  VectorRoundHalvingAdd(uVar3,uVar3,1,1);
  uRam00000050 = 0;
  SUB_0000000e = 0;
  *(undefined1 *)(iRam0e08ff48 + 0xf) = 0;
  *(undefined1 *)(iVar1 + 0xf) = 0;
  iVar1 = iRam0e08ff7c;
  uRam0000000f = 0;
  MemManage = 0;
  *(undefined1 *)(iRam0e08ff7c + 0x10) = 0;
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

