
void FUN_0e06d538(void)

{
  bool bVar1;
  uint uVar2;
  uint *puVar3;
  int iVar4;
  int iVar5;
  undefined4 uVar6;
  undefined8 uVar7;
  
  FUN_0e0708a8();
  uVar6 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar6 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  FUN_0e080404(DAT_0e06d64c,1);
  iVar4 = FUN_0e06ffc8();
  if (iVar4 == 0) {
    if (*DAT_0e06d650 != '\0') {
      *DAT_0e06d654 = 1;
    }
  }
  else {
    iVar4 = FUN_0e06ffc8();
    if (iVar4 == 1) {
      thunk_EXT_FUN_230005a0();
      FUN_0e06c52c();
      FUN_0e074590();
    }
  }
  FUN_0e06dee8();
  FUN_0e06de10();
  FUN_0e0803e6();
  FUN_0e069a70();
  FUN_0e06c630();
  FUN_0e06d984();
  FUN_0e080404(DAT_0e06d658,0);
  iVar4 = DAT_0e06d660;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar6);
  }
  InstructionSynchronizationBarrier(0xf);
  iVar5 = *(int *)(DAT_0e06d660 + 4);
  if (*DAT_0e06d65c == '\0') {
    if ((iVar5 != 0) && (*(code **)(iVar5 + 0x33) != (code *)0x0)) {
      (**(code **)(iVar5 + 0x33))();
      *(undefined4 *)(iVar4 + 4) = 0;
    }
    FUN_0e06c6f0(8,3);
    iVar4 = DAT_0e06d668;
    puVar3 = DAT_0e06d664;
    *DAT_0e06d664 = 0;
    uVar7 = FUN_0e06d210(*(undefined2 *)(iVar4 + 0x42));
    if ((int)uVar7 != 0) {
      *puVar3 = 1;
    }
    FUN_0e06d1d8((int)((ulonglong)uVar7 >> 0x20));
    uVar7 = FUN_0e06d210(*(undefined2 *)(iVar4 + 0x49));
    if ((int)uVar7 != 0) {
      *puVar3 = *puVar3 | 0x10;
    }
    FUN_0e06d1d8((int)((ulonglong)uVar7 >> 0x20));
    FUN_0e06abe8();
  }
  else {
    if ((iVar5 != 0) && (*(code **)(iVar5 + 0x2f) != (code *)0x0)) {
      (**(code **)(iVar5 + 0x2f))();
      *(undefined4 *)(iVar4 + 4) = 0;
    }
    FUN_0e06ab78();
  }
  FUN_0e06d9e4();
  iVar4 = DAT_0e06d66c;
  *(undefined4 *)(DAT_0e06d66c + 0x44) = 1;
  *(undefined4 *)(iVar4 + 0x20044) = 1;
  FUN_0e06e65c();
  FUN_0e06d510();
  FUN_0e06e6e0();
  FUN_0e06e824();
  FUN_0e080404(DAT_0e06d674,DAT_0e06d670);
  FUN_0e06d4a8();
  return;
}

