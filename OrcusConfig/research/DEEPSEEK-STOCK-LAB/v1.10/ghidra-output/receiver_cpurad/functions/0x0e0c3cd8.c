
void FUN_0e0c3cd8(undefined4 param_1,undefined4 *param_2,undefined4 param_3,int param_4)

{
  int iVar1;
  char *pcVar2;
  char *pcVar3;
  byte *pbVar4;
  undefined4 *puVar5;
  int *piVar6;
  undefined4 *puVar7;
  int iVar8;
  int iVar9;
  undefined4 *puVar10;
  undefined4 uVar11;
  undefined4 *extraout_r1;
  undefined4 extraout_r1_00;
  byte bVar12;
  undefined1 uVar13;
  char cVar14;
  char cVar15;
  undefined8 uVar16;
  int local_1c;
  
  pcVar2 = DAT_0e0c3ea4;
  iVar1 = DAT_0e0c3ea0;
  cVar15 = '\0';
  puVar10 = param_2;
  local_1c = param_4;
LAB_0e0c3ce4:
  do {
    iVar8 = thunk_FUN_0e0bb67c(DAT_0e0c3ea8,puVar10,0xffffffff,0xffffffff,param_1,param_2,param_3);
    if (iVar8 == 0) goto FUN_0e0c3d28;
    cVar15 = *(char *)(iVar8 + 5);
    uVar13 = *(undefined1 *)(iVar8 + 4);
    switch(cVar15) {
    case '\x02':
      iVar9 = FUN_0e0c3ff0();
      if (iVar9 == 0) {
        uVar11 = 2;
        goto LAB_0e0c3da4;
      }
      FUN_0e0c3ffe(iVar8 + 6);
      thunk_FUN_0e0b270c();
      break;
    case '\x03':
      uVar11 = 3;
      goto LAB_0e0c3da4;
    case '\x04':
      FUN_0e0c3bd8(4,iVar8 + 6,uVar13);
      uVar11 = DAT_0e0c3ec0;
      if (*(char *)(iVar8 + 6) == '\x03') {
        if (*(char *)(iVar8 + 10) == '\x01') {
          uVar13 = 6;
        }
        else {
          uVar13 = 7;
        }
        local_1c = (uint)CONCAT21((short)((uint)local_1c >> 0x10),uVar13) << 8;
        while (iVar9 = thunk_FUN_0e0bb370(uVar11,&local_1c,0,0), iVar9 != 0) {
          thunk_FUN_0e0bc250(0x3f,0);
        }
      }
      if (*(char *)(iVar8 + 6) == '\x06') {
        *(bool *)DAT_0e0c3ec4 = *(char *)(iVar8 + 7) != '\0';
        thunk_FUN_0e0c26a6(DAT_0e0c3ec8);
        param_1 = 0;
        param_2 = (undefined4 *)0x0;
        thunk_FUN_0e0bc8f0(DAT_0e0c3ec8,extraout_r1_00,0x7a12,0);
      }
      break;
    case '\x06':
      uVar11 = 6;
LAB_0e0c3da4:
      FUN_0e0c3bd8(uVar11,iVar8 + 6,uVar13);
    }
    thunk_FUN_0e0c27ea(iVar8);
FUN_0e0c3d28:
    iVar8 = FUN_0e0c3f6c(2,iVar1);
    puVar10 = DAT_0e0c3eb4;
    pbVar4 = DAT_0e0c3eb0;
    if ((iVar8 != 0) && (*DAT_0e0c3eac == 0)) {
      uVar11 = DAT_0e0c3eb4[1];
      *(undefined4 *)DAT_0e0c3eb0 = *DAT_0e0c3eb4;
      *(undefined4 *)(pbVar4 + 4) = uVar11;
      iVar8 = FUN_0e0c41b8(pbVar4,8,puVar10,pbVar4 + 8);
      if (iVar8 == 0) {
        *DAT_0e0c3eb8 = *pbVar4 & 0x1f;
      }
    }
    uVar16 = FUN_0e0c3f6c(4,iVar1);
    piVar6 = DAT_0e0c3ebc;
    puVar5 = DAT_0e0c3eb4;
    pcVar3 = DAT_0e0c3ea4;
    puVar10 = (undefined4 *)((ulonglong)uVar16 >> 0x20);
  } while (((int)uVar16 == 0) || (*DAT_0e0c3ebc != 0));
  uVar11 = DAT_0e0c3eb4[1];
  *(undefined4 *)DAT_0e0c3ea4 = *DAT_0e0c3eb4;
  *(undefined4 *)(pcVar3 + 4) = uVar11;
  thunk_FUN_0e0bcf52(piVar6);
  bVar12 = *(byte *)(iVar1 + 2) & 0x3f;
  if (bVar12 == 5) {
    *(undefined4 *)(pcVar3 + 1) = *puVar5;
    *(undefined4 *)(pcVar3 + 5) = puVar5[1];
    cVar14 = '\x03';
LAB_0e0c3e34:
    uVar13 = 9;
  }
  else {
    if (bVar12 != 6) {
      puVar10 = extraout_r1;
      if (bVar12 == 4) {
        *(undefined4 *)(pcVar3 + 1) = *puVar5;
        *(undefined4 *)(pcVar3 + 5) = puVar5[1];
        cVar14 = '\x04';
        goto LAB_0e0c3e34;
      }
      goto LAB_0e0c3ce4;
    }
    cVar14 = *(char *)(iVar1 + 4);
    if (cVar14 == '\x01') {
      uVar13 = 3;
      pcVar2[1] = *(char *)(iVar1 + 5);
      pcVar2[2] = *(char *)(iVar1 + 6);
    }
    else {
      puVar10 = extraout_r1;
      if (cVar14 != '\x02') goto LAB_0e0c3ce4;
      pcVar2[1] = *(char *)(iVar1 + 5);
      uVar13 = 2;
    }
  }
  *pcVar2 = cVar14;
  uVar16 = thunk_FUN_0e0b2bd4(pcVar2,uVar13);
  pcVar3 = DAT_0e0c3ed4;
  puVar7 = DAT_0e0c3ed0;
  puVar5 = DAT_0e0c3ecc;
  puVar10 = (undefined4 *)((ulonglong)uVar16 >> 0x20);
  if ((int)uVar16 == 0) {
    if (cVar15 == '\x05') {
      *DAT_0e0c3ed0 = *DAT_0e0c3ecc;
      puVar7[1] = puVar5[1];
      puVar10 = puVar5;
    }
    else if (cVar15 == '\x06') {
      if (*(char *)(iVar1 + 4) == '\x01') {
        *DAT_0e0c3ed4 = pcVar2[1];
        pcVar3[1] = pcVar2[2];
      }
      else if (*(char *)(iVar1 + 4) == '\x02') {
        *DAT_0e0c3ed8 = pcVar2[1];
      }
    }
  }
  goto LAB_0e0c3ce4;
}

