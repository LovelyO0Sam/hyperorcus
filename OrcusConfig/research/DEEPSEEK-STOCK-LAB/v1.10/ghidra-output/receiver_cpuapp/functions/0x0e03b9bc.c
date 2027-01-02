
void FUN_0e03b9bc(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  bool bVar1;
  undefined4 *puVar2;
  undefined4 *puVar3;
  ushort *puVar4;
  ushort *puVar5;
  undefined4 uVar6;
  undefined4 uVar7;
  int iVar8;
  uint uVar9;
  undefined4 uVar10;
  
  puVar2 = DAT_0e03bb94;
  *DAT_0e03bb94 = 0;
  puVar3 = DAT_0e03bb9c;
  uVar10 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar10 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar9 = getBasePriority(), uVar9 == 0 || 0x20 < uVar9)) {
    setBasePriority(0x20);
  }
  InstructionSynchronizationBarrier(0xf);
  if (*DAT_0e03bb98 == -6) {
    FUN_0e03b344(0,0x167);
    FUN_0e0412c6();
    FUN_0e0412b4();
    FUN_0e042fc6(*puVar3,DAT_0e03bba0,0xe000);
    FUN_0e03c2bc(0xe000);
    FUN_0e042fc6(*puVar3,DAT_0e03bba4,0xe000);
    FUN_0e03c2bc(0xe000);
    FUN_0e042fc6(*puVar3,DAT_0e03bba8,0xe000);
    FUN_0e03c2bc(0xe000);
    FUN_0e042fc6(*puVar3,DAT_0e03bbac,0xe000);
    FUN_0e03c2bc(0xe000);
    uVar9 = ((uint)*DAT_0e03bbb8 * (uint)*DAT_0e03bbb0 * 2) % 0xe000;
    FUN_0e042fc6(*puVar3,DAT_0e03bbb4,uVar9);
    FUN_0e03c2bc(uVar9);
    param_1 = FUN_0e0412c0();
  }
  puVar5 = DAT_0e03bbb8;
  puVar4 = DAT_0e03bbb0;
  puVar3 = DAT_0e03bb9c;
  if (*DAT_0e03bbbc == '\x01') {
    FUN_0e03b344((uint)*DAT_0e03bbc0,(uint)*DAT_0e03bbb0 + (uint)*DAT_0e03bbc0 + -1,
                 (uint)*DAT_0e03bbc4,(uint)*DAT_0e03bbb8 + (uint)*DAT_0e03bbc4 + -1);
    FUN_0e0412c6();
    FUN_0e0412b4();
    FUN_0e042fc6(*puVar3,DAT_0e03bba0,0xe000);
    FUN_0e03c2bc(0xe000);
    FUN_0e042fc6(*puVar3,DAT_0e03bba4,0xe000);
    FUN_0e03c2bc(0xe000);
    FUN_0e042fc6(*puVar3,DAT_0e03bba8,0xe000);
    FUN_0e03c2bc(0xe000);
    FUN_0e042fc6(*puVar3,DAT_0e03bbac,0xe000);
    FUN_0e03c2bc(0xe000);
    iVar8 = (uint)*puVar5 * (uint)*puVar4;
    uVar6 = *puVar3;
    uVar7 = DAT_0e03bbb4;
  }
  else {
    if (*DAT_0e03bbbc != '\x04') goto LAB_0e03bb0a;
    FUN_0e042fc6(*DAT_0e03bb9c,DAT_0e03bba0,0xe000);
    puVar5 = DAT_0e03bbb8;
    puVar4 = DAT_0e03bbb0;
    FUN_0e03b344((uint)*DAT_0e03bbc0,(uint)*DAT_0e03bbb0 + (uint)*DAT_0e03bbc0 + -1,
                 (uint)*DAT_0e03bbc4,(uint)*DAT_0e03bbb8 + (uint)*DAT_0e03bbc4 + -1);
    FUN_0e0412c6();
    FUN_0e0412b4();
    FUN_0e03c2bc(0xe000);
    iVar8 = (uint)*puVar5 * (uint)*puVar4;
    uVar6 = *puVar3;
    uVar7 = DAT_0e03bba4;
  }
  uVar9 = (uint)(iVar8 * 2) % 0xe000;
  FUN_0e042fc6(uVar6,uVar7,uVar9);
  FUN_0e03c2bc(uVar9);
  param_1 = FUN_0e0412c0();
LAB_0e03bb0a:
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar10);
  }
  InstructionSynchronizationBarrier(0xf);
  uVar10 = *puVar2;
  *puVar2 = 1;
  if (*DAT_0e03bbc8 == '\0') {
    return;
  }
  FUN_0e03b2d8(param_1,0,uVar10,param_4);
  return;
}

