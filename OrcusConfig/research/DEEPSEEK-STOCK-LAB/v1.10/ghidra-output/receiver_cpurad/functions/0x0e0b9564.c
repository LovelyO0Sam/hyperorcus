
uint FUN_0e0b9564(int param_1,undefined4 param_2)

{
  int iVar1;
  
  iVar1 = FUN_0e0b9430(param_2);
  return (*(ushort *)(DAT_0e0b9584 + (param_1 * 0x58 + iVar1 + 8) * 2) & 0x3f) >> 5;
}

