
void FUN_0e0c3ffe(undefined4 *param_1)

{
  byte bVar1;
  byte bVar2;
  bool bVar3;
  uint uVar4;
  byte *pbVar5;
  byte *pbVar6;
  int iVar7;
  undefined4 uVar8;
  
  pbVar5 = DAT_0e0c4064;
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
  if (0xf < *DAT_0e0c4064) {
    *(short *)(DAT_0e0c4068 + 0xc) = *(short *)(DAT_0e0c4068 + 0xc) + 1;
    *DAT_0e0c406c = *DAT_0e0c406c + 1 & 0xf;
    *pbVar5 = *pbVar5 - 1;
  }
  iVar7 = DAT_0e0c4074;
  pbVar6 = DAT_0e0c4070;
  bVar1 = *DAT_0e0c4070;
  *(undefined4 *)(DAT_0e0c4074 + (uint)bVar1 * 8) = *param_1;
  *pbVar6 = bVar1 + 1 & 0xf;
  bVar2 = *pbVar5;
  *(undefined4 *)(iVar7 + (uint)bVar1 * 8 + 4) = param_1[1];
  *pbVar5 = bVar2 + 1;
  bVar3 = (bool)isCurrentModePrivileged();
  if (bVar3) {
    setBasePriority(uVar8);
  }
  InstructionSynchronizationBarrier(0xf);
  return;
}

