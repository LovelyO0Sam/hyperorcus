
/* WARNING: Control flow encountered bad instruction data */

void FUN_0e08fa6a(undefined4 param_1,int param_2,int param_3)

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
  uVar5 = uRam0e08fc28;
  *(undefined1 *)(unaff_r4 + 5) = uVar2;
  *(undefined1 *)(unaff_r4 + 5) = uVar2;
  *(undefined1 *)(param_2 + 5) = uVar2;
  uVar2 = (undefined1)((uint)uVar5 >> 0x18);
  *(undefined1 *)(param_2 + 5) = uVar2;
  *(undefined1 *)(param_3 + 6) = uVar4;
  *(undefined1 *)(param_3 + 6) = uVar4;
  *(undefined1 *)(unaff_r4 + 6) = uVar4;
  *(undefined1 *)(unaff_r4 + 6) = uVar4;
  iVar6 = iRam0e08fc90;
  *(undefined1 *)(iRam0e08fc90 + 7) = uVar3;
  *(undefined1 *)(iVar6 + 7) = uVar3;
  uVar3 = (undefined1)((uint)iVar6 >> 0x18);
  uVar7 = uRam0e08fcc4 >> 0x18;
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
  iVar6 = iRam0e08fd28;
  HardFault = 0;
  uRam0000000b = uVar4;
  *(undefined1 *)(iRam0e08fd28 + 0xc) = 0;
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
  iVar6 = iRam0e08ff48;
  *(undefined1 *)(iRam0e08ff48 + 0xf) = 0;
  *(undefined1 *)(iVar6 + 0xf) = 0;
  *(undefined1 *)(unaff_r4 + 0xf) = 0;
  *(undefined1 *)(unaff_r4 + 0xf) = 0;
  iVar6 = iRam0e08ff7c;
  MemManage = uVar4;
  *(undefined1 *)(iRam0e08ff7c + 0x10) = uVar4;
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

