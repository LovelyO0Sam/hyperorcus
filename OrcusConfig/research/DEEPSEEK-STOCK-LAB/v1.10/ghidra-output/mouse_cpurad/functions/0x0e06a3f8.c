
void FUN_0e06a3f8(void)

{
  undefined1 uVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  code *UNRECOVERED_JUMPTABLE;
  int iVar5;
  
  UNRECOVERED_JUMPTABLE = DAT_0e06a448;
  iVar5 = *DAT_0e06a444;
  iVar2 = FUN_0e069b00(*(undefined1 *)(iVar5 + 1),*(undefined1 *)(iVar5 + 2));
  iVar3 = (*UNRECOVERED_JUMPTABLE)(*(undefined1 *)(iVar5 + 6),iVar2);
  if (iVar3 != 1) {
    if (iVar3 == 3) {
      if (iVar2 != 0) {
        uVar4 = 1;
        uVar1 = *(undefined1 *)(iVar5 + 6);
        goto LAB_0e06a428;
      }
    }
    else if ((iVar3 == 4) &&
            (iVar2 = FUN_0e069b00(*(undefined1 *)(iVar5 + 1),*(undefined1 *)(iVar5 + 2)), iVar2 == 0
            )) {
      uVar1 = *(undefined1 *)(iVar5 + 6);
      uVar4 = 0;
      UNRECOVERED_JUMPTABLE = DAT_0e06a44c;
LAB_0e06a428:
                    /* WARNING: Could not recover jumptable at 0x0e06a42c. Too many branches */
                    /* WARNING: Treating indirect jump as call */
      (*UNRECOVERED_JUMPTABLE)(uVar1,uVar4);
      return;
    }
  }
  return;
}

