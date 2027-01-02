
void FUN_0e040498(void)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  undefined4 *puVar4;
  undefined4 *puVar5;
  undefined4 *puVar6;
  int *piVar7;
  int iVar8;
  undefined4 uVar9;
  
  iVar3 = DAT_0e040518;
  uVar9 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar9 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x20 < uVar2)) {
    setBasePriority(0x20);
  }
  InstructionSynchronizationBarrier(0xf);
  puVar4 = *(undefined4 **)(DAT_0e040518 + 8);
  puVar6 = (undefined4 *)*puVar4;
  puVar5 = puVar6;
  if (puVar4 == *(undefined4 **)(DAT_0e040518 + 0x1c)) {
    puVar5 = (undefined4 *)0x0;
  }
  puVar4 = (undefined4 *)puVar4[1];
  *puVar4 = puVar6;
  puVar6[1] = puVar4;
  piVar7 = *(int **)(iVar3 + 8);
  puVar4 = *(undefined4 **)(iVar3 + 0x1c);
  for (; puVar5 != (undefined4 *)0x0; puVar5 = (undefined4 *)*puVar5) {
    if ((*(char *)((int)piVar7 + 0xe) != *(char *)((int)puVar5 + 0xe)) &&
       (*(char *)((int)piVar7 + 0xe) < *(char *)((int)puVar5 + 0xe))) {
      puVar4 = (undefined4 *)puVar5[1];
      *piVar7 = (int)puVar5;
      piVar7[1] = (int)puVar4;
      *puVar4 = piVar7;
      puVar5[1] = piVar7;
      goto LAB_0e0404ea;
    }
    if (puVar5 == puVar4) break;
  }
  *piVar7 = DAT_0e04051c;
  piVar7[1] = (int)puVar4;
  *puVar4 = piVar7;
  *(int **)(iVar3 + 0x1c) = piVar7;
LAB_0e0404ea:
  iVar8 = *(int *)(iVar3 + 0x18);
  if ((iVar8 == DAT_0e04051c) || (iVar8 == 0)) {
    iVar8 = *(int *)(iVar3 + 0xc);
  }
  if (iVar8 != *(int *)(iVar3 + 8)) {
    FUN_0e040800(iVar8);
  }
  *(int *)(iVar3 + 0x14) = iVar8;
  FUN_0e03ffa0(uVar9);
  return;
}

