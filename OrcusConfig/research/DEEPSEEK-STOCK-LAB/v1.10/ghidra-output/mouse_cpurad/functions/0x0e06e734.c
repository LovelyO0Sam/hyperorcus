
void FUN_0e06e734(int param_1)

{
  int iVar1;
  uint uVar2;
  uint uVar3;
  uint uVar4;
  uint uVar5;
  uint uVar6;
  uint uVar7;
  
  iVar1 = DAT_0e06e83c;
  *(undefined1 *)(DAT_0e06e83c + 0x32c) = 0x20;
  *(undefined1 *)(iVar1 + 0x328) = 0;
  *(undefined1 *)(iVar1 + 0x386) = 0x40;
  *(undefined1 *)(iVar1 + 0x325) = 0x80;
  *(undefined1 *)(iVar1 + 0x4b2) = 0x60;
  *(undefined1 *)(iVar1 + 0x4a2) = 0x60;
  *(undefined1 *)(iVar1 + 0x4a5) = 0x60;
  *(undefined1 *)(iVar1 + 0x369) = 0x80;
  *(undefined1 *)(iVar1 + 0x36d) = 0xa0;
  *(undefined1 *)(iVar1 + 0x360) = 0xe0;
  *(undefined1 *)(iVar1 + 0x482) = 0xe0;
  *(undefined1 *)(iVar1 + 0x4a4) = 0;
  uVar3 = DAT_0e06e844;
  uVar2 = DAT_0e06e840;
  if (param_1 == 0) {
    uVar7 = 0;
LAB_0e06e782:
    uVar6 = uVar7 & 0xffff;
    uVar5 = (uint)(short)uVar7;
    uVar4 = uVar7;
    if (0x86 < (int)uVar7) {
      while (uVar7 = uVar4 + 1, uVar5 != 0x182) {
        if ((0x10 < (uVar6 - 0x1a2 & 0xffff)) ||
           (-1 < (int)((uVar2 >> (uVar6 - 0x1a2 & 0xff)) << 0x1f))) goto LAB_0e06e7e2;
        if (uVar7 == 0x1d6) {
          return;
        }
        uVar6 = uVar7 & 0xffff;
        uVar4 = uVar7;
        uVar5 = (uint)(short)uVar7;
      }
      goto LAB_0e06e782;
    }
    while ((int)uVar5 < 0x69) {
      uVar7 = uVar4 + 1;
      if ((int)uVar5 < 0x2d) {
        if ((int)uVar5 < 0x25) {
          *(int *)(iVar1 + ((uVar4 >> 5) + 0x20) * 4) = 1 << (uVar5 & 0x1f);
          DataSynchronizationBarrier(0xf);
          InstructionSynchronizationBarrier(0xf);
          goto LAB_0e06e782;
        }
        uVar7 = 0x89 >> (uVar6 - 0x25 & 0xff);
        goto LAB_0e06e80c;
      }
      if (uVar5 != 0x60) goto LAB_0e06e7e2;
      if (uVar7 == 0x1d6) {
        return;
      }
      uVar6 = uVar7 & 0xffff;
      uVar4 = uVar7;
      uVar5 = (uint)(short)uVar7;
    }
    uVar7 = uVar3 >> (uVar6 - 0x69 & 0xff);
LAB_0e06e80c:
    if (-1 < (int)(uVar7 << 0x1f)) {
LAB_0e06e7e2:
      *(int *)(DAT_0e06e83c + ((uVar4 >> 5) + 0x20) * 4) = 1 << (uVar5 & 0x1f);
      DataSynchronizationBarrier(0xf);
      InstructionSynchronizationBarrier(0xf);
    }
    uVar7 = uVar4 + 1;
    if (uVar7 != 0x1d6) goto LAB_0e06e782;
  }
  return;
}

