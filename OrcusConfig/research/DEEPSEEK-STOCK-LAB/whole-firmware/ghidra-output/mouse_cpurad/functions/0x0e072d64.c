
void FUN_0e072d64(char *param_1)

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
  
  psVar5 = DAT_0e072fb0;
  *DAT_0e072fb0 = *DAT_0e072fb0 + 1;
  iVar16 = DAT_0e072fb4;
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
    FUN_0e072c60((int)local_62,(int)local_60,&local_5e,&local_5c);
    cVar1 = *(char *)((uint)*(byte *)(iVar16 + 4) * 0xe9 + iVar16 + 0x5f);
    iVar16 = (int)cVar1;
    iVar13 = (int)local_5c;
    local_62 = local_5e;
    local_60 = local_5c;
    if (*DAT_0e072fb8 != iVar16) {
      *DAT_0e072fb8 = cVar1;
      *DAT_0e072fbc = 0;
      *DAT_0e072fc0 = iVar16 + 10;
    }
    puVar6 = DAT_0e072fbc;
    if (iVar16 != 0) {
      lVar3 = (ulonglong)*DAT_0e072fc0 * (ulonglong)(uint)(int)local_5e;
      uVar18 = (uint)lVar3;
      uVar17 = *DAT_0e072fbc;
      uVar19 = uVar18 + uVar17;
      iVar20 = *DAT_0e072fc0 * ((int)local_5e >> 0x1f) + (int)((ulonglong)lVar3 >> 0x20) +
               ((int)uVar17 >> 0x1f) + (uint)CARRY4(uVar18,uVar17);
      iVar16 = FUN_0e068208(uVar19,iVar20,10,0);
      if (iVar20 < (int)(uint)(uVar19 < 0x50000)) {
        if ((int)((iVar20 + 1) - (uint)(uVar19 < DAT_0e072fc4)) < 0 ==
            (SBORROW4(iVar20,-1) != SBORROW4(iVar20 + 1,(uint)(uVar19 < DAT_0e072fc4)))) {
          uVar19 = uVar19 + iVar16 * -10;
          local_62 = (short)iVar16;
        }
        else {
          uVar19 = 0;
          local_62 = (short)DAT_0e072fdc;
        }
      }
      else {
        uVar19 = 0;
        local_62 = 0x7fff;
      }
      *puVar6 = uVar19;
    }
    iVar16 = (int)*DAT_0e072fc8 + (int)local_62;
    if (iVar16 < 0x8000) {
      if (iVar16 < -0x8000) {
        sVar15 = (short)DAT_0e072fdc;
      }
      else {
        sVar15 = (short)iVar16;
      }
    }
    else {
      sVar15 = 0x7fff;
    }
    *DAT_0e072fc8 = sVar15;
    iVar13 = *DAT_0e072fcc + iVar13;
    if (iVar13 < 0x8000) {
      if (iVar13 < -0x8000) {
        sVar15 = (short)DAT_0e072fdc;
      }
      else {
        sVar15 = (short)iVar13;
      }
    }
    else {
      sVar15 = 0x7fff;
    }
    *DAT_0e072fcc = sVar15;
  }
  iVar16 = FUN_0e06ffc8();
  if (iVar16 == 1) {
    iVar16 = thunk_FUN_23003f48();
    uVar14 = DAT_0e072fd0;
    psVar7 = DAT_0e072fcc;
    psVar5 = DAT_0e072fc8;
    if (iVar16 != 7) {
      bVar4 = false;
      if (*DAT_0e072fc8 != 0 || *DAT_0e072fcc != 0) {
        iVar16 = FUN_0e080526(DAT_0e072fd8);
        if (iVar16 << 0x1a < 0) {
          FUN_0e08052c(DAT_0e072fd8,0xffffffdf);
          psVar9 = DAT_0e072fe4;
          *psVar5 = *psVar5 + *DAT_0e072fe0;
          *psVar7 = *psVar7 + *psVar9;
        }
        local_58 = *psVar5;
        local_56 = *psVar7;
        uVar14 = thunk_FUN_23003fd0(9,&local_5c);
        iVar16 = FUN_0e06ec84(uVar14,1);
        if (iVar16 == 1) {
          *psVar7 = 0;
          *psVar5 = 0;
        }
        bVar4 = true;
      }
      iVar16 = FUN_0e080526(DAT_0e072fd0);
      if ((iVar16 << 0x1e < 0) || (iVar16 = FUN_0e080526(DAT_0e072fd8), iVar16 << 0x1b < 0)) {
        pcVar10 = DAT_0e072fe8;
        pcVar8 = DAT_0e072fd4;
        local_59 = *DAT_0e072fd4 + *DAT_0e072fe8;
        iVar16 = thunk_FUN_23003fd0(8,&local_5c);
        uVar14 = DAT_0e072fd0;
        if (iVar16 != 1) goto LAB_0e072fa8;
        *pcVar8 = '\0';
        *pcVar10 = '\0';
        FUN_0e08052c(uVar14,0xfffffffd);
        FUN_0e08052c(DAT_0e072fd8,0xffffffef);
      }
      else {
LAB_0e072fa8:
        if (!bVar4) goto LAB_0e072eee;
      }
      FUN_0e06d678();
      goto LAB_0e072eee;
    }
    *DAT_0e072fcc = 0;
    *psVar5 = 0;
    iVar16 = FUN_0e080526(uVar14);
    if ((-1 < iVar16 << 0x1e) && (iVar16 = FUN_0e080526(DAT_0e072fd8), -1 < iVar16 << 0x1b))
    goto LAB_0e072eee;
    uVar14 = DAT_0e072fd0;
    *DAT_0e072fd4 = '\0';
    FUN_0e08052c(uVar14,0xfffffffd);
  }
  else {
    iVar16 = FUN_0e06ffc8();
    psVar5 = DAT_0e0730a0;
    puVar11 = DAT_0e07309c;
    if (iVar16 != 0) goto LAB_0e072eee;
    *DAT_0e07309c = 0;
    puVar11[1] = 0;
    puVar11[2] = 0;
    puVar11[3] = 0;
    puVar11[4] = 0;
    puVar11[5] = 0;
    puVar11[6] = 0;
    puVar11[7] = 0;
    uVar17 = FUN_0e080526(DAT_0e0730a4);
    psVar7 = DAT_0e0730a8;
    iVar16 = extraout_r3;
    if (((uVar17 & 2) == 0) &&
       (uVar17 = FUN_0e080526(DAT_0e0730b8), iVar16 = extraout_r3_01, (uVar17 & 0x10) == 0)) {
      sVar15 = *psVar5;
      sVar2 = *psVar7;
      *(undefined1 *)(extraout_r3_01 + 1) = 0;
      bVar4 = false;
      if (sVar15 == 0) {
        if (sVar2 == 0) goto LAB_0e072eee;
        bVar4 = false;
      }
    }
    else {
      bVar4 = true;
      *(char *)(iVar16 + 1) = *DAT_0e0730ac + *DAT_0e0730b0;
      sVar15 = *psVar5;
    }
    *(short *)(iVar16 + 2) = sVar15;
    uVar14 = DAT_0e0730b4;
    *(short *)(iVar16 + 4) = *psVar7;
    uVar12 = FUN_0e080526(uVar14);
    *extraout_r3_00 = uVar12;
    iVar16 = FUN_0e06df88(3,DAT_0e07309c,8);
    if (iVar16 == 0) goto LAB_0e072eee;
    *psVar7 = 0;
    *psVar5 = 0;
    uVar14 = DAT_0e0730a4;
    if (!bVar4) goto LAB_0e072eee;
    *DAT_0e0730ac = '\0';
    FUN_0e08052c(uVar14,0xfffffffd);
    *DAT_0e0730b0 = '\0';
  }
  FUN_0e08052c(DAT_0e072fd8,0xffffffef);
LAB_0e072eee:
  if (param_1[1] == '\0') {
    FUN_0e06a0dc();
    return;
  }
  FUN_0e06a0a4();
  return;
}

