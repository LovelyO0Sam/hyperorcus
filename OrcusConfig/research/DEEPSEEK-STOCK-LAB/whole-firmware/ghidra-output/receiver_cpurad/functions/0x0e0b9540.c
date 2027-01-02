
uint FUN_0e0b9540(int param_1,undefined4 param_2)

{
  int iVar1;
  
  iVar1 = FUN_0e0b9430(param_2);
  return (*(ushort *)(DAT_0e0b9560 + (param_1 * 0x58 + iVar1 + 8) * 2) & 3) >> 1;
}

