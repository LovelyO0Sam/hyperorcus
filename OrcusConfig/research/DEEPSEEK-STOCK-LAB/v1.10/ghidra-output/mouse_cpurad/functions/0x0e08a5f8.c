
/* WARNING: Control flow encountered bad instruction data */

void FUN_0e08a5f8(void)

{
  int iVar1;
  int iVar2;
  int iVar3;
  int in_r3;
  undefined1 unaff_r4;
  int iVar4;
  int unaff_r5;
  int iVar5;
  int *unaff_r6;
  int iVar6;
  code *UNRECOVERED_JUMPTABLE;
  bool in_ZR;
  bool in_CY;
  
  iVar2 = *unaff_r6;
  iVar3 = unaff_r6[2];
  iVar6 = unaff_r6[4];
  if (in_CY && !in_ZR) {
    *(ushort *)(unaff_r6[3] * -0x80000000 + 8) = (ushort)*(byte *)(unaff_r6[3] * -0x80000000 + 0x14)
    ;
                    /* WARNING: Bad instruction - Truncating control flow here */
    halt_baddata();
  }
  iVar1 = iVar2 * 2;
  iVar5 = iVar2 * 0x20000000;
  *(int *)(iVar5 + 0x34) = iVar1;
  *(char *)(in_r3 + 0x11) = (char)iVar6;
  *(uint *)(iVar5 + 0x34) = (uint)*(byte *)(iVar5 + 5);
  *(undefined1 *)(iVar5 + 9) = unaff_r4;
  iVar4 = unaff_r5 * 2;
  *(int *)(iVar3 + 0x54) = iVar4;
  iVar6 = *(int *)(iVar5 + 0x54);
  iVar3 = *(int *)(iVar4 + 0x44);
  *(char *)(iVar2 * 4) = (char)iVar1;
  *(short *)(iVar6 + iVar3) = (short)iVar4;
  *(short *)(iVar4 + iVar1) = (short)iVar1;
                    /* WARNING: Could not recover jumptable at 0x0e08a5ce. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)();
  return;
}

