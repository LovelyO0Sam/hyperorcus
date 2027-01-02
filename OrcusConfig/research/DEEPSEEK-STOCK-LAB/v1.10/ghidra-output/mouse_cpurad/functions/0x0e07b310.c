
void FUN_0e07b310(uint *param_1,undefined4 *param_2)

{
  ushort uVar1;
  byte bVar2;
  byte bVar3;
  ushort uVar4;
  undefined4 uVar5;
  uint uVar6;
  int iVar7;
  uint uVar8;
  int *piVar9;
  uint uVar10;
  char *pcVar11;
  undefined4 uVar12;
  uint uVar13;
  undefined4 *puVar14;
  undefined8 uVar15;
  uint *puVar16;
  undefined4 *local_24;
  
  uVar8 = DAT_0e07b420;
  puVar16 = param_1;
  local_24 = param_2;
  if (*(char *)(param_2 + 7) == '\0') {
    piVar9 = param_2 + -1;
    pcVar11 = (char *)(param_2 + 4);
    do {
      piVar9 = piVar9 + 1;
      puVar14 = (undefined4 *)*piVar9;
      if (puVar14 != (undefined4 *)0xffffffff) {
        local_24 = puVar14;
        if (*pcVar11 == '\0') {
          iVar7 = FUN_0e07b2bc(&local_24);
          *(int *)(iVar7 + 8) = 1 << ((uint)local_24 & 0xff);
        }
        else {
          iVar7 = FUN_0e07b2bc(&local_24);
          *(int *)(iVar7 + 4) = 1 << ((uint)local_24 & 0xff);
        }
        local_24 = puVar14;
        uVar15 = FUN_0e07b2bc(&local_24);
        piVar9 = (int *)((ulonglong)uVar15 >> 0x20);
        iVar7 = (int)uVar15 + (int)local_24 * 4;
        *(uint *)(iVar7 + 0x80) = *(uint *)(iVar7 + 0x80) & uVar8 | 3;
      }
      pcVar11 = pcVar11 + 1;
    } while (param_2 + 3 != piVar9);
  }
  uVar8 = (uint)*(byte *)((int)param_2 + 0x1d);
  uVar1 = *(ushort *)(param_2 + 6);
  bVar2 = *(byte *)((int)param_2 + 0x15);
  bVar3 = *(byte *)((int)param_2 + 0x16);
  uVar4 = *(ushort *)((int)param_2 + 0x1a);
  uVar10 = *param_1;
  if (uVar8 == 0) {
    uVar12 = param_2[1];
    uVar5 = param_2[2];
    uVar8 = param_2[3];
    *(undefined4 *)(uVar10 + 0x560) = *param_2;
    *(undefined4 *)(uVar10 + 0x564) = uVar12;
    *(undefined4 *)(uVar10 + 0x568) = uVar5;
    *(uint *)(uVar10 + 0x56c) = uVar8;
  }
  uVar13 = 0;
  *(uint *)(uVar10 + 0x50c) = (uint)bVar2;
  *(uint *)(uVar10 + 0x504) = (uint)bVar3;
  *(uint *)(uVar10 + 0x508) = (uint)uVar1;
  *(uint *)(uVar10 + 0x510) = (uint)uVar4;
  uVar6 = *param_1;
  pcVar11 = (char *)((int)param_2 + 0xf);
  *(undefined4 *)(uVar6 + 0x110) = 0;
  *(undefined4 *)(uVar6 + 0x108) = 0;
  *(undefined4 *)(uVar6 + 0x10c) = 0;
  FUN_0e07580c((uVar6 & 0x1fffff) >> 0xc,uVar8,*(undefined4 *)(uVar6 + 0x10c),uVar10,puVar16);
  do {
    pcVar11 = pcVar11 + 1;
    uVar10 = *param_1;
    uVar8 = 1 << (uVar13 & 0xff);
    if (*pcVar11 == '\0') {
      uVar8 = *(uint *)(uVar10 + 0x518) & ~uVar8;
    }
    else {
      uVar8 = uVar8 | *(uint *)(uVar10 + 0x518);
    }
    uVar13 = uVar13 + 1;
    *(uint *)(uVar10 + 0x518) = uVar8;
  } while (uVar13 != 4);
  return;
}

