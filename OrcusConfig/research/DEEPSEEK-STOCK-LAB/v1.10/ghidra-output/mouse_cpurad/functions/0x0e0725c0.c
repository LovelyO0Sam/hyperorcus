
void FUN_0e0725c0(void)

{
  undefined2 uVar1;
  byte bVar2;
  int iVar3;
  undefined1 *puVar4;
  undefined4 uVar5;
  char *pcVar6;
  undefined1 uVar7;
  undefined1 uVar8;
  int iVar9;
  undefined1 *puVar10;
  undefined4 extraout_r1;
  int extraout_r1_00;
  undefined4 extraout_r1_01;
  undefined4 uVar11;
  int extraout_r1_02;
  undefined4 extraout_r1_03;
  undefined1 extraout_r2;
  undefined1 extraout_r2_00;
  undefined1 extraout_r2_01;
  char cVar12;
  undefined8 uVar13;
  
  iVar9 = DAT_0e072874;
  *(uint *)(DAT_0e072874 + 0x7e4) = *(uint *)(DAT_0e072874 + 0x7e4) & 0xff000fff | 0x12c000;
  iVar3 = DAT_0e072878;
  if (*(int *)(DAT_0e072878 + 0x458) != -1) {
    *(undefined4 *)(iVar9 + 0x734) = *(undefined4 *)(DAT_0e072878 + 0x458);
  }
  if (*(int *)(iVar3 + 0x45c) != -1) {
    *(undefined4 *)(iVar9 + 0x738) = *(undefined4 *)(iVar3 + 0x45c);
  }
  if (*(int *)(iVar3 + 0x460) != -1) {
    *(undefined4 *)(DAT_0e072874 + 0x73c) = *(undefined4 *)(iVar3 + 0x460);
  }
  iVar9 = DAT_0e072878;
  if (*(int *)(DAT_0e072878 + 0x464) != -1) {
    *(undefined4 *)(DAT_0e072874 + 0x740) = *(undefined4 *)(DAT_0e072878 + 0x464);
  }
  if (*(int *)(iVar9 + 0x468) != -1) {
    *(undefined4 *)(DAT_0e072874 + 0x74c) = *(undefined4 *)(iVar9 + 0x468);
  }
  if (*(int *)(iVar9 + 0x46c) != -1) {
    *(undefined4 *)(DAT_0e072874 + 0x7d8) = *(undefined4 *)(iVar9 + 0x46c);
  }
  iVar9 = DAT_0e072878;
  if (*(int *)(DAT_0e072878 + 0x470) != -1) {
    *(undefined4 *)(DAT_0e072874 + 0x840) = *(undefined4 *)(DAT_0e072878 + 0x470);
  }
  if (*(int *)(iVar9 + 0x474) != -1) {
    *(undefined4 *)(DAT_0e072874 + 0x844) = *(undefined4 *)(iVar9 + 0x474);
  }
  iVar3 = DAT_0e072874;
  if (*(int *)(iVar9 + 0x478) != -1) {
    *(undefined4 *)(DAT_0e072874 + 0x848) = *(undefined4 *)(iVar9 + 0x478);
  }
  if (*(int *)(DAT_0e072878 + 0x47c) != -1) {
    *(undefined4 *)(DAT_0e072874 + 0x84c) = *(undefined4 *)(DAT_0e072878 + 0x47c);
  }
  iVar9 = DAT_0e072874;
  if ((*(int *)(iVar3 + 0x8a0) == -0x80000000) || (*(int *)(iVar3 + 0x8a0) == DAT_0e07287c)) {
    *(undefined4 *)(DAT_0e072874 + 0x8a0) = DAT_0e072880;
  }
  puVar10 = DAT_0e072888;
  *(undefined4 *)(iVar9 + 0x8a4) = DAT_0e072884;
  uVar5 = DAT_0e072890;
  *(undefined4 *)(iVar9 + 0x7ac) = DAT_0e07288c;
  pcVar6 = DAT_0e072898;
  *(undefined4 *)(iVar9 + 0x7b0) = DAT_0e072894;
  puVar4 = DAT_0e072888;
  *(undefined4 *)(iVar9 + 0x7b4) = DAT_0e07289c;
  FUN_0e07430c(puVar10);
  uVar11 = extraout_r1;
LAB_0e0726d4:
  uVar13 = FUN_0e07d724(uVar5,uVar11,0xffffffff,0xffffffff);
  uVar11 = (undefined4)((ulonglong)uVar13 >> 0x20);
  iVar9 = (int)uVar13;
  switch(*(undefined1 *)(iVar9 + 5)) {
  case 0:
    if (*pcVar6 != '\0') {
      FUN_0e0742c0();
      *pcVar6 = '\0';
    }
    FUN_0e0886b6(DAT_0e072888,0,0x14);
    uVar8 = FUN_0e0725b0(*(undefined1 *)(iVar9 + 6));
    puVar4[1] = uVar8;
    uVar7 = FUN_0e080556(*(undefined1 *)(iVar9 + 7));
    uVar8 = *(undefined1 *)(iVar9 + 8);
    puVar4[4] = uVar7;
    puVar4[5] = uVar8;
    break;
  case 1:
    if (*pcVar6 != '\0') {
      FUN_0e0742c0();
      *pcVar6 = '\0';
    }
    FUN_0e0886b6(DAT_0e072888,0,0x14);
    uVar7 = FUN_0e0725b0(*(undefined1 *)(iVar9 + 6));
    uVar8 = *(undefined1 *)(iVar9 + 8);
    puVar4[1] = uVar7;
    puVar4[5] = uVar8;
    puVar4[6] = *(undefined1 *)(iVar9 + 9);
    *(undefined4 *)(puVar4 + 8) = 10;
    uVar8 = FUN_0e080556(*(undefined1 *)(iVar9 + 7));
    puVar4[4] = uVar8;
    *puVar4 = 3;
    break;
  case 2:
    if (*pcVar6 != '\0') {
      FUN_0e0742c0();
      *pcVar6 = '\0';
    }
    FUN_0e0886b6(DAT_0e072888,0,0x14);
    uVar8 = *(undefined1 *)(iVar9 + 6);
    uVar7 = *(undefined1 *)(iVar9 + 8);
    if (*(char *)(iVar9 + 9) == '\0') {
      uVar13 = FUN_0e080556(*(undefined1 *)(iVar9 + 7));
      uVar8 = FUN_0e0725b0(uVar8,(int)((ulonglong)uVar13 >> 0x20),(int)uVar13);
      bVar2 = *(byte *)(iVar9 + 0xb);
      puVar4[1] = uVar8;
      if (bVar2 == 0) {
        puVar4[4] = extraout_r2;
        puVar4[6] = uVar7;
        if (extraout_r1_00 != 0) {
          if (extraout_r1_00 == 1) {
            uVar8 = 2;
          }
          else {
            if (extraout_r1_00 != 2) {
              if (extraout_r1_00 == 0xff) {
                puVar4[5] = 0xff;
              }
              goto LAB_0e0727aa;
            }
            uVar8 = 1;
          }
          puVar4[5] = uVar8;
        }
LAB_0e0727aa:
        *puVar4 = 1;
        FUN_0e074148(puVar4);
        *pcVar6 = '\x01';
        goto LAB_0e0727b6;
      }
      puVar4[6] = uVar7;
      puVar4[4] = extraout_r2;
      if (extraout_r1_00 != 0) {
        if (extraout_r1_00 == 1) {
          uVar8 = 2;
        }
        else {
          if (extraout_r1_00 != 2) {
            if (extraout_r1_00 == 0xff) {
              puVar4[5] = 0xff;
            }
            goto LAB_0e0727e2;
          }
          uVar8 = 1;
        }
        puVar4[5] = uVar8;
      }
LAB_0e0727e2:
      uVar8 = 5;
      *(uint *)(puVar4 + 8) = (uint)bVar2;
    }
    else {
      uVar8 = FUN_0e0725b0(uVar8,*(undefined1 *)(iVar9 + 0xc));
      puVar4[7] = extraout_r2_00;
      puVar4[1] = uVar8;
      uVar8 = *(undefined1 *)(iVar9 + 7);
      puVar4[6] = uVar7;
      uVar8 = FUN_0e080556(uVar8);
      puVar4[4] = uVar8;
      if (extraout_r1_02 != 0) {
        if (extraout_r1_02 == 1) {
          uVar8 = 2;
        }
        else {
          if (extraout_r1_02 != 2) {
            if (extraout_r1_02 == 0xff) {
              puVar4[5] = 0xff;
            }
            goto LAB_0e07281c;
          }
          uVar8 = 1;
        }
        puVar4[5] = uVar8;
      }
LAB_0e07281c:
      uVar8 = 6;
    }
    *puVar4 = uVar8;
    goto LAB_0e0727b6;
  case 3:
    if (*pcVar6 != '\0') {
      FUN_0e0742c0();
      *pcVar6 = '\0';
    }
    FUN_0e0886b6(DAT_0e072888,0,0x14);
    uVar8 = *(undefined1 *)(iVar9 + 6);
    *puVar4 = 2;
    uVar7 = FUN_0e0725b0(uVar8);
    uVar8 = *(undefined1 *)(iVar9 + 8);
    puVar4[1] = uVar7;
    puVar4[5] = uVar8;
    cVar12 = *(char *)(iVar9 + 0xc);
    if (cVar12 != '\0') {
      if (cVar12 == '\x01') {
        puVar4[4] = extraout_r2_01;
      }
      else {
        if (cVar12 == '\x02') {
          uVar8 = 1;
        }
        else {
          if (cVar12 != -1) goto LAB_0e0727b6;
          uVar8 = 0xff;
        }
        puVar4[4] = uVar8;
      }
    }
LAB_0e0727b6:
    puVar10 = puVar4;
    goto LAB_0e0727b8;
  case 4:
    if (*pcVar6 != '\0') {
      FUN_0e0742c0();
      *pcVar6 = '\0';
    }
    FUN_0e0886b6(DAT_0e0728dc,0,0x14);
    uVar8 = *(undefined1 *)(iVar9 + 6);
    *puVar4 = 4;
    uVar8 = FUN_0e0725b0(uVar8);
    uVar1 = *(undefined2 *)(iVar9 + 8);
    puVar4[1] = uVar8;
    *(undefined2 *)(puVar4 + 4) = uVar1;
    *(undefined4 *)(puVar4 + 8) = 10;
    break;
  default:
    goto switchD_0e0726ec_default;
  }
  puVar10 = DAT_0e072888;
LAB_0e0727b8:
  FUN_0e074148(puVar10);
  cVar12 = '\x01';
  uVar11 = extraout_r1_01;
  goto LAB_0e0727be;
switchD_0e0726ec_default:
  if (*pcVar6 != '\0') {
    FUN_0e0742c0();
    cVar12 = '\0';
    uVar11 = extraout_r1_03;
LAB_0e0727be:
    *pcVar6 = cVar12;
  }
  goto LAB_0e0726d4;
}

