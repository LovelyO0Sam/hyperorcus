
int FUN_0e080cfe(int param_1,undefined4 *param_2,int param_3)

{
  char cVar1;
  ushort uVar2;
  int iVar3;
  uint uVar4;
  int iVar5;
  uint uVar6;
  uint uVar7;
  undefined4 *puVar8;
  undefined4 uVar9;
  code *pcVar10;
  int *piVar11;
  
  puVar8 = *(undefined4 **)(param_1 + 0x10);
  iVar5 = *(int *)(param_1 + 4);
  *param_2 = 0;
  uVar9 = *(undefined4 *)(param_3 + 0x18);
  piVar11 = puVar8 + 0xf;
  if (*(char *)(iVar5 + 0x10) == '\x01') {
    if (*piVar11 != 0) {
      return -0x78;
    }
    *piVar11 = 1;
    cVar1 = '\0';
  }
  else {
    cVar1 = FUN_0e080d1e(piVar11);
  }
  puVar8[7] = param_3 + 8;
  puVar8[8] = uVar9;
  puVar8[9] = iVar5;
  FUN_0e0856b0(puVar8 + 2);
  iVar3 = FUN_0e080eca(puVar8[1]);
  if (iVar3 < 0) goto LAB_0e074c76;
  if (*(char *)(iVar5 + 0x10) == '\x01') {
    FUN_0e0749a0(puVar8);
  }
  else {
    uVar4 = FUN_0e08112a(*puVar8);
    uVar2 = FUN_0e08112a(*puVar8);
    uVar6 = (uint)uVar2;
    *(undefined2 *)(puVar8 + 0xe) = 0;
    do {
      do {
        uVar7 = uVar6 + 1;
        uVar6 = uVar7 & 0xffff;
      } while (uVar6 == uVar4 >> 0x10);
    } while (uVar6 == 0);
    *(short *)((int)puVar8 + 0x3a) = (short)uVar7;
    FUN_0e081140(puVar8[1]);
  }
  if (cVar1 == '\0') {
    FUN_0e0858fe(puVar8 + 10,DAT_0e074ccc);
    pcVar10 = *(code **)(*(int *)(*(int *)(iVar5 + 8) + 8) + 4);
    if (pcVar10 != (code *)0x0) {
      iVar3 = (*pcVar10)(*(int *)(iVar5 + 8),*(undefined4 *)(iVar5 + 0xc),DAT_0e074cd0,puVar8);
      if (iVar3 != 0) goto LAB_0e074c76;
      pcVar10 = *(code **)(*(int *)(*(int *)(iVar5 + 8) + 8) + 0x10);
      if (pcVar10 != (code *)0x0) {
        iVar3 = (*pcVar10)(*(int *)(iVar5 + 8),*(undefined4 *)(iVar5 + 0xc),1);
        if (iVar3 != 0) goto LAB_0e074c76;
        goto LAB_0e074c6c;
      }
    }
    iVar3 = -0x58;
  }
  else {
LAB_0e074c6c:
    iVar3 = FUN_0e080d2e(iVar5);
    if (-1 < iVar3) {
      return iVar3;
    }
  }
LAB_0e074c76:
  FUN_0e080d1e(piVar11,0);
  return iVar3;
}

