
void FUN_230019bc(undefined4 param_1,undefined4 *param_2,undefined4 param_3,int param_4)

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
  
  pcVar2 = DAT_23001b88;
  iVar1 = DAT_23001b84;
  cVar15 = '\0';
  puVar10 = param_2;
  local_1c = param_4;
LAB_230019c8:
  do {
    iVar8 = thunk_FUN_0e0bb67c(DAT_23001b8c,puVar10,0xffffffff,0xffffffff,param_1,param_2,param_3);
    if (iVar8 == 0) goto FUN_23001a0c;
    cVar15 = *(char *)(iVar8 + 5);
    uVar13 = *(undefined1 *)(iVar8 + 4);
    switch(cVar15) {
    case '\x02':
      iVar9 = FUN_23001cd4();
      if (iVar9 == 0) {
        uVar11 = 2;
        goto LAB_23001a88;
      }
      FUN_23001ce2(iVar8 + 6);
      thunk_FUN_0e0b270c();
      break;
    case '\x03':
      uVar11 = 3;
      goto LAB_23001a88;
    case '\x04':
      FUN_230018bc(4,iVar8 + 6,uVar13);
      uVar11 = DAT_23001ba4;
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
        *(bool *)DAT_23001ba8 = *(char *)(iVar8 + 7) != '\0';
        thunk_FUN_0e0c26a6(DAT_23001bac);
        param_1 = 0;
        param_2 = (undefined4 *)0x0;
        thunk_FUN_0e0bc8f0(DAT_23001bac,extraout_r1_00,0x7a12,0);
      }
      break;
    case '\x06':
      uVar11 = 6;
LAB_23001a88:
      FUN_230018bc(uVar11,iVar8 + 6,uVar13);
    }
    thunk_FUN_0e0c27ea(iVar8);
FUN_23001a0c:
    iVar8 = FUN_23001c50(2,iVar1);
    puVar10 = DAT_23001b98;
    pbVar4 = DAT_23001b94;
    if ((iVar8 != 0) && (*DAT_23001b90 == 0)) {
      uVar11 = DAT_23001b98[1];
      *(undefined4 *)DAT_23001b94 = *DAT_23001b98;
      *(undefined4 *)(pbVar4 + 4) = uVar11;
      iVar8 = FUN_23001e9c(pbVar4,8,puVar10,pbVar4 + 8);
      if (iVar8 == 0) {
        *DAT_23001b9c = *pbVar4 & 0x1f;
      }
    }
    uVar16 = FUN_23001c50(4,iVar1);
    piVar6 = DAT_23001ba0;
    puVar5 = DAT_23001b98;
    pcVar3 = DAT_23001b88;
    puVar10 = (undefined4 *)((ulonglong)uVar16 >> 0x20);
  } while (((int)uVar16 == 0) || (*DAT_23001ba0 != 0));
  uVar11 = DAT_23001b98[1];
  *(undefined4 *)DAT_23001b88 = *DAT_23001b98;
  *(undefined4 *)(pcVar3 + 4) = uVar11;
  thunk_FUN_0e0bcf52(piVar6);
  bVar12 = *(byte *)(iVar1 + 2) & 0x3f;
  if (bVar12 == 5) {
    *(undefined4 *)(pcVar3 + 1) = *puVar5;
    *(undefined4 *)(pcVar3 + 5) = puVar5[1];
    cVar14 = '\x03';
LAB_23001b18:
    uVar13 = 9;
  }
  else {
    if (bVar12 != 6) {
      puVar10 = extraout_r1;
      if (bVar12 == 4) {
        *(undefined4 *)(pcVar3 + 1) = *puVar5;
        *(undefined4 *)(pcVar3 + 5) = puVar5[1];
        cVar14 = '\x04';
        goto LAB_23001b18;
      }
      goto LAB_230019c8;
    }
    cVar14 = *(char *)(iVar1 + 4);
    if (cVar14 == '\x01') {
      uVar13 = 3;
      pcVar2[1] = *(char *)(iVar1 + 5);
      pcVar2[2] = *(char *)(iVar1 + 6);
    }
    else {
      puVar10 = extraout_r1;
      if (cVar14 != '\x02') goto LAB_230019c8;
      pcVar2[1] = *(char *)(iVar1 + 5);
      uVar13 = 2;
    }
  }
  *pcVar2 = cVar14;
  uVar16 = thunk_FUN_0e0b2bd4(pcVar2,uVar13);
  pcVar3 = DAT_23001bb8;
  puVar7 = DAT_23001bb4;
  puVar5 = DAT_23001bb0;
  puVar10 = (undefined4 *)((ulonglong)uVar16 >> 0x20);
  if ((int)uVar16 == 0) {
    if (cVar15 == '\x05') {
      *DAT_23001bb4 = *DAT_23001bb0;
      puVar7[1] = puVar5[1];
      puVar10 = puVar5;
    }
    else if (cVar15 == '\x06') {
      if (*(char *)(iVar1 + 4) == '\x01') {
        *DAT_23001bb8 = pcVar2[1];
        pcVar3[1] = pcVar2[2];
      }
      else if (*(char *)(iVar1 + 4) == '\x02') {
        *DAT_23001bbc = pcVar2[1];
      }
    }
  }
  goto LAB_230019c8;
}

