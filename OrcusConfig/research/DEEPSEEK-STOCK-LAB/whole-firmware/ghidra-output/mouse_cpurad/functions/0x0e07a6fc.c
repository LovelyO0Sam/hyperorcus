
uint FUN_0e07a6fc(int param_1,undefined4 param_2)

{
  int iVar1;
  
  iVar1 = FUN_0e07a5ec(param_2);
  return (*(ushort *)(DAT_0e07a71c + (param_1 * 0x58 + iVar1 + 8) * 2) & 3) >> 1;
}

