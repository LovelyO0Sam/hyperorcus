
void FUN_0e0b8430(int param_1)

{
  char cVar1;
  undefined4 uVar2;
  undefined4 extraout_r1;
  code *pcVar3;
  code *extraout_r2;
  undefined4 extraout_r3;
  uint *puVar4;
  uint uVar5;
  int iVar6;
  uint uVar7;
  undefined8 uVar8;
  
  cVar1 = FUN_0e0c1548();
  puVar4 = (uint *)(param_1 + -8);
  uVar8 = FUN_0e0bac5c('\x03' - cVar1,puVar4);
  if ((int)uVar8 == 0) {
    FUN_0e0bbaec(param_1 + 0xc0,(int)((ulonglong)uVar8 >> 0x20),DAT_0e0b8468,0);
    return;
  }
  uVar2 = 0xfffffffb;
  uVar7 = *puVar4;
  *puVar4 = uVar7 & 0xfffffdff;
  pcVar3 = (code *)0x0;
  if ((uVar7 & 0x200) != 0) {
    iVar6 = param_1 + 0x14;
    for (uVar5 = 0; (int)uVar5 < (int)(uint)*(byte *)(param_1 + 0x10); uVar5 = uVar5 + 1) {
      if (((int)((*(uint *)(param_1 + -4) >> (uVar5 & 0xff)) << 0x1f) < 0) &&
         (pcVar3 = *(code **)(iVar6 + 0x1c), pcVar3 != (code *)0x0)) {
        *puVar4 = *puVar4 & ~(1 << (uVar5 & 0xff));
        *(undefined4 *)(iVar6 + 0x1c) = 0;
        (*pcVar3)(iVar6,0xfffffffb);
        uVar2 = extraout_r1;
        pcVar3 = extraout_r2;
      }
      iVar6 = iVar6 + 0x24;
    }
    if ((uVar7 & 0x100) != 0) {
      FUN_0e0bba0c(param_1,uVar2,pcVar3,extraout_r3);
      return;
    }
  }
  return;
}

