
void FUN_0e072aa4(void)

{
  byte bVar1;
  byte bVar2;
  short sVar3;
  bool bVar4;
  byte *pbVar5;
  undefined1 *puVar6;
  short *psVar7;
  short *psVar8;
  char *pcVar9;
  char *pcVar10;
  int iVar11;
  uint uVar12;
  undefined4 uVar13;
  short sVar14;
  code *UNRECOVERED_JUMPTABLE;
  int extraout_r3;
  int extraout_r3_00;
  undefined1 auStack_5c [3];
  char local_59;
  short local_58;
  short local_56;
  
  pbVar5 = DAT_0e072c60;
  bVar1 = *DAT_0e072c60;
  bVar2 = *DAT_0e072c64;
  *DAT_0e072c60 = bVar1 + 1;
  if ((byte)(bVar1 + 1) < bVar2) {
    return;
  }
  if (bVar2 == 0) {
    return;
  }
  *pbVar5 = 0;
  if ((*(int *)(DAT_0e072c68 + 4) != 0) &&
     (UNRECOVERED_JUMPTABLE = *(code **)(*(int *)(DAT_0e072c68 + 4) + 0x43),
     UNRECOVERED_JUMPTABLE != (code *)0x0)) {
                    /* WARNING: Could not recover jumptable at 0x0e072ad6. Too many branches */
                    /* WARNING: Treating indirect jump as call */
    (*UNRECOVERED_JUMPTABLE)();
    return;
  }
  iVar11 = FUN_0e06fff0();
  psVar7 = DAT_0e072c70;
  puVar6 = DAT_0e072c6c;
  if (iVar11 == 0) {
    *DAT_0e072c6c = 0;
    puVar6[1] = 0;
    puVar6[2] = 0;
    puVar6[3] = 0;
    puVar6[4] = 0;
    puVar6[5] = 0;
    puVar6[6] = 0;
    puVar6[7] = 0;
    uVar12 = FUN_0e080592(DAT_0e072c74);
    psVar8 = DAT_0e072c78;
    iVar11 = extraout_r3;
    if (((uVar12 & 2) == 0) &&
       (uVar12 = FUN_0e080592(DAT_0e072c84), iVar11 = extraout_r3_00, (uVar12 & 0x10) == 0)) {
      sVar14 = *psVar7;
      sVar3 = *psVar8;
      *(undefined1 *)(extraout_r3_00 + 1) = 0;
      bVar4 = false;
      if (sVar14 == 0) {
        if (sVar3 == 0) {
          return;
        }
        bVar4 = false;
      }
    }
    else {
      bVar4 = true;
      *(char *)(iVar11 + 1) = *DAT_0e072c7c + *DAT_0e072c80;
      sVar14 = *psVar7;
    }
    *(short *)(iVar11 + 2) = sVar14;
    *(short *)(iVar11 + 4) = *psVar8;
    iVar11 = FUN_0e06dfac(3,DAT_0e072c6c,8);
    if (iVar11 == 0) {
      return;
    }
    *psVar8 = 0;
    *psVar7 = 0;
    uVar13 = DAT_0e072c74;
    if (bVar4) {
      *DAT_0e072c7c = '\0';
      FUN_0e080598(uVar13,0xfffffffd);
      FUN_0e080598(DAT_0e072c84,0xffffffef);
      *DAT_0e072c80 = '\0';
      return;
    }
    return;
  }
  iVar11 = FUN_0e06fff0();
  if (iVar11 != 1) {
    return;
  }
  iVar11 = thunk_FUN_23003f48();
  psVar8 = DAT_0e072c78;
  uVar13 = DAT_0e072c74;
  psVar7 = DAT_0e072c70;
  if (iVar11 == 7) {
    *DAT_0e072c78 = 0;
    *psVar7 = 0;
    iVar11 = FUN_0e080592(uVar13);
    if ((iVar11 << 0x1e < 0) || (iVar11 = FUN_0e080592(DAT_0e072c84), iVar11 << 0x1b < 0)) {
      *DAT_0e072c7c = '\0';
      uVar13 = DAT_0e072c84;
      *DAT_0e072c80 = '\0';
      FUN_0e080598(uVar13,0xffffffef);
      FUN_0e080598(DAT_0e072c74,0xfffffffd);
      return;
    }
    return;
  }
  iVar11 = FUN_0e080592(DAT_0e072c74);
  if ((iVar11 << 0x1e < 0) || (iVar11 = FUN_0e080592(DAT_0e072c84), iVar11 << 0x1b < 0)) {
    pcVar10 = DAT_0e072c80;
    pcVar9 = DAT_0e072c7c;
    local_59 = *DAT_0e072c7c + *DAT_0e072c80;
    iVar11 = thunk_FUN_23003fd0(8,auStack_5c);
    uVar13 = DAT_0e072c74;
    if (iVar11 != 1) goto LAB_0e072bda;
    *pcVar9 = '\0';
    FUN_0e080598(uVar13,0xfffffffd);
    uVar13 = DAT_0e072c84;
    *pcVar10 = '\0';
    FUN_0e080598(uVar13,0xffffffef);
    sVar14 = *psVar7;
    if (sVar14 == 0) {
      if (*psVar8 == 0) goto LAB_0e072c58;
      goto LAB_0e072be8;
    }
  }
  else {
LAB_0e072bda:
    sVar14 = *psVar7;
    if (sVar14 == 0) {
      if (*psVar8 == 0) {
        return;
      }
LAB_0e072be8:
      sVar14 = 0;
    }
  }
  local_56 = *psVar8;
  local_58 = sVar14;
  uVar13 = thunk_FUN_23003fd0(9,auStack_5c);
  iVar11 = FUN_0e06ecac(uVar13,1);
  if (iVar11 == 1) {
    *psVar8 = 0;
    *psVar7 = 0;
  }
LAB_0e072c58:
  FUN_0e06d69c();
  return;
}

