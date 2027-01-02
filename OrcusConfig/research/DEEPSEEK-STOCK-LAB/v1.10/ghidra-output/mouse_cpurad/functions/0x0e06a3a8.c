
void FUN_0e06a3a8(void)

{
  char cVar1;
  undefined1 uVar2;
  int iVar3;
  undefined1 uVar4;
  code *UNRECOVERED_JUMPTABLE;
  int iVar5;
  
  UNRECOVERED_JUMPTABLE = DAT_0e06a3ec;
  iVar5 = *DAT_0e06a3e8;
  cVar1 = *DAT_0e06a3f0;
  iVar3 = (*DAT_0e06a3ec)(*(undefined1 *)(iVar5 + 6),cVar1);
  if (iVar3 != 1) {
    if (iVar3 == 3) {
      if (cVar1 != '\0') {
        uVar4 = 1;
        uVar2 = *(undefined1 *)(iVar5 + 6);
        goto LAB_0e06a3d4;
      }
    }
    else if ((iVar3 == 4) && (cVar1 == '\0')) {
      uVar2 = *(undefined1 *)(iVar5 + 6);
      uVar4 = 0;
      UNRECOVERED_JUMPTABLE = DAT_0e06a3f4;
LAB_0e06a3d4:
                    /* WARNING: Could not recover jumptable at 0x0e06a3d8. Too many branches */
                    /* WARNING: Treating indirect jump as call */
      (*UNRECOVERED_JUMPTABLE)(uVar2,uVar4);
      return;
    }
  }
  return;
}

