
void FUN_0e042940(int param_1)

{
  byte bVar1;
  byte *pbVar2;
  undefined4 uVar3;
  
  pbVar2 = DAT_0e03f190;
  bVar1 = **(byte **)(param_1 + 0x34);
  if (bVar1 < 3) {
    FUN_0e04293e(*DAT_0e03f190 < bVar1);
    if (*pbVar2 < bVar1) {
      FUN_0e03f0f4();
      *pbVar2 = bVar1;
    }
    else {
      FUN_0e03f060(bVar1);
      FUN_0e03f0f4();
      *pbVar2 = bVar1;
      if (bVar1 == 0) {
        uVar3 = DAT_0e03f1a4;
        goto LAB_0e03f146;
      }
    }
    if (bVar1 == 1) {
      uVar3 = DAT_0e03f1a0;
      goto LAB_0e03f146;
    }
  }
  else {
    FUN_0e04293e(0);
    FUN_0e03f060(bVar1);
    FUN_0e03f0f4();
    *pbVar2 = bVar1;
  }
  uVar3 = DAT_0e03f194;
LAB_0e03f146:
  *DAT_0e03f198 = uVar3;
  if ((code *)*DAT_0e03f19c == (code *)0x0) {
    return;
  }
                    /* WARNING: Could not recover jumptable at 0x0e03f156. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*(code *)*DAT_0e03f19c)(*pbVar2);
  return;
}

