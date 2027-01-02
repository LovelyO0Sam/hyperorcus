
void FUN_0e0b88f4(int param_1,undefined4 param_2,undefined4 param_3)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 extraout_r1;
  code *pcVar3;
  code *extraout_r2;
  undefined4 extraout_r3;
  uint *puVar4;
  uint uVar5;
  uint uVar6;
  undefined8 uVar7;
  
  iVar1 = FUN_0e0c1548();
  puVar4 = (uint *)(param_1 + -8);
  uVar7 = FUN_0e0babd4(*(undefined1 *)(DAT_0e0b893c + iVar1 * 4 + 2),puVar4);
  if ((int)uVar7 == 0) {
    FUN_0e0bc8f0(param_1 + 200,(int)((ulonglong)uVar7 >> 0x20),0x7a12,0,0,0,param_3);
    return;
  }
  uVar2 = 0xfffffffb;
  uVar6 = *puVar4;
  *puVar4 = uVar6 & 0xfffffdff;
  pcVar3 = (code *)0x0;
  if ((uVar6 & 0x200) != 0) {
    iVar1 = param_1 + 0x14;
    for (uVar5 = 0; (int)uVar5 < (int)(uint)*(byte *)(param_1 + 0x10); uVar5 = uVar5 + 1) {
      if (((int)((*(uint *)(param_1 + -4) >> (uVar5 & 0xff)) << 0x1f) < 0) &&
         (pcVar3 = *(code **)(iVar1 + 0x1c), pcVar3 != (code *)0x0)) {
        *puVar4 = *puVar4 & ~(1 << (uVar5 & 0xff));
        *(undefined4 *)(iVar1 + 0x1c) = 0;
        (*pcVar3)(iVar1,0xfffffffb);
        uVar2 = extraout_r1;
        pcVar3 = extraout_r2;
      }
      iVar1 = iVar1 + 0x24;
    }
    if ((uVar6 & 0x100) != 0) {
      FUN_0e0bba0c(param_1,uVar2,pcVar3,extraout_r3);
      return;
    }
  }
  return;
}

