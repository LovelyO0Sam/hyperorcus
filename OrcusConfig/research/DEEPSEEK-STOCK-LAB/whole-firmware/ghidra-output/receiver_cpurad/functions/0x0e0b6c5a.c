
void switchD_0e0b6c9c::caseD_6(void)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  undefined4 *puVar4;
  undefined4 uVar5;
  undefined4 uVar6;
  int iVar7;
  uint unaff_r6;
  int iVar8;
  int iVar9;
  undefined1 uStack00000004;
  int in_stack_00000008;
  int in_stack_0000000c;
  
  do {
    FUN_0e0bb424();
    iVar7 = *(int *)(*(int *)(in_stack_0000000c + 0x10) + 0x9c);
    do {
      if (*(int *)(iVar7 + 0x20) == 0) goto LAB_0e0b6c8e;
      uVar6 = 0;
      bVar1 = (bool)isCurrentModePrivileged();
      if (bVar1) {
        uVar6 = getBasePriority();
      }
      bVar1 = (bool)isCurrentModePrivileged();
      if (((bVar1) && (unaff_r6 != 0)) &&
         (uVar2 = getBasePriority(), uVar2 == 0 || unaff_r6 < uVar2)) {
        setBasePriority(unaff_r6);
      }
      InstructionSynchronizationBarrier(0xf);
      puVar4 = *(undefined4 **)(iVar7 + 0x20);
      if (puVar4 == (undefined4 *)0x0) {
        bVar1 = (bool)isCurrentModePrivileged();
        if (bVar1) {
          setBasePriority(uVar6);
        }
        InstructionSynchronizationBarrier(0xf);
        goto LAB_0e0b6c8e;
      }
      uVar5 = *puVar4;
      *(undefined4 *)(iVar7 + 0x20) = uVar5;
      if (puVar4 == *(undefined4 **)(iVar7 + 0x24)) {
        *(undefined4 *)(iVar7 + 0x24) = uVar5;
      }
      bVar1 = (bool)isCurrentModePrivileged();
      if (bVar1) {
        setBasePriority(uVar6);
      }
      InstructionSynchronizationBarrier(0xf);
      if ((*(byte *)(puVar4 + 6) & 0x7f) == 0) {
        iVar3 = FUN_0e0b6360();
      }
      else {
        iVar3 = FUN_0e0bf1be(iVar7,puVar4,*(undefined4 *)((int)puVar4 + 0x1e));
      }
    } while (iVar3 == 0);
    FUN_0e0bf648(iVar7,7,iVar3);
LAB_0e0b6c8e:
    switch(uStack00000004) {
    case 0:
      iVar3 = 0;
      uVar6 = 0;
LAB_0e0b6cfe:
      FUN_0e0bf648(iVar7,uVar6,iVar3);
      caseD_6();
      return;
    case 1:
      iVar3 = 0;
      uVar6 = 1;
      goto LAB_0e0b6cfe;
    case 2:
      *(byte *)(iVar7 + 0x70) = *(byte *)(iVar7 + 0x70) & 0xfb;
      FUN_0e0bec3e(iVar7,&uStack00000004);
      iVar3 = 0;
      uVar6 = 2;
      goto LAB_0e0b6cfe;
    case 3:
      *(byte *)(iVar7 + 0x70) = *(byte *)(iVar7 + 0x70) | 4;
      FUN_0e0bec3e(iVar7,&uStack00000004);
      iVar3 = 0;
      uVar6 = 3;
      goto LAB_0e0b6cfe;
    case 4:
      iVar8 = *(int *)(iVar7 + 0x18);
      *(byte *)(iVar7 + 0x70) = *(byte *)(iVar7 + 0x70) & 0xfb;
      iVar9 = *(int *)(iVar8 + 8);
      if (*(int *)(*(int *)(iVar8 + 0x10) + 0xa0) << 0x1e < 0) {
        (**(code **)(iVar9 + 0x3c))(iVar8);
        iVar3 = (**(code **)(iVar9 + 0x24))(iVar8,0);
        (**(code **)(iVar9 + 0x40))(iVar8);
        if ((iVar3 == 0) && (iVar3 = FUN_0e0bef9a(iVar7,0), iVar3 == 0)) {
          FUN_0e0bf5ba(iVar7,0x80);
          iVar8 = FUN_0e0bfe1c(*(undefined4 *)(iVar7 + 0x18));
          uVar6 = 4;
          *(undefined1 *)(iVar7 + 0x34) = 0;
          *(byte *)(iVar7 + 0x70) = *(byte *)(iVar7 + 0x70) & 0x97 | (iVar8 == 2) * ' ';
          goto LAB_0e0b6cfe;
        }
      }
      else {
        iVar3 = -1;
      }
      FUN_0e0bf648(iVar7,4,0);
      uVar6 = 7;
      goto LAB_0e0b6cfe;
    case 5:
      FUN_0e0bec3e(iVar7,&uStack00000004);
      caseD_6();
      return;
    case 7:
      uVar6 = 6;
      iVar3 = in_stack_00000008;
      goto LAB_0e0b6cfe;
    }
  } while( true );
}

