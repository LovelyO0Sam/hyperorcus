
int FUN_0e03c420(int param_1)

{
  undefined4 uVar1;
  char cVar2;
  ushort uVar3;
  int iVar4;
  int iVar5;
  uint uVar6;
  int iVar7;
  undefined4 *puVar8;
  uint uVar9;
  uint uVar10;
  code *pcVar11;
  int *piVar12;
  
  uVar1 = DAT_0e03c430;
  iVar7 = *(int *)(param_1 + 0x10);
  iVar4 = *(int *)(param_1 + 4);
  puVar8 = (undefined4 *)(iVar7 + 4);
  piVar12 = (int *)(iVar7 + 0x40);
  if (*(char *)(iVar4 + 0x10) == '\x01') {
    if (*piVar12 != 0) {
      return -0x78;
    }
    *piVar12 = 1;
    cVar2 = '\0';
  }
  else {
    cVar2 = FUN_0e041f0c(piVar12);
  }
  *(undefined4 *)(iVar7 + 0x20) = uVar1;
  *(int *)(iVar7 + 0x24) = param_1;
  *(int *)(iVar7 + 0x28) = iVar4;
  FUN_0e042b08(iVar7 + 0xc);
  iVar5 = FUN_0e0420b8(*(undefined4 *)(iVar7 + 8));
  if (iVar5 < 0) goto LAB_0e03c962;
  if (*(char *)(iVar4 + 0x10) == '\x01') {
    FUN_0e03c68c(puVar8);
  }
  else {
    uVar6 = FUN_0e042318(*puVar8);
    uVar3 = FUN_0e042318(*puVar8);
    uVar9 = (uint)uVar3;
    *(undefined2 *)(iVar7 + 0x3c) = 0;
    do {
      do {
        uVar10 = uVar9 + 1;
        uVar9 = uVar10 & 0xffff;
      } while (uVar9 == uVar6 >> 0x10);
    } while (uVar9 == 0);
    *(short *)(iVar7 + 0x3e) = (short)uVar10;
    FUN_0e04232e(*(undefined4 *)(iVar7 + 8));
  }
  if (cVar2 == '\0') {
    FUN_0e042bb8(iVar7 + 0x2c,DAT_0e03c9b8);
    pcVar11 = *(code **)(*(int *)(*(int *)(iVar4 + 8) + 8) + 4);
    if (pcVar11 != (code *)0x0) {
      iVar5 = (*pcVar11)(*(int *)(iVar4 + 8),*(undefined4 *)(iVar4 + 0xc),DAT_0e03c9bc,puVar8);
      if (iVar5 != 0) goto LAB_0e03c962;
      pcVar11 = *(code **)(*(int *)(*(int *)(iVar4 + 8) + 8) + 0x10);
      if (pcVar11 != (code *)0x0) {
        iVar5 = (*pcVar11)(*(int *)(iVar4 + 8),*(undefined4 *)(iVar4 + 0xc),1);
        if (iVar5 != 0) goto LAB_0e03c962;
        goto LAB_0e03c958;
      }
    }
    iVar5 = -0x58;
  }
  else {
LAB_0e03c958:
    iVar5 = FUN_0e041f1c(iVar4);
    if (-1 < iVar5) {
      return iVar5;
    }
  }
LAB_0e03c962:
  FUN_0e041f0c(piVar12,0);
  return iVar5;
}

