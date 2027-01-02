
void FUN_0e072d8c(char *param_1)

{
  char cVar1;
  short sVar2;
  longlong lVar3;
  bool bVar4;
  short *psVar5;
  uint *puVar6;
  short *psVar7;
  char *pcVar8;
  short *psVar9;
  char *pcVar10;
  undefined1 *puVar11;
  undefined1 uVar12;
  int iVar13;
  undefined4 uVar14;
  short sVar15;
  int iVar16;
  uint uVar17;
  int extraout_r3;
  undefined1 *extraout_r3_00;
  int extraout_r3_01;
  uint uVar18;
  uint uVar19;
  int iVar20;
  short local_62;
  short local_60;
  short local_5e;
  short local_5c;
  char local_59;
  short local_58;
  short local_56;
  
  psVar5 = DAT_0e072fd8;
  *DAT_0e072fd8 = *DAT_0e072fd8 + 1;
  iVar16 = DAT_0e072fdc;
  if (*param_1 != '\0') {
    psVar5[1] = psVar5[1] + 1;
    local_62 = *(short *)(param_1 + 2);
    local_60 = *(short *)(param_1 + 4);
    iVar13 = FUN_0e068c0c();
    if (iVar13 != 0) {
      FUN_0e069228(*(undefined1 *)(iVar16 + 4),(int)local_62,(int)local_60,&local_62,&local_60);
    }
    local_5c = local_60;
    local_5e = local_62;
    FUN_0e072c88((int)local_62,(int)local_60,&local_5e,&local_5c);
    cVar1 = *(char *)((uint)*(byte *)(iVar16 + 4) * 0xe9 + iVar16 + 0x5f);
    iVar16 = (int)cVar1;
    iVar13 = (int)local_5c;
    local_62 = local_5e;
    local_60 = local_5c;
    if (*DAT_0e072fe0 != iVar16) {
      *DAT_0e072fe0 = cVar1;
      *DAT_0e072fe4 = 0;
      *DAT_0e072fe8 = iVar16 + 10;
    }
    puVar6 = DAT_0e072fe4;
    if (iVar16 != 0) {
      lVar3 = (ulonglong)*DAT_0e072fe8 * (ulonglong)(uint)(int)local_5e;
      uVar18 = (uint)lVar3;
      uVar17 = *DAT_0e072fe4;
      uVar19 = uVar18 + uVar17;
      iVar20 = *DAT_0e072fe8 * ((int)local_5e >> 0x1f) + (int)((ulonglong)lVar3 >> 0x20) +
               ((int)uVar17 >> 0x1f) + (uint)CARRY4(uVar18,uVar17);
      iVar16 = FUN_0e068208(uVar19,iVar20,10,0);
      if (iVar20 < (int)(uint)(uVar19 < 0x50000)) {
        if ((int)((iVar20 + 1) - (uint)(uVar19 < DAT_0e072fec)) < 0 ==
            (SBORROW4(iVar20,-1) != SBORROW4(iVar20 + 1,(uint)(uVar19 < DAT_0e072fec)))) {
          uVar19 = uVar19 + iVar16 * -10;
          local_62 = (short)iVar16;
        }
        else {
          uVar19 = 0;
          local_62 = (short)DAT_0e073004;
        }
      }
      else {
        uVar19 = 0;
        local_62 = 0x7fff;
      }
      *puVar6 = uVar19;
    }
    iVar16 = (int)*DAT_0e072ff0 + (int)local_62;
    if (iVar16 < 0x8000) {
      if (iVar16 < -0x8000) {
        sVar15 = (short)DAT_0e073004;
      }
      else {
        sVar15 = (short)iVar16;
      }
    }
    else {
      sVar15 = 0x7fff;
    }
    *DAT_0e072ff0 = sVar15;
    iVar13 = *DAT_0e072ff4 + iVar13;
    if (iVar13 < 0x8000) {
      if (iVar13 < -0x8000) {
        sVar15 = (short)DAT_0e073004;
      }
      else {
        sVar15 = (short)iVar13;
      }
    }
    else {
      sVar15 = 0x7fff;
    }
    *DAT_0e072ff4 = sVar15;
  }
  iVar16 = FUN_0e06fff0();
  if (iVar16 == 1) {
    iVar16 = thunk_FUN_23003f48();
    uVar14 = DAT_0e072ff8;
    psVar7 = DAT_0e072ff4;
    psVar5 = DAT_0e072ff0;
    if (iVar16 != 7) {
      bVar4 = false;
      if (*DAT_0e072ff0 != 0 || *DAT_0e072ff4 != 0) {
        iVar16 = FUN_0e080592(DAT_0e073000);
        if (iVar16 << 0x1a < 0) {
          FUN_0e080598(DAT_0e073000,0xffffffdf);
          psVar9 = DAT_0e07300c;
          *psVar5 = *psVar5 + *DAT_0e073008;
          *psVar7 = *psVar7 + *psVar9;
        }
        local_58 = *psVar5;
        local_56 = *psVar7;
        uVar14 = thunk_FUN_23003fd0(9,&local_5c);
        iVar16 = FUN_0e06ecac(uVar14,1);
        if (iVar16 == 1) {
          *psVar7 = 0;
          *psVar5 = 0;
        }
        bVar4 = true;
      }
      iVar16 = FUN_0e080592(DAT_0e072ff8);
      if ((iVar16 << 0x1e < 0) || (iVar16 = FUN_0e080592(DAT_0e073000), iVar16 << 0x1b < 0)) {
        pcVar10 = DAT_0e073010;
        pcVar8 = DAT_0e072ffc;
        local_59 = *DAT_0e072ffc + *DAT_0e073010;
        iVar16 = thunk_FUN_23003fd0(8,&local_5c);
        uVar14 = DAT_0e072ff8;
        if (iVar16 != 1) goto LAB_0e072fd0;
        *pcVar8 = '\0';
        *pcVar10 = '\0';
        FUN_0e080598(uVar14,0xfffffffd);
        FUN_0e080598(DAT_0e073000,0xffffffef);
      }
      else {
LAB_0e072fd0:
        if (!bVar4) goto LAB_0e072f16;
      }
      FUN_0e06d69c();
      goto LAB_0e072f16;
    }
    *DAT_0e072ff4 = 0;
    *psVar5 = 0;
    iVar16 = FUN_0e080592(uVar14);
    if ((-1 < iVar16 << 0x1e) && (iVar16 = FUN_0e080592(DAT_0e073000), -1 < iVar16 << 0x1b))
    goto LAB_0e072f16;
    uVar14 = DAT_0e072ff8;
    *DAT_0e072ffc = '\0';
    FUN_0e080598(uVar14,0xfffffffd);
  }
  else {
    iVar16 = FUN_0e06fff0();
    psVar5 = DAT_0e0730c8;
    puVar11 = DAT_0e0730c4;
    if (iVar16 != 0) goto LAB_0e072f16;
    *DAT_0e0730c4 = 0;
    puVar11[1] = 0;
    puVar11[2] = 0;
    puVar11[3] = 0;
    puVar11[4] = 0;
    puVar11[5] = 0;
    puVar11[6] = 0;
    puVar11[7] = 0;
    uVar17 = FUN_0e080592(DAT_0e0730cc);
    psVar7 = DAT_0e0730d0;
    iVar16 = extraout_r3;
    if (((uVar17 & 2) == 0) &&
       (uVar17 = FUN_0e080592(DAT_0e0730e0), iVar16 = extraout_r3_01, (uVar17 & 0x10) == 0)) {
      sVar15 = *psVar5;
      sVar2 = *psVar7;
      *(undefined1 *)(extraout_r3_01 + 1) = 0;
      bVar4 = false;
      if (sVar15 == 0) {
        if (sVar2 == 0) goto LAB_0e072f16;
        bVar4 = false;
      }
    }
    else {
      bVar4 = true;
      *(char *)(iVar16 + 1) = *DAT_0e0730d4 + *DAT_0e0730d8;
      sVar15 = *psVar5;
    }
    *(short *)(iVar16 + 2) = sVar15;
    uVar14 = DAT_0e0730dc;
    *(short *)(iVar16 + 4) = *psVar7;
    uVar12 = FUN_0e080592(uVar14);
    *extraout_r3_00 = uVar12;
    iVar16 = FUN_0e06dfac(3,DAT_0e0730c4,8);
    if (iVar16 == 0) goto LAB_0e072f16;
    *psVar7 = 0;
    *psVar5 = 0;
    uVar14 = DAT_0e0730cc;
    if (!bVar4) goto LAB_0e072f16;
    *DAT_0e0730d4 = '\0';
    FUN_0e080598(uVar14,0xfffffffd);
    *DAT_0e0730d8 = '\0';
  }
  FUN_0e080598(DAT_0e073000,0xffffffef);
LAB_0e072f16:
  if (param_1[1] == '\0') {
    iVar16 = FUN_0e08031e(DAT_0e06a0fc);
    if (iVar16 == 1) {
      FUN_0e08033e(DAT_0e06a0fc,0);
      FUN_0e07d788(DAT_0e06a100);
      return;
    }
    return;
  }
  if ((*(char *)((uint)*(byte *)(DAT_0e06a0d0 + 4) * 0xe9 + DAT_0e06a0d0 + 0x1b) == '\0') ||
     (iVar16 = FUN_0e08031e(DAT_0e06a0d4), iVar16 != 0)) {
    return;
  }
  FUN_0e08033e(DAT_0e06a0d4,1);
  FUN_0e07d788(DAT_0e06a0d8);
  return;
}

