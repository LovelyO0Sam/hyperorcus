
void FUN_0e0693f0(void)

{
  byte bVar1;
  undefined2 uVar2;
  bool bVar3;
  uint uVar4;
  undefined1 *puVar5;
  undefined1 *puVar6;
  undefined1 *puVar7;
  undefined4 uVar8;
  undefined1 *puVar9;
  int iVar10;
  undefined1 local_cc [84];
  undefined4 local_78;
  undefined4 uStack_74;
  undefined1 auStack_70 [72];
  undefined2 local_28;
  
  iVar10 = 0;
  local_78 = 0;
  FUN_0e08864a(&uStack_74,0);
  uVar8 = 0;
  bVar3 = (bool)isCurrentModePrivileged();
  if (bVar3) {
    uVar8 = getBasePriority();
  }
  bVar3 = (bool)isCurrentModePrivileged();
  if ((bVar3) && (uVar4 = getBasePriority(), uVar4 == 0 || 0x60 < uVar4)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  FUN_0e0885fc(local_cc,DAT_0e0694a4,0x54);
  bVar3 = (bool)isCurrentModePrivileged();
  if (bVar3) {
    setBasePriority(uVar8);
  }
  InstructionSynchronizationBarrier(0xf);
  puVar9 = local_cc;
  local_78 = DAT_0e0694ac;
  uStack_74 = DAT_0e0694a8;
  puVar5 = auStack_70;
  do {
    puVar5 = (undefined1 *)FUN_0e08864a(puVar5,0,0x18);
    *puVar5 = *puVar9;
    puVar5[1] = puVar9[2];
    uVar2 = *(undefined2 *)(puVar9 + 4);
    puVar5[2] = (char)uVar2;
    puVar5[3] = (char)((ushort)uVar2 >> 8);
    bVar1 = puVar9[6];
    puVar5[4] = bVar1;
    puVar6 = puVar9;
    for (puVar7 = puVar5; puVar7 != puVar5 + (short)(ushort)bVar1 * 4; puVar7 = puVar7 + 4) {
      uVar2 = *(undefined2 *)(puVar6 + 8);
      puVar7[5] = (char)uVar2;
      puVar7[6] = (char)((ushort)uVar2 >> 8);
      uVar2 = *(undefined2 *)(puVar6 + 10);
      puVar7[7] = (char)uVar2;
      puVar7[8] = (char)((ushort)uVar2 >> 8);
      puVar6 = puVar6 + 4;
    }
    iVar10 = iVar10 + 1;
    puVar5 = puVar5 + 0x18;
    puVar9 = puVar9 + 0x1c;
  } while (iVar10 != 3);
  local_28 = FUN_0e08059e(&local_78,0x50,0);
  (**(code **)(*(int *)(DAT_0e0694b0 + 8) + 4))(DAT_0e0694b0,DAT_0e0694b4,&local_78,0x60);
  return;
}

