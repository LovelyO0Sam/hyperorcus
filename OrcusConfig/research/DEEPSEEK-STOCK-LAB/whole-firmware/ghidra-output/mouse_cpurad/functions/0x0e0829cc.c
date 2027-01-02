
int FUN_0e0829cc(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
                undefined1 param_5)

{
  byte bVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  
  iVar4 = *(int *)(param_1 + 8);
  iVar2 = FUN_0e08284e();
  if (iVar2 != 0) {
    bVar1 = *(byte *)(iVar2 + 0x14);
    if ((int)((uint)bVar1 << 0x1f) < 0) {
      return -0x78;
    }
    iVar3 = FUN_0e0827a0(iVar2,param_2,param_3,param_4);
    if (iVar3 != 0) {
      *(char *)(iVar2 + 0x19) = (char)param_3;
      *(short *)(iVar2 + 0x1a) = (short)param_4;
      *(undefined1 *)(iVar2 + 0x1c) = param_5;
      *(byte *)(iVar2 + 0x14) = bVar1 & 0xf1;
      iVar4 = (**(code **)(iVar4 + 0x18))(param_1,iVar2);
      *(byte *)(iVar2 + 0x14) = *(byte *)(iVar2 + 0x14) & 0xfe | iVar4 == 0;
      return iVar4;
    }
  }
  return -0x13;
}

