
void FUN_0e07f3b0(void)

{
  ushort uVar1;
  ushort uVar2;
  undefined4 uVar3;
  undefined4 *puVar4;
  int *piVar5;
  byte *pbVar6;
  ushort *puVar7;
  ushort *puVar8;
  char *pcVar9;
  char *pcVar10;
  char *pcVar11;
  uint uVar12;
  undefined4 uVar13;
  int iVar14;
  char cVar15;
  byte bVar16;
  undefined1 uVar17;
  undefined4 extraout_r2;
  uint uVar18;
  undefined1 *puVar19;
  int iVar20;
  undefined4 *puVar21;
  uint uVar22;
  uint uVar23;
  uint uVar24;
  bool bVar25;
  bool bVar26;
  byte local_35;
  undefined4 local_34;
  uint local_30;
  uint local_2c;
  
  puVar4 = DAT_0e07f680;
  uVar3 = DAT_0e07f67c;
  do {
    FUN_0e07d494(uVar3,&local_34,0xffffffff,0xffffffff);
    FUN_0e087d88(DAT_0e07f684,1);
    pbVar6 = DAT_0e07f68c;
    piVar5 = DAT_0e07f688;
    while (*piVar5 != 0) {
      FUN_0e07e2c0(4,0);
      if ((byte)(*pbVar6 + 1) < 2) {
        *pbVar6 = *pbVar6 + 1;
      }
      else {
        *pbVar6 = 0;
        if ((code *)*puVar4 != (code *)0x0) {
          (*(code *)*puVar4)();
        }
        thunk_FUN_0e085394(200);
        if ((code *)*DAT_0e07f690 != (code *)0x0) {
          (*(code *)*DAT_0e07f690)();
        }
        FUN_0e087d88(piVar5,0);
      }
    }
    *pbVar6 = 0;
    puVar21 = DAT_0e07f78c;
    pcVar11 = DAT_0e07f6c0;
    pcVar10 = DAT_0e07f6bc;
    pcVar9 = DAT_0e07f6b0;
    puVar8 = DAT_0e07f698;
    puVar7 = DAT_0e07f694;
    cVar15 = (char)local_30;
    switch(local_34) {
    case 1:
      if ((*DAT_0e07f784 != '\0') || ((*DAT_0e07f788 & 0xf7) != 0xb7)) {
        if ((code *)*DAT_0e07f78c != (code *)0x0) {
          (*(code *)*DAT_0e07f78c)();
        }
        if ((code *)*puVar4 != (code *)0x0) {
          (*(code *)*puVar4)();
        }
        thunk_FUN_0e085394(100);
        if ((code *)*DAT_0e07f790 != (code *)0x0) {
          (*(code *)*DAT_0e07f790)();
        }
        iVar14 = FUN_0e07f310();
        piVar5 = DAT_0e07f794;
        if (iVar14 == 0) {
          *DAT_0e07f794 = *DAT_0e07f794 + 1;
          iVar20 = *piVar5;
          bVar26 = SBORROW4(iVar20,1);
          iVar14 = iVar20 + -1;
          bVar25 = iVar20 == 1;
          while (!bVar25 && iVar14 < 0 == bVar26) {
            FUN_0e087d88(DAT_0e07f794,0);
            FUN_0e07eaf8();
switchD_0e07f3e8_caseD_a:
            puVar21 = DAT_0e07f78c;
            if ((code *)*DAT_0e07f78c != (code *)0x0) {
              (*(code *)*DAT_0e07f78c)();
            }
            if ((code *)*puVar4 != (code *)0x0) {
              (*(code *)*puVar4)();
            }
            thunk_FUN_0e085394(100);
            if ((code *)*DAT_0e07f790 != (code *)0x0) {
              (*(code *)*DAT_0e07f790)();
            }
            iVar14 = FUN_0e07f310();
            piVar5 = DAT_0e07f794;
            if (iVar14 != 0) goto LAB_0e07f76e;
            *DAT_0e07f794 = *DAT_0e07f794 + 1;
            iVar20 = *piVar5;
            bVar26 = SBORROW4(iVar20,2);
            iVar14 = iVar20 + -2;
            bVar25 = iVar20 == 2;
          }
          FUN_0e07eeb4();
        }
        else {
LAB_0e07f76e:
          FUN_0e087d88(DAT_0e07f794,0);
          if ((code *)*DAT_0e07f798 != (code *)0x0) {
            (*(code *)*DAT_0e07f798)();
          }
        }
        if ((code *)*puVar21 != (code *)0x0) {
          (*(code *)*puVar21)();
        }
      }
      break;
    case 2:
      uVar24 = local_30 & 0xff;
      uVar18 = local_2c & 0xffff;
      *DAT_0e07f694 = (ushort)local_30;
      uVar23 = (local_30 & 0xffff) >> 8;
      *puVar8 = (ushort)local_2c;
      uVar22 = local_2c & 0xff;
      FUN_0e06dabc(0x48,uVar24);
      FUN_0e06dabc(0x49,uVar23);
      uVar18 = uVar18 >> 8;
      FUN_0e06dabc(0x4a,uVar22);
      FUN_0e06dabc(0x4b,uVar18);
      FUN_0e06dabc(0x47,1);
      if ((*DAT_0e07f69c == '\x04') &&
         (*(char *)((uint)*(byte *)(DAT_0e07f6a0 + 4) * 0xe9 + DAT_0e07f6a0 + 0x5d) != '\0')) {
        uVar12 = 3;
        uVar13 = 4;
      }
      else {
        uVar12 = FUN_0e085e9c(*DAT_0e07f69c,*puVar7);
        uVar13 = extraout_r2;
      }
      pbVar6 = DAT_0e07f6a4;
      if (*DAT_0e07f6a4 != uVar12) {
        (*DAT_0e07f6a8)(uVar13,uVar12);
        *pbVar6 = (byte)uVar12;
        FUN_0e06dabc(0x48,uVar24);
        FUN_0e06dabc(0x49,uVar23);
        FUN_0e06dabc(0x4a,uVar22);
        goto LAB_0e07f4da;
      }
      break;
    case 3:
      bVar16 = (byte)local_2c;
      (*DAT_0e07f6a8)(local_30 & 0xff,local_2c & 0xff);
      puVar7 = DAT_0e07f698;
      *DAT_0e07f69c = cVar15;
      *DAT_0e07f6a4 = bVar16;
      uVar1 = *puVar7;
      uVar2 = *DAT_0e07f694;
      FUN_0e06dabc(0x48,(char)*DAT_0e07f694);
      FUN_0e06dabc(0x49,uVar2 >> 8);
      FUN_0e06dabc(0x4a,(char)uVar1);
      uVar18 = (uint)(uVar1 >> 8);
LAB_0e07f4da:
      FUN_0e06dabc(0x4b,uVar18);
      FUN_0e06dabc(0x47,1);
      puVar19 = DAT_0e07f6ac;
      goto LAB_0e07f4ea;
    case 4:
      *DAT_0e07f6b0 = local_30 != 0;
      FUN_0e06dabc(0x7f,0xd);
      uVar13 = 0x48;
      cVar15 = *pcVar9 + -4;
      goto LAB_0e07f556;
    case 5:
      *DAT_0e07f6b4 = (char)local_30;
      puVar19 = DAT_0e07f6ac;
      uVar18 = local_30 & 0xf;
      uVar17 = (undefined1)uVar18;
      if ((local_30 & 0xf0) == 0x80) {
        if (uVar18 == 7) {
          uVar17 = 1;
          goto LAB_0e07f580;
        }
      }
      else {
        if ((local_30 & 0xf0) == 0x10) {
          if (uVar18 != 3) {
            if (uVar18 == 5) {
              uVar17 = 4;
            }
            else {
              if (uVar18 != 7) goto LAB_0e07f4ea;
              uVar17 = 5;
            }
          }
        }
        else {
          if ((local_30 & 0xff) != 1) goto LAB_0e07f4ea;
          uVar17 = 2;
        }
LAB_0e07f580:
        *DAT_0e07f6ac = uVar17;
      }
LAB_0e07f4ea:
      FUN_0e07eb74(*puVar19);
      break;
    case 6:
      uVar13 = 0x56;
      if (local_30 != 0) {
        bVar16 = 0xd;
      }
      else {
        bVar16 = 0;
      }
      *(bool *)DAT_0e07f6b8 = local_30 != 0;
      goto LAB_0e07f5b4;
    case 7:
      *DAT_0e07f6bc = local_30 != 0;
      FUN_0e06dabc(0x7f,0xd);
      uVar13 = 0x4f;
      if (*pcVar10 == '\0') {
        cVar15 = -0x80;
      }
      else {
        cVar15 = -0x7e;
      }
      goto LAB_0e07f556;
    case 8:
      *DAT_0e07f6c0 = (char)local_30;
      FUN_0e06dabc(0x7f,5);
      FUN_0e06dabc(0x78,0x80);
      uVar13 = 0x77;
      cVar15 = *pcVar11;
LAB_0e07f556:
      FUN_0e06dabc(uVar13,cVar15);
      bVar16 = 0;
      uVar13 = 0x7f;
LAB_0e07f5b4:
      FUN_0e06dabc(uVar13,bVar16);
      break;
    case 9:
      local_35 = 0;
      *(bool *)DAT_0e07f6c4 = local_30 != 0;
      if (local_30 == 0) {
        FUN_0e06db2c(0x40,&local_35);
        local_35 = local_35 | 0x80;
      }
      else {
        FUN_0e06dabc(0x77,0x40);
        FUN_0e06dabc(0x78,1);
        FUN_0e06dabc(0x79,0x14);
        FUN_0e06dabc(0x7a,10);
        FUN_0e06dabc(0x7b,0x50);
        FUN_0e06dabc(0x7c,10);
        FUN_0e06dabc(0x7d,7);
        FUN_0e06dabc(0x7e,0x55);
        FUN_0e06db2c(0x40,&local_35);
        local_35 = local_35 & 0x7f;
      }
      uVar13 = 0x40;
      bVar16 = local_35;
      goto LAB_0e07f5b4;
    case 10:
      goto switchD_0e07f3e8_caseD_a;
    }
    FUN_0e087d88(DAT_0e07f684,0);
  } while( true );
}

