
/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_2300700a(uint param_1,int param_2,int param_3)

{
  byte bVar1;
  undefined1 uVar2;
  undefined1 uVar3;
  undefined1 uVar4;
  undefined4 uVar5;
  int iVar6;
  uint uVar7;
  uint uVar8;
  
  bVar1 = *(byte *)(param_1 + 8);
  uVar8 = (uint)bVar1;
  uVar2 = *(undefined1 *)(*(byte *)(bRam00000007 + 7) + 7);
  *(char *)(*(byte *)(uVar8 + 7) + 0x1a) = (char)param_2;
  *(undefined1 *)(param_1 + 0x1e) = uVar2;
  param_1 = param_1 >> 0x18;
  uRam00000026 = (undefined1)((uint)param_2 >> 0x18);
  bRam00000027 = bVar1;
  *(byte *)(param_1 + 4) = bVar1;
  *(byte *)(param_1 + 4) = bVar1;
  uVar5 = _UNK_23007220;
  *(undefined1 *)(uVar8 + 5) = uVar3;
  *(undefined1 *)(uVar8 + 5) = uVar3;
  *(undefined1 *)(param_2 + 5) = uVar3;
  uVar3 = (undefined1)((uint)uVar5 >> 0x18);
  *(undefined1 *)(param_2 + 5) = uVar3;
  *(byte *)(param_3 + 6) = bVar1;
  *(byte *)(param_3 + 6) = bVar1;
  *(byte *)(uVar8 + 6) = bVar1;
  *(byte *)(uVar8 + 6) = bVar1;
  iVar6 = _UNK_23007288;
  *(undefined1 *)(_UNK_23007288 + 7) = uVar4;
  *(undefined1 *)(iVar6 + 7) = uVar4;
  uVar4 = (undefined1)((uint)iVar6 >> 0x18);
  uVar7 = _UNK_230072bc >> 0x18;
  bRam00000007 = uVar4;
  *(byte *)(param_1 + 7) = bVar1;
  *(byte *)(param_1 + 7) = bVar1;
  *(byte *)(uVar7 + 8) = bVar1;
  *(byte *)(uVar7 + 8) = bVar1;
  *(undefined1 *)(param_2 + 8) = 0;
  *(undefined1 *)(param_2 + 8) = 0;
  uRam00000009 = 0;
  *(byte *)(uVar8 + 9) = bVar1;
  *(byte *)(uVar8 + 9) = bVar1;
  *(byte *)(param_2 + 9) = bVar1;
  *(byte *)(param_2 + 9) = bVar1;
  iVar6 = _UNK_23007320;
  uRam0000000a = 0;
  DAT_0000002d = 0;
  HardFault = 0;
  bRam0000000b = bVar1;
  *(undefined1 *)(_UNK_23007320 + 0xc) = 0;
  *(undefined1 *)(iVar6 + 0xc) = 0;
  *(byte *)(param_2 + 0xc) = bVar1;
  *(byte *)(param_2 + 0xc) = bVar1;
  Reserved5 = 0;
  bRam0000000d = bVar1;
  *(undefined1 *)(param_1 + 0xd) = 0;
  *(undefined1 *)(param_1 + 0xd) = 0;
  iVar6 = iRam23007540;
  SUB_0000000e = bVar1;
  bRam00000031 = bVar1;
  *(undefined1 *)(iRam23007540 + 0xf) = 0;
  *(undefined1 *)(iVar6 + 0xf) = 0;
  *(undefined1 *)(uVar8 + 0xf) = 0;
  *(undefined1 *)(uVar8 + 0xf) = 0;
  iVar6 = iRam23007574;
  MemManage = bVar1;
  *(byte *)(iRam23007574 + 0x10) = bVar1;
  *(byte *)(iVar6 + 0x10) = bVar1;
  *(undefined1 *)(param_1 + 0x10) = 0;
  *(undefined1 *)(param_1 + 0x10) = 0;
  uRam00000011 = 0;
  Reserved6 = bVar1;
  *(byte *)(param_1 + 0x11) = bVar1;
  *(byte *)(param_1 + 0x11) = bVar1;
  *(undefined1 *)(uVar8 + 0x12) = 0;
  *(undefined1 *)(uVar8 + 0x12) = 0;
  *(undefined1 *)(param_2 + 0x12) = 0;
  *(undefined1 *)(param_2 + 0x12) = 0;
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

