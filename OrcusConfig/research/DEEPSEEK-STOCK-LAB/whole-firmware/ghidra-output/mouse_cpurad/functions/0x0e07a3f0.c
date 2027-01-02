
void FUN_0e07a3f0(uint param_1)

{
  byte bVar1;
  uint *puVar2;
  uint *puVar3;
  int iVar4;
  uint uVar5;
  int iVar6;
  int iVar7;
  
  puVar3 = DAT_0e07a490;
  if (param_1 == 0xffffffff) {
    param_1 = 0x3ffffff;
  }
  else {
    param_1 = param_1 & ~((int)param_1 >> 0x1f);
    if (0x3fffffe < param_1) {
      param_1 = 0x3ffffff;
    }
  }
  bVar1 = *(byte *)(DAT_0e07a48c + 8);
  uVar5 = *DAT_0e07a490;
  puVar2 = DAT_0e07a490 + 1;
  if (*puVar2 != DAT_0e07a494[1] || uVar5 != *DAT_0e07a494) {
    *(longlong *)DAT_0e07a490 =
         (longlong)(int)param_1 * 0x20 +
         CONCAT44(DAT_0e07a498[1] + DAT_0e07a49c[1] + (uint)CARRY4(*DAT_0e07a498,*DAT_0e07a49c),
                  *DAT_0e07a498 + *DAT_0e07a49c);
    FUN_0e07b120();
    return;
  }
  param_1 = param_1 << 5;
  if (param_1 == 0) {
    param_1 = 1;
  }
  *DAT_0e07a490 = param_1 + uVar5;
  puVar3[1] = *puVar2 + (uint)CARRY4(param_1,uVar5);
  iVar4 = *(byte *)(DAT_0e07b1d0 + (uint)bVar1 + 0x48) + 0xb;
  uVar5 = *(uint *)(DAT_0e07b1d0 + iVar4 * 8);
  iVar7 = DAT_0e07b1d0 + iVar4 * 8;
  iVar6 = *(int *)(iVar7 + 4);
  *(uint *)(DAT_0e07b1d0 + iVar4 * 8) = uVar5 + param_1;
  *(uint *)(iVar7 + 4) = iVar6 + (uint)CARRY4(uVar5,param_1);
  *(uint *)((uint)bVar1 * 0x10 + 0x5f99c528) = param_1 & 0x7fffffff | 0x80000000;
  return;
}

