
undefined4 FUN_0e078aa4(undefined4 param_1,undefined1 *param_2)

{
  byte bVar1;
  ushort uVar2;
  uint uVar3;
  int iVar4;
  short sVar5;
  uint uVar6;
  byte bVar7;
  undefined1 local_24;
  undefined1 local_23;
  undefined2 local_22;
  undefined1 local_20;
  undefined4 local_1c;
  undefined4 local_18;
  byte local_14;
  
  FUN_0e0886b6(&local_24,0,0x14);
  bVar1 = param_2[4];
  local_14 = bVar1 & 0x1f;
  if (7 < (bVar1 & 0x1f)) {
    return 0xffffffea;
  }
  uVar6 = (uint)(byte)param_2[5];
  if (0xe < uVar6 - 1) {
    return 0xffffffea;
  }
  local_1c = *(undefined4 *)(DAT_0e078bac + uVar6 * 4);
  if ((bVar1 & 0x20) != 0) {
    uVar3 = (uint)(byte)param_2[6];
    if (0xf < uVar3) {
      return 0xffffffea;
    }
    if (8 < uVar6 != 8 < uVar3) {
      return 0xffffffea;
    }
    if (uVar3 != 0) {
      local_18 = *(undefined4 *)(DAT_0e078bac + uVar3 * 4);
      goto LAB_0e078afc;
    }
  }
  local_18 = 0xffffffff;
LAB_0e078afc:
  switch(*param_2) {
  case 6:
    local_24 = 4;
    break;
  case 7:
    break;
  default:
    return 0xffffffea;
  case 9:
    local_24 = 1;
    break;
  case 10:
    local_24 = 2;
    break;
  case 0xc:
    local_24 = 3;
  }
  if (param_2[1] != '\x04') {
    if (param_2[1] != '\x05') {
      return 0xffffffea;
    }
    local_23 = 1;
  }
  uVar2 = *(ushort *)(param_2 + 2);
  if (uVar2 == 0) {
    local_22 = 0x4f;
  }
  else {
    if (uVar2 >> 0xe == 1) {
      sVar5 = 1000;
    }
    else {
      sVar5 = 1;
    }
    uVar6 = (int)(short)(uVar2 & 0x3fff) * (int)sVar5 & 0xffff;
    uVar3 = uVar6 / 0x7d - 1;
    local_22 = (undefined2)uVar3;
    if (0x13f < (uVar3 & 0xffff)) {
      return 0xffffffea;
    }
    if (uVar6 < 0x7d) {
      return 0xffffffea;
    }
  }
  bVar7 = (byte)(1 << (bVar1 & 0x1f));
  if ((bVar1 & 0x20) == 0) {
    bVar7 = bVar7 | *(byte *)(DAT_0e078bb0 + 0x50);
  }
  else {
    if (param_2[6] != '\0') {
      local_20 = 1;
    }
    bVar7 = *(byte *)(DAT_0e078bb0 + 0x50) & ~bVar7;
  }
  *(byte *)(DAT_0e078bb0 + 0x50) = bVar7;
  iVar4 = FUN_0e07b944(&local_24);
  if (iVar4 == DAT_0e078bb4) {
    return 0;
  }
  return 0xffffffea;
}

