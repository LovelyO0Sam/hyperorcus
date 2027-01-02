
void FUN_0e0b58dc(undefined4 param_1,uint *param_2)

{
  uint uVar1;
  int iVar2;
  uint uVar3;
  uint uVar4;
  
  iVar2 = DAT_0e0b590c;
  uVar1 = param_2[2];
  uVar3 = *param_2;
  uVar4 = param_2[3];
  *(undefined4 *)(DAT_0e0b590c + 0x98) = param_1;
  *(uint *)(iVar2 + 0x9c) = (byte)uVar1 & 0x1f | uVar3 & 0xffffffe0;
  *(uint *)(iVar2 + 0xa0) = uVar4 & 0xffffffe0 | (uint)(byte)((byte)uVar1 >> 5) << 1 | 1;
  return;
}

