
undefined4 FUN_0e081038(int *param_1,undefined4 *param_2,undefined2 *param_3)

{
  ushort uVar1;
  int iVar2;
  uint uVar3;
  uint uVar4;
  
  if ((param_1 != (int *)0x0) && (param_1[2] == 0)) {
    FUN_0e079080(*(undefined4 *)(*param_1 + 8),4);
    DataMemoryBarrier(0x1b);
    iVar2 = *param_1;
    uVar4 = **(uint **)(iVar2 + 8);
    if ((uVar4 < *(uint *)(iVar2 + 0x10)) && (uVar4 - 1 < 0xffff)) {
      FUN_0e079080(*(undefined4 *)(iVar2 + 0x14),4);
      DataMemoryBarrier(0x1b);
      uVar1 = **(ushort **)(*param_1 + 0x14);
      uVar3 = (uVar1 & 0xff) << 8 | (uint)(uVar1 >> 8);
      if (uVar3 + 4 <= uVar4) {
        *param_2 = *(ushort **)(*param_1 + 0x14) + 2;
        *param_3 = (short)uVar3;
        FUN_0e079080(*param_2);
        DataMemoryBarrier(0x1b);
        return 0;
      }
    }
  }
  return 0xffffffea;
}

