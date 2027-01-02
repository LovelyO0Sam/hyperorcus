
uint FUN_0e07a734(int param_1,undefined4 param_2)

{
  int iVar1;
  
  iVar1 = FUN_0e07a624(param_2);
  return (*(ushort *)(DAT_0e07a754 + (param_1 * 0x58 + iVar1 + 8) * 2) & 3) >> 1;
}

