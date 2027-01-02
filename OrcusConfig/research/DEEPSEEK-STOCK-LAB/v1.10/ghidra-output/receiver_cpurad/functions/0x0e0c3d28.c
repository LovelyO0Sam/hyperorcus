
void FUN_0e0c3d28(void)

{
  undefined1 uVar1;
  undefined4 *puVar2;
  byte *pbVar3;
  undefined4 *puVar4;
  int *piVar5;
  char *pcVar6;
  int iVar7;
  int iVar8;
  undefined4 *puVar9;
  undefined4 uVar10;
  undefined4 *extraout_r1;
  undefined4 extraout_r1_00;
  byte bVar11;
  char cVar12;
  char *unaff_r5;
  int unaff_r6;
  uint unaff_r8;
  undefined8 uVar13;
  undefined4 uStack0000000c;
  
  do {
    do {
      iVar7 = FUN_0e0c3f6c(2);
      puVar2 = DAT_0e0c3eb4;
      pbVar3 = DAT_0e0c3eb0;
      if ((iVar7 != 0) && (*DAT_0e0c3eac == 0)) {
        uVar10 = DAT_0e0c3eb4[1];
        *(undefined4 *)DAT_0e0c3eb0 = *DAT_0e0c3eb4;
        *(undefined4 *)(pbVar3 + 4) = uVar10;
        iVar7 = FUN_0e0c41b8(pbVar3,8,puVar2,pbVar3 + 8);
        if (iVar7 == 0) {
          *DAT_0e0c3eb8 = *pbVar3 & 0x1f;
        }
      }
      uVar13 = FUN_0e0c3f6c(4);
      piVar5 = DAT_0e0c3ebc;
      puVar4 = DAT_0e0c3eb4;
      puVar2 = DAT_0e0c3ea4;
      puVar9 = (undefined4 *)((ulonglong)uVar13 >> 0x20);
      if (((int)uVar13 != 0) && (*DAT_0e0c3ebc == 0)) {
        uVar10 = DAT_0e0c3eb4[1];
        *DAT_0e0c3ea4 = *DAT_0e0c3eb4;
        puVar2[1] = uVar10;
        thunk_FUN_0e0bcf52(piVar5);
        bVar11 = *(byte *)(unaff_r6 + 2) & 0x3f;
        if (bVar11 == 5) {
          *(undefined4 *)((int)puVar2 + 1) = *puVar4;
          *(undefined4 *)((int)puVar2 + 5) = puVar4[1];
          cVar12 = '\x03';
        }
        else if (bVar11 == 6) {
          cVar12 = *(char *)(unaff_r6 + 4);
          if (cVar12 == '\x01') {
            unaff_r5[1] = *(char *)(unaff_r6 + 5);
            unaff_r5[2] = *(char *)(unaff_r6 + 6);
          }
          else {
            puVar9 = extraout_r1;
            if (cVar12 != '\x02') goto LAB_0e0c3ce4;
            unaff_r5[1] = *(char *)(unaff_r6 + 5);
          }
        }
        else {
          puVar9 = extraout_r1;
          if (bVar11 != 4) goto LAB_0e0c3ce4;
          *(undefined4 *)((int)puVar2 + 1) = *puVar4;
          *(undefined4 *)((int)puVar2 + 5) = puVar4[1];
          cVar12 = '\x04';
        }
        *unaff_r5 = cVar12;
        uVar13 = thunk_FUN_0e0b2bd4();
        pcVar6 = DAT_0e0c3ed4;
        puVar4 = DAT_0e0c3ed0;
        puVar2 = DAT_0e0c3ecc;
        puVar9 = (undefined4 *)((ulonglong)uVar13 >> 0x20);
        if ((int)uVar13 == 0) {
          if (unaff_r8 == 5) {
            *DAT_0e0c3ed0 = *DAT_0e0c3ecc;
            puVar4[1] = puVar2[1];
            puVar9 = puVar2;
          }
          else if (unaff_r8 == 6) {
            if (*(char *)(unaff_r6 + 4) == '\x01') {
              *DAT_0e0c3ed4 = unaff_r5[1];
              pcVar6[1] = unaff_r5[2];
            }
            else if (*(char *)(unaff_r6 + 4) == '\x02') {
              *DAT_0e0c3ed8 = unaff_r5[1];
            }
          }
        }
      }
LAB_0e0c3ce4:
      iVar7 = thunk_FUN_0e0bb67c(DAT_0e0c3ea8,puVar9,0xffffffff,0xffffffff);
    } while (iVar7 == 0);
    unaff_r8 = (uint)*(byte *)(iVar7 + 5);
    uVar1 = *(undefined1 *)(iVar7 + 4);
    switch(*(byte *)(iVar7 + 5)) {
    case 2:
      iVar8 = FUN_0e0c3ff0();
      if (iVar8 == 0) {
        uVar10 = 2;
        goto LAB_0e0c3da4;
      }
      FUN_0e0c3ffe(iVar7 + 6);
      thunk_FUN_0e0b270c();
      break;
    case 3:
      uVar10 = 3;
      goto LAB_0e0c3da4;
    case 4:
      FUN_0e0c3bd8(4,iVar7 + 6,uVar1);
      uVar10 = DAT_0e0c3ec0;
      if (*(char *)(iVar7 + 6) == '\x03') {
        if (*(char *)(iVar7 + 10) == '\x01') {
          uStack0000000c._1_1_ = 6;
        }
        else {
          uStack0000000c._1_1_ = 7;
        }
        uStack0000000c._0_1_ = 0;
        while (iVar8 = thunk_FUN_0e0bb370(uVar10,&uStack0000000c,0,0), iVar8 != 0) {
          thunk_FUN_0e0bc250(0x3f,0);
        }
      }
      if (*(char *)(iVar7 + 6) == '\x06') {
        *(bool *)DAT_0e0c3ec4 = *(char *)(iVar7 + 7) != '\0';
        thunk_FUN_0e0c26a6(DAT_0e0c3ec8);
        thunk_FUN_0e0bc8f0(DAT_0e0c3ec8,extraout_r1_00,0x7a12,0);
      }
      break;
    case 6:
      uVar10 = 6;
LAB_0e0c3da4:
      FUN_0e0c3bd8(uVar10,iVar7 + 6,uVar1);
    }
    thunk_FUN_0e0c27ea(iVar7);
  } while( true );
}

