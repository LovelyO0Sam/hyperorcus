
void FUN_0e06d56c(void)

{
  bool bVar1;
  uint uVar2;
  uint *puVar3;
  int iVar4;
  int iVar5;
  undefined4 uVar6;
  undefined8 uVar7;
  
  FUN_0e0708d0();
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
  FUN_0e080470(DAT_0e06d674,1);
  iVar4 = FUN_0e06fff0();
  if (iVar4 == 0) {
    if (*DAT_0e06d678 != '\0') {
      *DAT_0e06d67c = 1;
    }
  }
  else {
    iVar4 = FUN_0e06fff0();
    if (iVar4 == 1) {
      thunk_EXT_FUN_230005a0();
      FUN_0e06c560();
      FUN_0e0745b8();
    }
  }
  FUN_0e06df0c();
  FUN_0e06de34();
  FUN_0e080452();
  FUN_0e069a70();
  FUN_0e06c664();
  FUN_0e06d9a8();
  FUN_0e080470(DAT_0e06d680,0);
  iVar4 = DAT_0e06d688;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar6);
  }
  InstructionSynchronizationBarrier(0xf);
  iVar5 = *(int *)(DAT_0e06d688 + 4);
  if (*DAT_0e06d684 == '\0') {
    if ((iVar5 != 0) && (*(code **)(iVar5 + 0x33) != (code *)0x0)) {
      (**(code **)(iVar5 + 0x33))();
      *(undefined4 *)(iVar4 + 4) = 0;
    }
    FUN_0e06c724(8,3);
    iVar4 = DAT_0e06d690;
    puVar3 = DAT_0e06d68c;
    *DAT_0e06d68c = 0;
    uVar7 = FUN_0e06d244(*(undefined2 *)(iVar4 + 0x42));
    if ((int)uVar7 != 0) {
      *puVar3 = 1;
    }
    FUN_0e06d20c((int)((ulonglong)uVar7 >> 0x20));
    uVar7 = FUN_0e06d244(*(undefined2 *)(iVar4 + 0x49));
    if ((int)uVar7 != 0) {
      *puVar3 = *puVar3 | 0x10;
    }
    FUN_0e06d20c((int)((ulonglong)uVar7 >> 0x20));
    FUN_0e06abe8();
  }
  else {
    if ((iVar5 != 0) && (*(code **)(iVar5 + 0x2f) != (code *)0x0)) {
      (**(code **)(iVar5 + 0x2f))();
      *(undefined4 *)(iVar4 + 4) = 0;
    }
    FUN_0e06ab78();
  }
  FUN_0e06da08();
  FUN_0e06e680();
  FUN_0e06d544();
  FUN_0e06e704();
  FUN_0e06e848();
  FUN_0e080470(DAT_0e06d698,DAT_0e06d694);
  FUN_0e06d4dc();
  return;
}

