
void FUN_0e03f1a8(undefined1 *param_1,undefined4 param_2,undefined4 param_3)

{
  char cVar1;
  byte bVar2;
  byte bVar3;
  byte *pbVar4;
  byte *pbVar5;
  undefined1 *puVar6;
  int iVar7;
  undefined4 extraout_r1;
  undefined4 extraout_r1_00;
  undefined4 uVar8;
  
  pbVar5 = DAT_0e03f280;
  pbVar4 = DAT_0e03f190;
  switch(*param_1) {
  case 2:
    FUN_0e03f060(0);
    *DAT_0e03f280 = 0;
    *DAT_0e03f284 = '\0';
    FUN_0e03f10c();
    FUN_0e03fb6c(DAT_0e03f288);
    return;
  case 3:
    iVar7 = FUN_0e03f0f4();
    cVar1 = *(char *)(iVar7 + 1);
    if (cVar1 == *DAT_0e03f284) {
      if (cVar1 == '\0') {
        uVar8 = DAT_0e03f29c;
      }
      else {
        uVar8 = DAT_0e03f28c;
        if (cVar1 == '\x01') {
          uVar8 = DAT_0e03f290;
        }
      }
      *DAT_0e03f294 = uVar8;
      if ((code *)*DAT_0e03f298 != (code *)0x0) {
                    /* WARNING: Could not recover jumptable at 0x0e03f20a. Too many branches */
                    /* WARNING: Treating indirect jump as call */
        (*(code *)*DAT_0e03f298)(param_1[1]);
        return;
      }
    }
    break;
  case 4:
    bVar3 = param_1[1];
    if ((bVar3 < 3) && (*DAT_0e03f280 < bVar3)) {
      bVar2 = *DAT_0e03f280;
      if ((bVar3 != bVar2) &&
         (FUN_0e04293a(bVar2,bVar3,param_3,bVar2,param_1,param_2), *pbVar5 < bVar3)) {
        FUN_0e03f060(bVar3);
      }
      *DAT_0e03f2a0 = *DAT_0e03f2a0 + 1;
      FUN_0e03ee84();
      uVar8 = extraout_r1;
      if (((byte)param_1[1] < 3) && (*pbVar5 < (byte)param_1[1])) {
        FUN_0e03fb6c(DAT_0e03f2a4);
        uVar8 = extraout_r1_00;
      }
      puVar6 = DAT_0e03f2a8;
      *DAT_0e03f2a8 = param_1[1];
      iVar7 = DAT_0e03f2ac;
      *(undefined1 **)(DAT_0e03f2ac + 0x34) = puVar6;
      FUN_0e040c34(iVar7,uVar8,0x20,0,0,0);
    }
    break;
  case 5:
    bVar3 = param_1[1];
    if (bVar3 < 3) {
      FUN_0e04293e(*DAT_0e03f190 < bVar3);
      if (*pbVar4 < bVar3) {
        FUN_0e03f0f4();
        *pbVar4 = bVar3;
      }
      else {
        FUN_0e03f060(bVar3);
        FUN_0e03f0f4();
        *pbVar4 = bVar3;
        if (bVar3 == 0) {
          uVar8 = DAT_0e03f1a4;
          goto LAB_0e03f146;
        }
      }
      if (bVar3 == 1) {
        uVar8 = DAT_0e03f1a0;
        goto LAB_0e03f146;
      }
    }
    else {
      FUN_0e04293e(0);
      FUN_0e03f060(bVar3);
      FUN_0e03f0f4();
      *pbVar4 = bVar3;
    }
    uVar8 = DAT_0e03f194;
LAB_0e03f146:
    *DAT_0e03f198 = uVar8;
    if ((code *)*DAT_0e03f19c == (code *)0x0) {
      return;
    }
                    /* WARNING: Could not recover jumptable at 0x0e03f156. Too many branches */
                    /* WARNING: Treating indirect jump as call */
    (*(code *)*DAT_0e03f19c)(*pbVar4);
    return;
  }
  return;
}

