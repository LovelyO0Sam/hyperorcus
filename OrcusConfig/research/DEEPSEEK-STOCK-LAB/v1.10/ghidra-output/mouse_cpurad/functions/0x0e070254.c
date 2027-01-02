
void FUN_0e070254(undefined4 param_1)

{
  char cVar1;
  byte bVar2;
  undefined2 uVar3;
  byte *pbVar4;
  int iVar5;
  undefined2 *puVar6;
  char *pcVar7;
  int iVar8;
  char cVar9;
  undefined1 uVar10;
  int iVar11;
  uint uVar12;
  int iVar13;
  undefined1 local_5c [2];
  undefined4 local_5a;
  undefined4 local_56;
  
  iVar5 = DAT_0e0704d8;
  pbVar4 = DAT_0e0704d4;
  uVar12 = (uint)*DAT_0e0704d4;
  iVar11 = uVar12 + 2;
  iVar8 = DAT_0e0704d8 + iVar11 * 8;
  *(undefined4 *)(DAT_0e0704d8 + iVar11 * 8) = 0;
  *(undefined4 *)(iVar8 + 4) = 0;
  *(char *)(iVar5 + iVar11 * 8) = (char)param_1;
  pcVar7 = DAT_0e0704f0;
  switch(param_1) {
  case 1:
    iVar11 = iVar5 + uVar12 * 8;
    *(char *)(iVar11 + 0x11) = *(char *)(DAT_0e0704dc + 1) + '\x01';
    puVar6 = DAT_0e0704e0;
    uVar3 = *DAT_0e0704e0;
    *(char *)(iVar11 + 0x13) = (char)uVar3;
    *(char *)(iVar11 + 0x12) = (char)((ushort)uVar3 >> 8);
    uVar3 = puVar6[1];
    *(char *)(iVar11 + 0x14) = (char)((ushort)uVar3 >> 8);
    *(char *)(iVar11 + 0x15) = (char)uVar3;
    goto switchD_0e070276_caseD_5;
  case 2:
    iVar11 = iVar5 + uVar12 * 8;
    cVar9 = *(char *)(DAT_0e0704e8 + 4) + '\x01';
    goto LAB_0e0702f4;
  case 3:
    iVar11 = iVar5 + uVar12 * 8;
    *(undefined1 *)(iVar11 + 0x13) = *DAT_0e0704ec;
    cVar9 = *pcVar7;
    uVar3 = *DAT_0e0704f4;
    cVar1 = *DAT_0e0704f8;
    *(char *)(iVar11 + 0x11) = cVar1;
    *(char *)(iVar11 + 0x12) = cVar9;
    *(char *)(iVar11 + 0x14) = (char)((ushort)uVar3 >> 8);
    *(char *)(iVar11 + 0x15) = (char)uVar3;
    if ((cVar9 == '\x01') && (cVar1 == 'd')) {
      cVar9 = 'c';
      goto LAB_0e0702f4;
    }
    goto switchD_0e070276_caseD_5;
  default:
    goto switchD_0e070276_caseD_4;
  case 5:
    goto switchD_0e070276_caseD_5;
  case 6:
    iVar8 = thunk_FUN_23003f48();
    bVar2 = *pbVar4;
    *(bool *)(iVar5 + (uint)bVar2 * 8 + 0x11) = iVar8 == 8;
    if (*DAT_0e0704e4 == '\0') goto LAB_0e070388;
    iVar8 = iVar5 + (bVar2 + 2) * 8;
    goto LAB_0e070346;
  case 7:
    iVar11 = iVar5 + uVar12 * 8;
    cVar9 = *(char *)((uint)*(byte *)(DAT_0e0704e8 + 4) * 0xe9 + DAT_0e0704e8 + 0x5b);
    goto LAB_0e0702f4;
  case 8:
    iVar11 = iVar5 + uVar12 * 8;
    cVar9 = *(char *)((uint)*(byte *)(DAT_0e0704e8 + 4) * 0xe9 + DAT_0e0704e8 + 0x55);
LAB_0e0702f4:
    *(char *)(iVar11 + 0x11) = cVar9;
    goto switchD_0e070276_caseD_5;
  case 9:
    iVar8 = thunk_FUN_23003f48();
    bVar2 = *pbVar4;
    cVar9 = *DAT_0e0704f0;
    iVar11 = iVar5 + (uint)bVar2 * 8;
    *(bool *)(iVar11 + 0x11) = iVar8 == 8;
    *(char *)(iVar11 + 0x12) = cVar9;
    if (*DAT_0e0704e4 == '\0') goto LAB_0e07049c;
    iVar8 = iVar5 + (bVar2 + 2) * 8;
    goto LAB_0e0703e6;
  case 0xd:
    iVar13 = iVar5 + uVar12 * 8;
    iVar11 = (uint)*(byte *)(DAT_0e0704e8 + 4) * 0xe9 + DAT_0e0704e8;
    uVar10 = *(undefined1 *)(iVar11 + 0x5d);
    *(undefined1 *)(iVar13 + 0x11) = *(undefined1 *)(iVar11 + 0x59);
    *(undefined1 *)(iVar13 + 0x12) = uVar10;
    goto LAB_0e070410;
  case 0xf:
    iVar11 = iVar5 + uVar12 * 8;
    uVar10 = *(undefined1 *)((uint)*(byte *)(DAT_0e0704e8 + 4) * 0xe9 + DAT_0e0704e8 + 0x56);
    break;
  case 0x10:
    iVar11 = iVar5 + uVar12 * 8;
    uVar10 = *(undefined1 *)((uint)*(byte *)(DAT_0e0704e8 + 4) * 0xe9 + DAT_0e0704e8 + 0x58);
    break;
  case 0x11:
    iVar11 = iVar5 + uVar12 * 8;
    uVar10 = *(undefined1 *)((uint)*(byte *)(DAT_0e0704e8 + 4) * 0xe9 + DAT_0e0704e8 + 0x57);
    break;
  case 0x21:
    iVar13 = iVar5 + uVar12 * 8;
    iVar11 = (uint)*(byte *)(DAT_0e0704e8 + 4) * 0xe9 + DAT_0e0704e8;
    uVar3 = *(undefined2 *)(iVar11 + 0x3b);
    *(char *)(iVar13 + 0x12) = (char)uVar3;
    *(char *)(iVar13 + 0x11) = (char)((ushort)uVar3 >> 8);
    uVar3 = *(undefined2 *)(iVar11 + 0x3d);
    *(char *)(iVar13 + 0x13) = (char)((ushort)uVar3 >> 8);
    *(char *)(iVar13 + 0x14) = (char)uVar3;
    goto LAB_0e070410;
  case 0x22:
    iVar11 = iVar5 + uVar12 * 8;
    uVar10 = *(undefined1 *)((uint)*(byte *)(DAT_0e0704e8 + 4) * 0xe9 + DAT_0e0704e8 + 0xf);
    break;
  case 0x23:
    iVar11 = iVar5 + uVar12 * 8;
    uVar10 = *(undefined1 *)((uint)*(byte *)(DAT_0e0704e8 + 4) * 0xe9 + DAT_0e0704e8 + 0x5a);
  }
  *(undefined1 *)(iVar11 + 0x11) = uVar10;
LAB_0e070410:
  if (*DAT_0e0704e4 == '\0') {
LAB_0e07049c:
    if ((*DAT_0e0704fc == '\x01') && (iVar8 = thunk_FUN_23003f48(), iVar8 == 8)) {
      local_5a = *(undefined4 *)(iVar5 + (*pbVar4 + 2) * 8);
      local_56 = *(undefined4 *)(iVar5 + (*pbVar4 + 2) * 8 + 4);
      local_5c[0] = 8;
      thunk_FUN_23003fd0(4,local_5c);
    }
  }
  else {
LAB_0e0703e6:
    FUN_0e06dfac(7,iVar8,8);
  }
switchD_0e070276_caseD_4:
  if (7 < *pbVar4) {
    *pbVar4 = 0;
  }
  return;
switchD_0e070276_caseD_5:
  if (*DAT_0e0704e4 == '\0') {
LAB_0e070388:
    if ((*DAT_0e0704fc == '\x01') && (iVar8 = thunk_FUN_23003f48(), iVar8 == 8)) {
      local_5a = *(undefined4 *)(iVar5 + (*pbVar4 + 2) * 8);
      local_56 = *(undefined4 *)(iVar5 + (*pbVar4 + 2) * 8 + 4);
      local_5c[0] = 8;
      thunk_FUN_23003fd0(4,local_5c);
    }
  }
  else {
LAB_0e070346:
    FUN_0e06dfac(7,iVar8,8);
  }
  *pbVar4 = *pbVar4 + 1;
  goto switchD_0e070276_caseD_4;
}

