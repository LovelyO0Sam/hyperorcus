
void FUN_0e0b751c(int param_1,int param_2,int param_3)

{
  byte bVar1;
  uint *puVar2;
  uint uVar3;
  uint uVar4;
  uint uVar5;
  int iVar6;
  uint uVar7;
  uint uVar8;
  int iVar9;
  uint uVar10;
  uint uVar11;
  int iVar12;
  
  bVar1 = *(byte *)(param_3 + 0x18);
  uVar11 = bVar1 & 0x7f;
  iVar6 = *(int *)(*(int *)(param_1 + 4) + 0x10);
  iVar9 = *(int *)(param_1 + 0x10);
  puVar2 = (uint *)FUN_0e0c026c(*(int *)(param_1 + 4),uVar11);
  iVar12 = *(int *)(iVar9 + 0xac);
  uVar7 = (*(ushort *)(param_3 + 0x1a) & 0x1fff) >> 0xb;
  if ((bVar1 & 0x7f) == 0) {
    uVar3 = *puVar2;
    if (bVar1 == 0) {
      iVar9 = *(int *)(iVar9 + 0xa4);
      if ((iVar9 - 1U < 2) || (iVar9 == 4)) {
        uVar3 = uVar3 | 0x84000000;
      }
      else {
        uVar3 = uVar3 | 0x80000000;
      }
      uVar5 = 0x7f;
      uVar10 = 1;
      goto LAB_0e0b7584;
    }
    uVar5 = 0x7f;
    uVar10 = 1;
  }
  else {
    uVar3 = *puVar2;
    uVar5 = *(uint *)(iVar12 + 0x2ac);
    uVar10 = *(uint *)(iVar12 + 0x2b0);
  }
  uVar3 = uVar3 | 0x84000000;
LAB_0e0b7584:
  if ((*(byte *)(param_3 + 0x19) & 3) == 1) {
    uVar8 = *(ushort *)(param_3 + 0x1a) & 0x7ff;
    uVar8 = uVar7 * uVar8 + uVar8;
    uVar5 = uVar7 + 1;
    uVar4 = FUN_0e0be772(param_2 + 0xc);
    if (uVar4 < uVar8) {
      return;
    }
    if ((*(ushort *)(iVar12 + 0x368) & 1) == 0) {
      uVar3 = uVar3 | 0x20000000;
    }
    else {
      uVar3 = uVar3 | 0x10000000;
    }
  }
  else {
    uVar8 = FUN_0e0be772(param_2 + 0xc);
    if (uVar5 < uVar8) {
      uVar8 = *(ushort *)(param_3 + 0x1a) & 0x7ff;
      uVar8 = ((*(ushort *)(param_3 + 0x1a) & 0x1fff) >> 0xb) * uVar8 + uVar8;
      uVar8 = (uVar5 / uVar8) * uVar8;
    }
    uVar5 = *(ushort *)(param_3 + 0x1a) & 0x7ff;
    uVar5 = ((uVar5 - 1) + uVar8) / uVar5;
  }
  if (uVar10 < uVar5) {
    uVar5 = (uVar7 + 1) * (uVar10 / (uVar7 + 1));
    uVar8 = uVar5 * (*(ushort *)(param_3 + 0x1a) & 0x7ff);
  }
  uVar7 = DAT_0e0b7654 & uVar5 << 0x13 | uVar8 & 0x7ffff;
  if (*(char *)(param_3 + 0x18) == '\0') {
    uVar7 = uVar7 | 0x60000000;
  }
  *(uint *)(iVar12 + uVar11 * 4 + 0x2f4) = uVar7;
  *(uint *)(iVar6 + uVar11 * 0x20 + 0xb10) = uVar7;
  *puVar2 = uVar3;
  thunk_FUN_0e0c27ac(iVar12 + 0x9c,1 << uVar11 + 0x10);
  return;
}

