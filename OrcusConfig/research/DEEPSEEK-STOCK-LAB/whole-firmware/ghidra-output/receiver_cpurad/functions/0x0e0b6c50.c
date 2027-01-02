
void FUN_0e0b6c50(void)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  undefined4 *puVar4;
  undefined4 uVar5;
  undefined4 uVar6;
  undefined4 uVar7;
  int iVar8;
  int iVar9;
  int iVar10;
  byte abStack_2c [4];
  int iStack_28;
  int iStack_24;
  
  uVar5 = DAT_0e0b6de0;
  do {
    FUN_0e0bb424(uVar5,abStack_2c,0xffffffff,0xffffffff);
    iVar8 = *(int *)(*(int *)(iStack_24 + 0x10) + 0x9c);
    do {
      if (*(int *)(iVar8 + 0x20) == 0) goto LAB_0e0b6c8e;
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
      puVar4 = *(undefined4 **)(iVar8 + 0x20);
      if (puVar4 == (undefined4 *)0x0) {
        bVar1 = (bool)isCurrentModePrivileged();
        if (bVar1) {
          setBasePriority(uVar7);
        }
        InstructionSynchronizationBarrier(0xf);
        goto LAB_0e0b6c8e;
      }
      uVar6 = *puVar4;
      *(undefined4 *)(iVar8 + 0x20) = uVar6;
      if (puVar4 == *(undefined4 **)(iVar8 + 0x24)) {
        *(undefined4 *)(iVar8 + 0x24) = uVar6;
      }
      bVar1 = (bool)isCurrentModePrivileged();
      if (bVar1) {
        setBasePriority(uVar7);
      }
      InstructionSynchronizationBarrier(0xf);
      if ((*(byte *)(puVar4 + 6) & 0x7f) == 0) {
        iVar3 = FUN_0e0b6360();
      }
      else {
        iVar3 = FUN_0e0bf1be(iVar8,puVar4,*(undefined4 *)((int)puVar4 + 0x1e));
      }
    } while (iVar3 == 0);
    FUN_0e0bf648(iVar8,7,iVar3);
LAB_0e0b6c8e:
    switch(abStack_2c[0]) {
    case 0:
      iVar3 = 0;
      uVar5 = 0;
LAB_0e0b6cfe:
      FUN_0e0bf648(iVar8,uVar5,iVar3);
      switchD_0e0b6c9c::caseD_6();
      return;
    case 1:
      iVar3 = 0;
      uVar5 = 1;
      goto LAB_0e0b6cfe;
    case 2:
      *(byte *)(iVar8 + 0x70) = *(byte *)(iVar8 + 0x70) & 0xfb;
      FUN_0e0bec3e(iVar8,abStack_2c);
      iVar3 = 0;
      uVar5 = 2;
      goto LAB_0e0b6cfe;
    case 3:
      *(byte *)(iVar8 + 0x70) = *(byte *)(iVar8 + 0x70) | 4;
      FUN_0e0bec3e(iVar8,abStack_2c);
      iVar3 = 0;
      uVar5 = 3;
      goto LAB_0e0b6cfe;
    case 4:
      iVar9 = *(int *)(iVar8 + 0x18);
      *(byte *)(iVar8 + 0x70) = *(byte *)(iVar8 + 0x70) & 0xfb;
      iVar10 = *(int *)(iVar9 + 8);
      if (*(int *)(*(int *)(iVar9 + 0x10) + 0xa0) << 0x1e < 0) {
        (**(code **)(iVar10 + 0x3c))(iVar9);
        iVar3 = (**(code **)(iVar10 + 0x24))(iVar9,0);
        (**(code **)(iVar10 + 0x40))(iVar9);
        if ((iVar3 == 0) && (iVar3 = FUN_0e0bef9a(iVar8,0), iVar3 == 0)) {
          FUN_0e0bf5ba(iVar8,0x80);
          iVar9 = FUN_0e0bfe1c(*(undefined4 *)(iVar8 + 0x18));
          uVar5 = 4;
          *(undefined1 *)(iVar8 + 0x34) = 0;
          *(byte *)(iVar8 + 0x70) = *(byte *)(iVar8 + 0x70) & 0x97 | (iVar9 == 2) * ' ';
          goto LAB_0e0b6cfe;
        }
      }
      else {
        iVar3 = -1;
      }
      FUN_0e0bf648(iVar8,4,0);
      uVar5 = 7;
      goto LAB_0e0b6cfe;
    case 5:
      FUN_0e0bec3e(iVar8,abStack_2c);
      switchD_0e0b6c9c::caseD_6();
      return;
    case 7:
      uVar5 = 6;
      iVar3 = iStack_28;
      goto LAB_0e0b6cfe;
    }
  } while( true );
}

