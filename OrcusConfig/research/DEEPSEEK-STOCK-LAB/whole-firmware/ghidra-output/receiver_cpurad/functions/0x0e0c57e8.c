
void FUN_0e0c57e8(void)

{
  char cVar1;
  ushort uVar2;
  ushort uVar3;
  char cVar4;
  int iVar5;
  int *piVar6;
  int iVar7;
  ushort *puVar8;
  char *pcVar9;
  undefined1 *puVar10;
  undefined4 uVar11;
  
  iVar7 = DAT_0e0c599c;
  piVar6 = DAT_0e0c5998;
  if (*DAT_0e0c5998 == 0) {
    return;
  }
  *(undefined4 *)(DAT_0e0c599c + 0x218) = 0;
  *(undefined4 *)(iVar7 + 0x20c) = 0;
  puVar8 = DAT_0e0c59a8;
  iVar5 = DAT_0e0c59a4;
  iVar7 = DAT_0e0c59a0;
  cVar4 = *(char *)((int)piVar6 + 0x189);
  cVar1 = *(char *)((int)piVar6 + 5);
  if (cVar4 == '\x06') {
    *(undefined4 *)(DAT_0e0c59a4 + 0x504) = 4;
    if ((*(uint *)(iVar5 + 0x654c) != (uint)*puVar8) &&
       (*(undefined4 *)(iVar5 + 0x6054) = 1, pcVar9 = DAT_0e0c59ac,
       *(uint *)(iVar5 + 0x6554) < *puVar8 - 10)) {
      if (*DAT_0e0c59ac == '\0') {
        *(uint *)(iVar5 + 0x654c) = (uint)*puVar8;
        *(int *)(iVar5 + 0x6548) = *(int *)(iVar5 + 0x654c) + -0x14;
      }
      else {
        *(uint *)(iVar5 + 0x654c) = (uint)*DAT_0e0c59b0;
        *(int *)(iVar5 + 0x6548) = *(int *)(iVar5 + 0x654c) + -0x14;
        *pcVar9 = '\0';
      }
    }
    *DAT_0e0c59b4 = 0;
  }
  else {
    if (cVar4 == '\b') {
      if (cVar1 == '\0') goto LAB_0e0c5896;
      *(undefined4 *)(DAT_0e0c59a4 + 0x504) = 4;
      *(undefined4 *)(iVar5 + 0x504) = 1;
      *(undefined1 *)((int)piVar6 + 0x189) = 6;
      puVar10 = DAT_0e0c59b4;
      iVar7 = DAT_0e0c59a0;
      if ((*(uint *)(DAT_0e0c59a0 + 0x54c) != (uint)*puVar8) &&
         (*(undefined4 *)(DAT_0e0c59a0 + 0x54) = 1, pcVar9 = DAT_0e0c59ac,
         *(uint *)(iVar7 + 0x554) < *puVar8 - 10)) {
        if (*DAT_0e0c59ac == '\0') {
          *(uint *)(iVar7 + 0x54c) = (uint)*puVar8;
          *(int *)(iVar7 + 0x548) = *(int *)(iVar7 + 0x54c) + -0x14;
          *puVar10 = 0;
          goto LAB_0e0c58de;
        }
        *(uint *)(iVar7 + 0x54c) = (uint)*DAT_0e0c59b0;
        *(int *)(iVar7 + 0x548) = *(int *)(iVar7 + 0x54c) + -0x14;
        *pcVar9 = '\0';
      }
      *puVar10 = 0;
      goto LAB_0e0c58de;
    }
    if (cVar4 == '\x01') {
      iVar5 = piVar6[2];
      *(undefined4 *)(DAT_0e0c59a0 + 0x54) = 1;
      if ((char)iVar5 == '\0') {
        if (*(uint *)(iVar7 + 0x554) < 0x3d4) {
          uVar11 = 1000;
          goto LAB_0e0c582e;
        }
      }
      else if (*(uint *)(iVar7 + 0x554) < 0x7bc) {
        uVar11 = 2000;
LAB_0e0c582e:
        *(undefined4 *)(iVar7 + 0x54c) = uVar11;
        *(int *)(iVar7 + 0x548) = *(int *)(iVar7 + 0x54c) + -0x14;
        *(undefined4 *)(DAT_0e0c59a4 + 0x504) = 4;
      }
    }
  }
  if (cVar1 == '\0') {
LAB_0e0c5896:
    FUN_0e0c4b38();
    return;
  }
LAB_0e0c58de:
  if ((*DAT_0e0c59b8 != '\0') && (*DAT_0e0c59bc == '\0')) {
    *DAT_0e0c59bc = '\x01';
    *DAT_0e0c59c4 = *DAT_0e0c59c0;
  }
  puVar8 = DAT_0e0c59c4;
  if (((char)piVar6[1] == '\0') ||
     (uVar2 = *DAT_0e0c59c4, uVar3 = *DAT_0e0c59c8, *DAT_0e0c59c4 = uVar2 + 2,
     (ushort)(uVar2 + 2) < uVar3)) {
    return;
  }
  *puVar8 = 0;
  *(short *)(DAT_0e0c59cc + 0x12) = *(short *)(DAT_0e0c59cc + 0x12) + 1;
  FUN_0e0c463c();
  FUN_0e0c274c(DAT_0e0c59d0,1);
  FUN_0e0c233e();
  FUN_0e0c233e(DAT_0e0c59d4,0);
  FUN_0e0c233e(DAT_0e0c59d8,1);
  return;
}

