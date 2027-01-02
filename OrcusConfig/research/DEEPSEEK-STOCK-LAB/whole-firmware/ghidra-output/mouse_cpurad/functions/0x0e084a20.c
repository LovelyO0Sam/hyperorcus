
undefined4 FUN_0e084a20(int param_1,uint param_2,uint param_3,uint param_4,ushort param_5)

{
  byte bVar1;
  bool bVar2;
  uint uVar3;
  uint uVar4;
  int iVar5;
  int iVar6;
  ushort uVar7;
  uint *puVar8;
  int *piVar9;
  uint uVar10;
  uint local_2c;
  uint uStack_28;
  
  piVar9 = *(int **)(param_1 + 4);
  puVar8 = *(uint **)(param_1 + 0x10);
  if (3 < param_2) {
    return 0xffffffea;
  }
  bVar2 = true;
  uVar10 = 1 << (param_2 & 0xff);
  uVar4 = param_3;
  if (*(char *)((int)piVar9 + 0x1e) == '\x01') {
    param_4 = param_4 >> 1;
    uVar4 = param_3 >> 1;
  }
  if (param_4 == 0) {
    uVar7 = 0;
    bVar2 = false;
  }
  else if (param_4 < uVar4) {
    if (uVar4 != *puVar8) {
      if (((uint)(byte)puVar8[1] & ~uVar10) != 0) {
        return 0xffffffea;
      }
      iVar6 = 0;
      uVar3 = uVar4;
      while (0x7fff < uVar3) {
        iVar6 = iVar6 + 1;
        uVar3 = uVar3 >> 1;
        if (iVar6 == 8) {
          return 0xffffffea;
        }
      }
      *puVar8 = uVar4;
      *(char *)((int)puVar8 + 5) = (char)iVar6;
      iVar5 = *piVar9;
      bVar1 = *(byte *)((int)piVar9 + 0x1e);
      *(int *)(iVar5 + 0x50c) = iVar6;
      *(uint *)(iVar5 + 0x504) = (uint)bVar1;
      *(uint *)(iVar5 + 0x508) = uVar3;
    }
    bVar2 = true;
    uVar7 = (ushort)(param_4 >> *(sbyte *)((int)puVar8 + 5));
  }
  else {
    uVar7 = 0x7fff;
  }
  iVar6 = *(int *)(*(int *)(param_1 + 4) + 0x28);
  *(ushort *)(iVar6 + param_2 * 2) = uVar7 | (param_5 & 1 ^ 1) << 0xf;
  local_2c = param_2;
  uStack_28 = param_3;
  if (piVar9[0x10] << 0x1f < 0) {
    FUN_0e079048(*(undefined4 *)(*(int *)(param_1 + 4) + 0x28),(short)piVar9[0xb],iVar6,
                 *(int *)(param_1 + 4),param_1);
  }
  if (bVar2) {
    *(byte *)(puVar8 + 1) = (byte)uVar10 | (byte)puVar8[1];
    goto LAB_0e084aea;
  }
  uVar4 = *(uint *)(*piVar9 + (param_2 + 0x158) * 4);
  if (-1 < (int)uVar4) {
    local_2c = uVar4;
    if ((param_5 & 1) == 0) {
      if (param_4 != 0) goto LAB_0e084b4c;
    }
    else if (param_4 == 0) {
LAB_0e084b4c:
      iVar6 = FUN_0e07a0fc(&local_2c);
      *(int *)(iVar6 + 4) = 1 << (local_2c & 0xff);
      goto LAB_0e084ae0;
    }
    iVar6 = FUN_0e07a0fc(&local_2c);
    *(int *)(iVar6 + 8) = 1 << (local_2c & 0xff);
  }
LAB_0e084ae0:
  uVar4 = (uint)(byte)puVar8[1] & ~(uVar10 & 0xff);
  *(char *)(puVar8 + 1) = (char)uVar4;
  if (uVar4 == 0) {
    FUN_0e07b4b8(*(undefined4 *)(param_1 + 4));
    *(undefined1 *)((int)puVar8 + 6) = 1;
    return 0;
  }
LAB_0e084aea:
  if (*(char *)((int)puVar8 + 6) != '\0') {
    *(undefined1 *)((int)puVar8 + 6) = 0;
    do {
      iVar6 = thunk_FUN_0e07b2a4(piVar9);
    } while (iVar6 == 0);
  }
  FUN_0e07b438(piVar9,piVar9 + 10,1,0x10);
  return 0;
}

