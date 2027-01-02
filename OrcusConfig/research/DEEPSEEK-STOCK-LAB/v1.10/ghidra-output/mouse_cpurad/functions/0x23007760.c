
/* WARNING: Control flow encountered bad instruction data */

void FUN_23007760(int param_1)

{
  undefined1 uVar1;
  int iVar2;
  int unaff_r4;
  int iVar3;
  int unaff_r5;
  int unaff_r6;
  int unaff_r7;
  
  iVar3 = unaff_r4 * 2;
  *(int *)(param_1 * 0x10 + 0x50) = param_1 * 0x10;
  uVar1 = (undefined1)iVar3;
  SUB_0000000e = uVar1;
  *(undefined1 *)(unaff_r5 + 0xe) = uVar1;
  *(undefined1 *)(unaff_r5 + 0xe) = uVar1;
  iVar2 = iRam23007540;
  *(undefined1 *)(iRam23007540 + 0xf) = 0;
  *(undefined1 *)(iVar2 + 0xf) = 0;
  *(undefined1 *)(iVar3 + 0xf) = 0;
  *(undefined1 *)(iVar3 + 0xf) = 0;
  iVar2 = iRam23007574;
  MemManage = uVar1;
  *(undefined1 *)(iRam23007574 + 0x10) = uVar1;
  *(undefined1 *)(iVar2 + 0x10) = uVar1;
  *(undefined1 *)(unaff_r7 + 0x10) = 0;
  *(undefined1 *)(unaff_r7 + 0x10) = 0;
  uRam00000011 = 0;
  *(undefined1 *)(unaff_r5 + 0x11) = uVar1;
  *(undefined1 *)(unaff_r5 + 0x11) = uVar1;
  *(undefined1 *)(unaff_r7 + 0x11) = uVar1;
  *(undefined1 *)(unaff_r7 + 0x11) = uVar1;
  *(undefined1 *)(iVar3 + 0x12) = 0;
  *(undefined1 *)(iVar3 + 0x12) = 0;
  *(undefined1 *)(unaff_r6 + 0x12) = 0;
  *(undefined1 *)(unaff_r6 + 0x12) = 0;
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

