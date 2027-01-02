
/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_23007062(undefined4 param_1,int param_2,int param_3)

{
  undefined1 uVar1;
  undefined1 uVar2;
  undefined1 uVar3;
  undefined1 uVar4;
  undefined4 uVar5;
  int iVar6;
  uint uVar7;
  int unaff_r4;
  int unaff_r5;
  int unaff_r7;
  
  uVar1 = (undefined1)((uint)param_2 >> 0x18);
  *(undefined1 *)(unaff_r5 + 3) = uVar1;
  *(undefined1 *)(unaff_r5 + 3) = uVar1;
  *(undefined1 *)(unaff_r5 + 4) = uVar4;
  *(undefined1 *)(unaff_r5 + 4) = uVar4;
  *(undefined1 *)(unaff_r7 + 4) = uVar4;
  *(undefined1 *)(unaff_r7 + 4) = uVar4;
  uVar5 = _UNK_23007220;
  *(undefined1 *)(unaff_r4 + 5) = uVar2;
  *(undefined1 *)(unaff_r4 + 5) = uVar2;
  *(undefined1 *)(param_2 + 5) = uVar2;
  uVar2 = (undefined1)((uint)uVar5 >> 0x18);
  *(undefined1 *)(param_2 + 5) = uVar2;
  *(undefined1 *)(param_3 + 6) = uVar4;
  *(undefined1 *)(param_3 + 6) = uVar4;
  *(undefined1 *)(unaff_r4 + 6) = uVar4;
  *(undefined1 *)(unaff_r4 + 6) = uVar4;
  iVar6 = _UNK_23007288;
  *(undefined1 *)(_UNK_23007288 + 7) = uVar3;
  *(undefined1 *)(iVar6 + 7) = uVar3;
  uVar3 = (undefined1)((uint)iVar6 >> 0x18);
  uVar7 = _UNK_230072bc >> 0x18;
  uRam00000007 = uVar3;
  *(undefined1 *)(unaff_r7 + 7) = uVar4;
  *(undefined1 *)(unaff_r7 + 7) = uVar4;
  *(undefined1 *)(uVar7 + 8) = uVar4;
  *(undefined1 *)(uVar7 + 8) = uVar4;
  *(undefined1 *)(param_2 + 8) = 0;
  *(undefined1 *)(param_2 + 8) = 0;
  uRam00000009 = 0;
  *(undefined1 *)(unaff_r4 + 9) = uVar4;
  *(undefined1 *)(unaff_r4 + 9) = uVar4;
  *(undefined1 *)(param_2 + 9) = uVar4;
  *(undefined1 *)(param_2 + 9) = uVar4;
  uRam0000000a = 0;
  *(undefined1 *)(unaff_r5 + 10) = 0;
  *(undefined1 *)(unaff_r5 + 10) = 0;
  iVar6 = _UNK_23007320;
  HardFault = 0;
  uRam0000000b = uVar4;
  *(undefined1 *)(_UNK_23007320 + 0xc) = 0;
  *(undefined1 *)(iVar6 + 0xc) = 0;
  *(undefined1 *)(param_2 + 0xc) = uVar4;
  *(undefined1 *)(param_2 + 0xc) = uVar4;
  uRam0000000d = uVar4;
  *(undefined1 *)(unaff_r5 + 0xd) = 0;
  *(undefined1 *)(unaff_r5 + 0xd) = 0;
  *(undefined1 *)(unaff_r7 + 0xd) = 0;
  *(undefined1 *)(unaff_r7 + 0xd) = 0;
  SUB_0000000e = uVar4;
  *(undefined1 *)(unaff_r5 + 0xe) = uVar4;
  *(undefined1 *)(unaff_r5 + 0xe) = uVar4;
  iVar6 = iRam23007540;
  *(undefined1 *)(iRam23007540 + 0xf) = 0;
  *(undefined1 *)(iVar6 + 0xf) = 0;
  *(undefined1 *)(unaff_r4 + 0xf) = 0;
  *(undefined1 *)(unaff_r4 + 0xf) = 0;
  iVar6 = iRam23007574;
  MemManage = uVar4;
  *(undefined1 *)(iRam23007574 + 0x10) = uVar4;
  *(undefined1 *)(iVar6 + 0x10) = uVar4;
  *(undefined1 *)(unaff_r7 + 0x10) = 0;
  *(undefined1 *)(unaff_r7 + 0x10) = 0;
  uRam00000011 = 0;
  *(undefined1 *)(unaff_r5 + 0x11) = uVar4;
  *(undefined1 *)(unaff_r5 + 0x11) = uVar4;
  *(undefined1 *)(unaff_r7 + 0x11) = uVar4;
  uVar4 = (undefined1)unaff_r4;
  *(undefined1 *)(unaff_r7 + 0x11) = uVar4;
  *(undefined1 *)(unaff_r4 + 0x12) = 0;
  *(undefined1 *)(unaff_r4 + 0x12) = 0;
  *(undefined1 *)(param_2 + 0x12) = 0;
  *(undefined1 *)(param_2 + 0x12) = 0;
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

