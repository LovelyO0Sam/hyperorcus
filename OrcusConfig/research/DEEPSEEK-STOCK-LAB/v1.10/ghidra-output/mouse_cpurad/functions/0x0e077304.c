
void FUN_0e077304(void)

{
  bool bVar1;
  uint uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined4 *puVar5;
  undefined4 uVar6;
  undefined4 uVar7;
  int iVar8;
  int iVar9;
  int iVar10;
  byte local_2c [4];
  int local_28;
  int local_24;
  
  uVar3 = DAT_0e077494;
switchD_0e077350_caseD_6:
  FUN_0e07d4cc(uVar3,local_2c,0xffffffff,0xffffffff);
  iVar8 = *(int *)(*(int *)(local_24 + 0x10) + 0x9c);
  do {
    if (*(int *)(iVar8 + 0x20) == 0) goto LAB_0e077342;
    uVar7 = 0;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      uVar7 = getBasePriority();
    }
    bVar1 = (bool)isCurrentModePrivileged();
    if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
      setBasePriority(0x60);
    }
    InstructionSynchronizationBarrier(0xf);
    puVar5 = *(undefined4 **)(iVar8 + 0x20);
    if (puVar5 == (undefined4 *)0x0) {
      bVar1 = (bool)isCurrentModePrivileged();
      if (bVar1) {
        setBasePriority(uVar7);
      }
      InstructionSynchronizationBarrier(0xf);
      goto LAB_0e077342;
    }
    uVar6 = *puVar5;
    *(undefined4 *)(iVar8 + 0x20) = uVar6;
    if (puVar5 == *(undefined4 **)(iVar8 + 0x24)) {
      *(undefined4 *)(iVar8 + 0x24) = uVar6;
    }
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar7);
    }
    InstructionSynchronizationBarrier(0xf);
    if ((*(byte *)(puVar5 + 6) & 0x7f) == 0) {
      iVar4 = FUN_0e076a14();
    }
    else {
      iVar4 = FUN_0e08206c(iVar8,puVar5,*(undefined4 *)((int)puVar5 + 0x1e));
    }
  } while (iVar4 == 0);
  FUN_0e0824f6(iVar8,7,iVar4);
LAB_0e077342:
  switch(local_2c[0]) {
  case 0:
    iVar4 = 0;
    uVar7 = 0;
    break;
  case 1:
    iVar4 = 0;
    uVar7 = 1;
    break;
  case 2:
    *(byte *)(iVar8 + 0x70) = *(byte *)(iVar8 + 0x70) & 0xfb;
    FUN_0e081aec(iVar8,local_2c);
    iVar4 = 0;
    uVar7 = 2;
    break;
  case 3:
    *(byte *)(iVar8 + 0x70) = *(byte *)(iVar8 + 0x70) | 4;
    FUN_0e081aec(iVar8,local_2c);
    iVar4 = 0;
    uVar7 = 3;
    break;
  case 4:
    iVar9 = *(int *)(iVar8 + 0x18);
    *(byte *)(iVar8 + 0x70) = *(byte *)(iVar8 + 0x70) & 0xfb;
    iVar10 = *(int *)(iVar9 + 8);
    if (*(int *)(*(int *)(iVar9 + 0x10) + 0xa0) << 0x1e < 0) {
      (**(code **)(iVar10 + 0x3c))(iVar9);
      iVar4 = (**(code **)(iVar10 + 0x24))(iVar9,0);
      (**(code **)(iVar10 + 0x40))(iVar9);
      if ((iVar4 == 0) && (iVar4 = FUN_0e081e48(iVar8,0), iVar4 == 0)) {
        FUN_0e082468(iVar8,0x80);
        iVar9 = FUN_0e082cca(*(undefined4 *)(iVar8 + 0x18));
        uVar7 = 4;
        *(undefined1 *)(iVar8 + 0x34) = 0;
        *(byte *)(iVar8 + 0x70) = *(byte *)(iVar8 + 0x70) & 0x97 | (iVar9 == 2) * ' ';
        break;
      }
    }
    else {
      iVar4 = -1;
    }
    FUN_0e0824f6(iVar8,4,0);
    uVar7 = 7;
    break;
  case 5:
    FUN_0e081aec(iVar8,local_2c);
  default:
    goto switchD_0e077350_caseD_6;
  case 7:
    uVar7 = 6;
    iVar4 = local_28;
  }
  FUN_0e0824f6(iVar8,uVar7,iVar4);
  goto switchD_0e077350_caseD_6;
}

