
void FUN_0e0b3a38(void)

{
  bool bVar1;
  uint uVar2;
  undefined4 *puVar3;
  undefined2 uVar4;
  undefined4 uVar5;
  undefined4 uVar6;
  undefined4 in_r3;
  undefined4 uVar7;
  undefined4 uVar8;
  
  puVar3 = puRam0e0b3a74;
  uVar8 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar8 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  uVar5 = puRam0e0b3a78[1];
  uVar6 = puRam0e0b3a78[2];
  uVar7 = puRam0e0b3a78[3];
  *puRam0e0b3a74 = *puRam0e0b3a78;
  puVar3[1] = uVar5;
  puVar3[2] = uVar6;
  puVar3[3] = uVar7;
  uVar4 = FUN_0e0bd060(puVar3,1,0,uVar7,in_r3);
  *(undefined2 *)(puVar3 + 1) = uVar4;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar8);
  }
  InstructionSynchronizationBarrier(0xf);
  FUN_0e0b3958(uRam0e0b3a7c,puVar3,0x10);
  FUN_0e0b390c();
  FUN_0e0c2322(DAT_0e0b3a8c,DAT_0e0b3a88);
  return;
}

