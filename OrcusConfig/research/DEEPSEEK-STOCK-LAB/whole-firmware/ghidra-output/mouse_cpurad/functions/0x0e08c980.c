
void FUN_0e08c980(void)

{
  byte bVar1;
  byte bVar2;
  ushort uVar3;
  ushort uVar4;
  char *pcVar5;
  ushort *puVar6;
  char *pcVar7;
  char *pcVar8;
  byte *pbVar9;
  int iVar10;
  int iVar11;
  uint uVar12;
  char cVar13;
  
  pbVar9 = DAT_0e08cb5c;
  pcVar8 = DAT_0e08cb58;
  pcVar7 = DAT_0e08cb54;
  iVar10 = DAT_0e08cb4c;
  pcVar5 = DAT_0e08cb24;
  if (*DAT_0e08cb24 == '\0') {
    return;
  }
  if (DAT_0e08cb24[0x186] == '\x04') {
    if (*DAT_0e08cb48 == '\x01') {
      if (*(uint *)(DAT_0e08cb4c + 0x54c) == (uint)*DAT_0e08cb50) goto LAB_0e08c99a;
      *(uint *)(DAT_0e08cb4c + 0x54c) = (uint)*DAT_0e08cb50;
      *(int *)(iVar10 + 0x548) = *(int *)(iVar10 + 0x54c) + -0x11;
      *(int *)(iVar10 + 0x544) = *(int *)(iVar10 + 0x54c) + -0x10;
      iVar11 = 0;
      *(undefined4 *)(iVar10 + 0x540) = 0;
    }
    else {
      if ((*DAT_0e08cb48 != '\x02') || (*(uint *)(DAT_0e08cb4c + 0x54c) == (uint)*DAT_0e08cb50))
      goto LAB_0e08c99a;
      *(uint *)(DAT_0e08cb4c + 0x54c) = (uint)*DAT_0e08cb50;
      *(int *)(iVar10 + 0x548) = *(int *)(iVar10 + 0x54c) + -0x11;
      *(undefined4 *)(iVar10 + 0x544) = 0;
      *(int *)(iVar10 + 0x540) = *(int *)(iVar10 + 0x54c) + -0x29;
      iVar11 = *(int *)(iVar10 + 0x54c) + -0x3f;
    }
    *(int *)(iVar10 + 0x550) = iVar11;
    *(int *)(iVar10 + 0x554) = *(int *)(iVar10 + 0x54c) + -0x2f;
    *(int *)(iVar10 + 0x558) = *(int *)(iVar10 + 0x54c) + -10;
  }
  else if (((DAT_0e08cb24[0x186] == '\b') && (*DAT_0e08cb54 != '\0')) && (DAT_0e08cb24[1] != '\0'))
  {
    if (*DAT_0e08cb58 == '\0') {
      if (*DAT_0e08cb48 != '\x01') {
        if ((*DAT_0e08cb48 == '\x02') && (*DAT_0e08cb68 <= *DAT_0e08cb64)) {
          *DAT_0e08cb64 = 0;
          *pcVar8 = '\x01';
        }
        goto LAB_0e08c99a;
      }
      bVar1 = *DAT_0e08cb5c;
      bVar2 = *DAT_0e08cb60;
      *DAT_0e08cb5c = bVar1 + 1;
      if ((int)(uint)(byte)(bVar1 + 1) < (int)(bVar2 - 1)) goto LAB_0e08c99a;
      *pbVar9 = 0;
      pbVar9 = DAT_0e08cb64;
      bVar1 = *DAT_0e08cb64;
      bVar2 = *DAT_0e08cb68;
      *DAT_0e08cb64 = bVar1 + 1;
      if ((byte)(bVar1 + 1) < bVar2) {
        *DAT_0e08cb6c = 1;
      }
      else {
        *pbVar9 = 0;
        *pcVar8 = '\x01';
      }
    }
    else {
      bVar1 = *DAT_0e08cb5c;
      bVar2 = *DAT_0e08cb70;
      *DAT_0e08cb5c = bVar1 + 1;
      if ((byte)(bVar1 + 1) < bVar2) goto LAB_0e08c99a;
      *pbVar9 = 0;
      *DAT_0e08cb6c = 1;
      *DAT_0e08cb74 = 1;
    }
    *pcVar7 = '\0';
  }
LAB_0e08c99a:
  if (pcVar5[2] == '\0') {
    if (((*(char *)(DAT_0e08bdc8 + 5) != '\0') &&
        (uVar3 = *(ushort *)(DAT_0e08bdcc + 0xe), uVar3 != 0)) &&
       (uVar12 = *DAT_0e08bdd0, *DAT_0e08bdd0 = uVar12 + 1, (uint)uVar3 << 1 <= uVar12 + 1)) {
      FUN_0e0891c0(0);
      *DAT_0e08bdd4 = 0xc;
    }
    return;
  }
  if ((*DAT_0e08cb28 != '\0') && (*DAT_0e08cb2c == '\0')) {
    *DAT_0e08cb2c = '\x01';
    *DAT_0e08cb34 = *DAT_0e08cb30;
  }
  puVar6 = DAT_0e08cb34;
  if ((pcVar5[1] != '\0') &&
     (uVar3 = *DAT_0e08cb34, uVar4 = *DAT_0e08cb38, *DAT_0e08cb34 = uVar3 + 1, iVar10 = DAT_0e08cb3c
     , uVar4 <= (ushort)(uVar3 + 1))) {
    *puVar6 = 0;
    *(short *)(iVar10 + 0x10) = *(short *)(iVar10 + 0x10) + 1;
    FUN_0e08bcfc();
    FUN_0e08892e(DAT_0e08cb40,1);
    FUN_0e08892e(DAT_0e08cb44,0);
  }
  pcVar5 = DAT_0e08c97c;
  if (*DAT_0e08c97c == '\0') {
    cVar13 = '\x03';
    do {
      iVar10 = FUN_0e08d6a0(cVar13);
      if (iVar10 != 0) {
        *pcVar5 = cVar13;
        return;
      }
      cVar13 = cVar13 + '\x01';
    } while (cVar13 != '\a');
  }
  return;
}

